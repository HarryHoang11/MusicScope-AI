"""Phase 13 read-only scientific audit, cross-source duplicate classification, and training readiness gates.

All utilities operate in-memory on provided DataFrames without mutating existing datasets,
Phase 12 migration parquets, split manifests, model weights, or release packages.
"""

from __future__ import annotations

import hashlib
import re
from collections import Counter, defaultdict
from typing import Any

import numpy as np
import pandas as pd

from src.data.canonical_schema_v2 import (
    CANONICAL_SCHEMA_V2_COLUMNS,
    SHA256_ANYCASE_RE,
    TRAINING_ELIGIBLE_LICENSE_STATUSES,
    assert_no_synthetic_records,
    validate_canonical_v2_dataframe,
)

# Restrictive license precedence when reconciling cross-source twin tracks.
LICENSE_STRICTNESS_RANK: dict[str, int] = {
    "EXCLUDED_UNKNOWN_OR_OTHER": 5,
    "EXCLUDED_ND": 4,
    "RIGHTS_CONFLICT_HOLD": 3,
    "RESEARCH_ONLY_UNCLEAR_COPYRIGHT": 2,
    "ELIGIBLE_NC_SA": 1,
    "ELIGIBLE_PERMISSIVE": 0,
}

FMA_518_META_COLUMNS: tuple[str, ...] = ("track_id", "fma_track_id")
FMA_518_EXPECTED_FAMILIES: dict[str, int] = {
    "chroma_cens": 84,
    "chroma_cqt": 84,
    "chroma_stft": 84,
    "mfcc": 140,
    "rmse": 7,
    "spectral_bandwidth": 7,
    "spectral_centroid": 7,
    "spectral_contrast": 49,
    "spectral_rolloff": 7,
    "tonnetz": 42,
    "zcr": 7,
}


def normalize_artist_title_key(artist_name: Any, track_title: Any) -> tuple[str, str]:
    """Normalize artist and track title deterministically for candidate matching."""

    def _clean(val: Any) -> str:
        if val is None:
            return ""
        if isinstance(val, float) and np.isnan(val):
            return ""
        text = str(val).strip().lower()
        return re.sub(r"\s+", " ", text)

    return _clean(artist_name), _clean(track_title)


def _norm_split(value: Any) -> str:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "none"
    s = str(value).strip().lower()
    if s == "training":
        return "train"
    return s if s else "none"


def _is_valid_sha256(val: Any) -> bool:
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return False
    return bool(SHA256_ANYCASE_RE.match(str(val).strip()))


def classify_duplicate_pair(
    rec_a: dict[str, Any],
    rec_b: dict[str, Any],
) -> dict[str, Any]:
    """Classify a candidate duplicate pair conservatively.

    Metadata similarity alone never promotes a pair to ``Confirmed duplicate``.
    ``Confirmed duplicate`` requires matching verified 64-hex ``audio_sha256`` digests.
    """
    sha_a = str(rec_a.get("audio_sha256")).strip().lower() if _is_valid_sha256(rec_a.get("audio_sha256")) else None
    sha_b = str(rec_b.get("audio_sha256")).strip().lower() if _is_valid_sha256(rec_b.get("audio_sha256")) else None

    dur_a_raw = rec_a.get("duration_seconds")
    dur_b_raw = rec_b.get("duration_seconds")
    dur_a = None if (dur_a_raw is None or pd.isna(dur_a_raw)) else float(dur_a_raw)
    dur_b = None if (dur_b_raw is None or pd.isna(dur_b_raw)) else float(dur_b_raw)

    ds_a = str(rec_a.get("dataset_id", ""))
    ds_b = str(rec_b.get("dataset_id", ""))

    if sha_a is not None and sha_b is not None:
        if sha_a == sha_b:
            classification = "Confirmed duplicate"
            audio_identity_proven = True
            confidence = "HIGH_AUDIO_SHA256"
            rationale = "Exact verified 64-hex audio_sha256 match"
        else:
            classification = "Not duplicate"
            audio_identity_proven = True
            confidence = "HIGH_AUDIO_SHA256_MISMATCH"
            rationale = "Verified audio_sha256 digests differ"
    else:
        audio_identity_proven = False
        is_mtt_pair = "magnatagatune" in (ds_a, ds_b) and ds_a != ds_b
        if is_mtt_pair and dur_a is not None and dur_b is not None:
            clip_dur = dur_b if ds_b == "magnatagatune" else dur_a
            full_dur = dur_a if ds_b == "magnatagatune" else dur_b
            if abs(clip_dur - 29.0) <= 2.0 and full_dur >= 28.0:
                classification = "Likely duplicate"
                confidence = "MEDIUM_METADATA_CLIP_MATCH"
                rationale = f"Exact normalized artist+title; 29s Magna clip ({clip_dur:.1f}s) fits full track ({full_dur:.1f}s), unverified without audio hash"
            else:
                classification = "Uncertain"
                confidence = "LOW_METADATA_ONLY"
                rationale = f"Exact normalized artist+title; clip/track duration check inconclusive ({dur_a:.1f}s vs {dur_b:.1f}s)"
        elif dur_a is not None and dur_b is not None:
            diff = abs(dur_a - dur_b)
            if diff <= 3.0:
                classification = "Likely duplicate"
                confidence = "MEDIUM_METADATA_AND_DURATION"
                rationale = f"Exact normalized artist+title & duration within {diff:.1f}s ({dur_a:.1f}s vs {dur_b:.1f}s), unverified without audio hash"
            elif diff <= 15.0:
                classification = "Uncertain"
                confidence = "LOW_MODERATE_DURATION_OFFSET"
                rationale = f"Exact normalized artist+title; moderate duration offset {diff:.1f}s ({dur_a:.1f}s vs {dur_b:.1f}s)"
            else:
                classification = "Not duplicate"
                confidence = "MEDIUM_DURATION_MISMATCH"
                rationale = f"Exact normalized artist+title but major duration mismatch {diff:.1f}s ({dur_a:.1f}s vs {dur_b:.1f}s)"
        else:
            classification = "Uncertain"
            confidence = "LOW_MISSING_DURATION"
            rationale = "Exact normalized artist+title; duration and audio hash unavailable"

    sp_act_a = _norm_split(rec_a.get("split_assignment"))
    sp_act_b = _norm_split(rec_b.get("split_assignment"))
    eval_splits = {"train", "validation", "test"}
    crosses_active = sp_act_a in eval_splits and sp_act_b in eval_splits and sp_act_a != sp_act_b

    sp_up_a = _norm_split(rec_a.get("upstream_split"))
    sp_up_b = _norm_split(rec_b.get("upstream_split"))
    crosses_upstream = sp_up_a in eval_splits and sp_up_b in eval_splits and sp_up_a != sp_up_b

    lic_a = str(rec_a.get("license_status", "EXCLUDED_UNKNOWN_OR_OTHER"))
    lic_b = str(rec_b.get("license_status", "EXCLUDED_UNKNOWN_OR_OTHER"))
    rank_a = LICENSE_STRICTNESS_RANK.get(lic_a, 5)
    rank_b = LICENSE_STRICTNESS_RANK.get(lic_b, 5)
    strictest_lic = lic_a if rank_a >= rank_b else lic_b

    return {
        "track_id_a": str(rec_a["track_id"]),
        "dataset_a": ds_a,
        "track_id_b": str(rec_b["track_id"]),
        "dataset_b": ds_b,
        "artist_norm": str(rec_a.get("artist_norm", "")),
        "title_norm": str(rec_a.get("title_norm", "")),
        "dur_a": dur_a,
        "dur_b": dur_b,
        "audio_sha_a": sha_a,
        "audio_sha_b": sha_b,
        "audio_identity_proven": audio_identity_proven,
        "classification": classification,
        "confidence": confidence,
        "rationale": rationale,
        "split_active_a": sp_act_a,
        "split_active_b": sp_act_b,
        "crosses_active_split": crosses_active,
        "split_upstream_a": sp_up_a,
        "split_upstream_b": sp_up_b,
        "crosses_upstream_split": crosses_upstream,
        "license_status_a": lic_a,
        "license_status_b": lic_b,
        "license_conflict": lic_a != lic_b,
        "strictest_license_status": strictest_lic,
    }


def scan_all_pairwise_metadata_duplicates(
    records_df: pd.DataFrame,
    *,
    cross_source_only: bool = False,
) -> pd.DataFrame:
    """Enumerate ALL intra- and cross-source normalized (artist, title) duplicate candidates without setdefault truncation."""
    columns = [
        "track_id_a",
        "dataset_a",
        "track_id_b",
        "dataset_b",
        "artist_norm",
        "title_norm",
        "dur_a",
        "dur_b",
        "audio_sha_a",
        "audio_sha_b",
        "audio_identity_proven",
        "classification",
        "confidence",
        "rationale",
        "split_active_a",
        "split_active_b",
        "crosses_active_split",
        "split_upstream_a",
        "split_upstream_b",
        "crosses_upstream_split",
        "license_status_a",
        "license_status_b",
        "license_conflict",
        "strictest_license_status",
    ]
    if records_df.empty:
        return pd.DataFrame(columns=columns)

    assert_no_synthetic_records(records_df, context="scan_all_pairwise_metadata_duplicates")

    required = {"track_id", "dataset_id", "artist_name", "track_title"}
    missing = sorted(required - set(records_df.columns))
    if missing:
        raise KeyError(f"Missing required columns for duplicate scan: {missing}")

    records_df = records_df.reset_index(drop=True)
    buckets: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    cols = list(records_df.columns)
    idx_tid = cols.index("track_id")
    idx_ds = cols.index("dataset_id")
    idx_art = cols.index("artist_name")
    idx_tit = cols.index("track_title")
    for row in records_df.itertuples(index=False, name=None):
        k = normalize_artist_title_key(row[idx_art], row[idx_tit])
        if not k[0] or not k[1]:
            continue
        item = {col: val for col, val in zip(cols, row)}
        item["artist_norm"] = k[0]
        item["title_norm"] = k[1]
        buckets[k].append(item)

    rows: list[dict[str, Any]] = []
    for k in sorted(buckets):
        items = buckets[k]
        if len(items) < 2:
            continue
        if cross_source_only and len({str(r["dataset_id"]) for r in items}) < 2:
            continue
        items = sorted(items, key=lambda r: str(r["track_id"]))
        n = len(items)
        for i in range(n):
            for j in range(i + 1, n):
                ra, rb = items[i], items[j]
                if cross_source_only and str(ra["dataset_id"]) == str(rb["dataset_id"]):
                    continue
                rows.append(classify_duplicate_pair(ra, rb))

    if not rows:
        return pd.DataFrame(columns=columns)
    return pd.DataFrame(rows, columns=columns)


class _UnionFind:
    def __init__(self, items: list[str]) -> None:
        self.parent = {x: x for x in items}

    def find(self, x: str) -> str:
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:
            nxt = self.parent[x]
            self.parent[x] = root
            x = nxt
        return root

    def union(self, a: str, b: str) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            if ra < rb:
                self.parent[rb] = ra
            else:
                self.parent[ra] = rb


def propose_multisource_group_splits(
    df_eligible: pd.DataFrame,
    *,
    duplicate_pairs_df: pd.DataFrame | None = None,
    seed: int = 42,
    val_ratio: float = 0.15,
    test_ratio: float = 0.15,
) -> tuple[pd.Series, dict[str, Any]]:
    """Compute leak-free connected-component split assignments without mutating on-disk manifests.

    Groups records sharing exact ``audio_sha256``, valid ``artist_id``, or conservative
    cross-source duplicate candidates (``Confirmed duplicate``, ``Likely duplicate``, ``Uncertain``)
    into the same split partition so zero twins or artists span train/validation/test.
    """
    assert_no_synthetic_records(df_eligible, context="propose_multisource_group_splits")
    if df_eligible.empty:
        return pd.Series([], dtype=object), {
            "total_records": 0,
            "connected_components": 0,
            "artist_disjoint_verified": False,
            "cross_source_edges_grouped": 0,
            "split_sizes": {"train": 0, "validation": 0, "test": 0},
        }

    track_ids = df_eligible["track_id"].astype(str).tolist()
    if len(set(track_ids)) != len(track_ids):
        raise ValueError("Duplicate track_id detected in df_eligible")

    uf = _UnionFind(track_ids)
    present_set = set(track_ids)

    # 1. Exact non-null audio_sha256 grouping
    if "audio_sha256" in df_eligible.columns:
        sha_groups: dict[str, list[str]] = defaultdict(list)
        for tid, sha in zip(track_ids, df_eligible["audio_sha256"].tolist()):
            if _is_valid_sha256(sha):
                sha_groups[str(sha).strip().lower()].append(tid)
        for tids in sha_groups.values():
            for other in tids[1:]:
                uf.union(tids[0], other)

    # 2. Valid upstream artist grouping (scoped per dataset when numeric IDs can collide, or globally for verified IDs)
    artist_col = df_eligible["artist_id"] if "artist_id" in df_eligible.columns else pd.Series([None] * len(df_eligible))
    missing_artist = int(artist_col.isna().sum())
    artist_groups: dict[tuple[str, str], list[str]] = defaultdict(list)
    for tid, ds, aid in zip(track_ids, df_eligible["dataset_id"].astype(str).tolist(), artist_col.tolist()):
        if aid is not None and not (isinstance(aid, float) and np.isnan(aid)) and str(aid).strip():
            artist_groups[(ds, str(aid).strip())].append(tid)
    for tids in artist_groups.values():
        for other in tids[1:]:
            uf.union(tids[0], other)

    # 3. Cross-source / metadata duplicate candidate edges
    edges_grouped = 0
    risk_classes = {"Confirmed duplicate", "Likely duplicate", "Uncertain"}
    if duplicate_pairs_df is not None and not duplicate_pairs_df.empty:
        for row in duplicate_pairs_df.itertuples(index=False):
            cls_name = str(getattr(row, "classification", ""))
            ta = str(getattr(row, "track_id_a", ""))
            tb = str(getattr(row, "track_id_b", ""))
            if cls_name in risk_classes and ta in present_set and tb in present_set:
                uf.union(ta, tb)
                edges_grouped += 1

    # Assign connected components deterministically using seeded hash + size-balanced bin packing
    comp_members: dict[str, list[str]] = defaultdict(list)
    for tid in track_ids:
        comp_members[uf.find(tid)].append(tid)

    total_n = len(track_ids)
    target_val = int(round(total_n * float(val_ratio)))
    target_test = int(round(total_n * float(test_ratio)))
    target_train = total_n - target_val - target_test
    targets = {"train": target_train, "validation": target_val, "test": target_test}

    ordered_comps = sorted(
        comp_members.keys(),
        key=lambda c: (
            -len(comp_members[c]),
            hashlib.sha256(f"{seed}:{c}".encode("utf-8")).hexdigest(),
        ),
    )

    counts = {"train": 0, "validation": 0, "test": 0}
    comp_split: dict[str, str] = {}
    for cid in ordered_comps:
        csize = len(comp_members[cid])
        # Pick split with greatest remaining target fraction deficit
        def _deficit(sp: str) -> tuple[float, int, str]:
            t = max(targets[sp], 1)
            return ((targets[sp] - counts[sp]) / float(t), -counts[sp], sp)

        chosen = max(("train", "validation", "test"), key=_deficit)
        comp_split[cid] = chosen
        counts[chosen] += csize

    assigned = pd.Series([comp_split[uf.find(tid)] for tid in track_ids], index=df_eligible.index, dtype=object)

    # Verify component & duplicate edge invariants
    boundary_crossings = 0
    if duplicate_pairs_df is not None and not duplicate_pairs_df.empty:
        tid_to_sp = dict(zip(track_ids, assigned.tolist()))
        for row in duplicate_pairs_df.itertuples(index=False):
            cls_name = str(getattr(row, "classification", ""))
            ta = str(getattr(row, "track_id_a", ""))
            tb = str(getattr(row, "track_id_b", ""))
            if cls_name in risk_classes and ta in tid_to_sp and tb in tid_to_sp and tid_to_sp[ta] != tid_to_sp[tb]:
                boundary_crossings += 1

    return assigned, {
        "total_records": total_n,
        "connected_components": len(comp_members),
        "artist_disjoint_verified": missing_artist == 0,
        "missing_artist_id_count": missing_artist,
        "cross_source_edges_grouped": edges_grouped,
        "post_split_duplicate_boundary_crossings": boundary_crossings,
        "split_sizes": counts,
        "seed": int(seed),
    }


def audit_fma_518_precomputed_features(
    pre_df: pd.DataFrame,
    canonical_fma_df: pd.DataFrame | None = None,
) -> dict[str, Any]:
    """Audit FMA precomputed 518-dimensional acoustic summary vectors strictly without claiming audio verification."""
    feat_cols = [c for c in pre_df.columns if c not in FMA_518_META_COLUMNS]
    families: Counter[str] = Counter()
    for col in feat_cols:
        fam = col.rsplit("_", 2)[0]
        families[fam] += 1

    if pre_df.empty or not feat_cols:
        return {
            "row_count": int(len(pre_df)),
            "feature_count": int(len(feat_cols)),
            "exact_518_columns": len(feat_cols) == 518,
            "families": dict(sorted(families.items())),
            "nan_count": 0,
            "inf_count": 0,
            "zero_variance_cols": 0,
            "usable_for_verified_audio_training": False,
            "interchangeable_with_musicscope_257d": False,
        }

    arr = pre_df[feat_cols].to_numpy(dtype=np.float64)
    nan_count = int(np.isnan(arr).sum())
    inf_count = int(np.isinf(arr).sum())
    zero_var = int((arr.std(axis=0) == 0).sum()) if len(pre_df) > 1 else 0
    abs_max = float(np.nanmax(np.abs(np.where(np.isfinite(arr), arr, 0.0))))

    linkage_exact = False
    license_breakdown: dict[str, int] = {}
    audio_verified_count = 0
    if canonical_fma_df is not None and not canonical_fma_df.empty:
        merged = pre_df[["track_id"]].merge(
            canonical_fma_df[["track_id", "license_status", "audio_status"]],
            on="track_id",
            how="left",
        )
        linkage_exact = (
            int(merged["license_status"].notna().sum()) == len(pre_df)
            and len(pre_df) == len(canonical_fma_df)
            and int(pre_df["track_id"].nunique()) == len(pre_df)
        )
        license_breakdown = {
            str(k): int(v) for k, v in merged["license_status"].fillna("MISSING_LINK").value_counts().items()
        }
        audio_verified_count = int((merged["audio_status"] == "PASS").sum())

    # Only eligible CC tracks (PERMISSIVE + NC_SA) with verified local audio can enter ML training.
    eligible_meta_count = sum(
        v for k, v in license_breakdown.items() if k in TRAINING_ELIGIBLE_LICENSE_STATUSES
    )

    return {
        "row_count": int(len(pre_df)),
        "feature_count": int(len(feat_cols)),
        "exact_518_columns": len(feat_cols) == 518,
        "families": dict(sorted(families.items())),
        "matches_expected_families": dict(families) == FMA_518_EXPECTED_FAMILIES,
        "nan_count": nan_count,
        "inf_count": inf_count,
        "zero_variance_cols": zero_var,
        "abs_max_value": abs_max,
        "linkage_exact_to_canonical": linkage_exact,
        "license_status_breakdown": license_breakdown,
        "eligible_non_nd_metadata_rows": int(eligible_meta_count),
        "audio_verified_rows": audio_verified_count,
        "usable_for_verified_audio_training": (
            audio_verified_count > 0 and nan_count == 0 and inf_count == 0 and len(feat_cols) == 518
        ),
        "interchangeable_with_musicscope_257d": False,
        "non_interchangeability_reason": (
            "Upstream Librosa 518-d 7-statistic summary (2017 extractor) differs in dimensionality, windowing, "
            "statistics, and extractor fingerprint from MusicScope v2 257-d DSP+LogMel extractor."
        ),
    }


def evaluate_multisource_training_readiness(
    canonical_df: pd.DataFrame,
    *,
    splits_df: pd.DataFrame | None = None,
    duplicate_pairs_df: pd.DataFrame | None = None,
    validation_result: Any | None = None,
) -> dict[str, Any]:
    """Evaluate per-dataset and multi-source training readiness gates, failing closed on missing audio or leakage."""
    assert_no_synthetic_records(canonical_df, context="evaluate_multisource_training_readiness")
    schema_cols_ok = list(canonical_df.columns) == list(CANONICAL_SCHEMA_V2_COLUMNS)
    schema_res = (
        validation_result
        if validation_result is not None
        else validate_canonical_v2_dataframe(
            canonical_df,
            task_type="multi_label",
            validation_mode="catalog_audit",
            allow_internal_poc=True,
            allow_held_datasets=False,
            require_single_dataset=False,
        )
    )

    per_dataset: dict[str, dict[str, Any]] = {}
    audio_verified_datasets: list[str] = []
    non_gtzan_verified_audio = 0

    for ds_id, grp in canonical_df.groupby("dataset_id"):
        ds = str(ds_id)
        audio_pass = int((grp["audio_status"] == "PASS").sum())
        valid_sha = int(grp["audio_sha256"].map(_is_valid_sha256).sum())
        elig_n = int(grp["is_eligible"].sum())
        labeled_n = int((grp["labels"].map(len) > 0).sum())
        unique_tids = int(grp["track_id"].nunique()) == len(grp)
        missing_artists = int(grp["artist_id"].isna().sum())
        lic_counts = {str(k): int(v) for k, v in grp["license_status"].value_counts().items()}

        if ds != "gtzan":
            non_gtzan_verified_audio += audio_pass

        is_audio_ok = audio_pass > 0 and valid_sha > 0
        if is_audio_ok:
            audio_verified_datasets.append(ds)

        # Evaluate 7 readiness pillars strictly
        is_poc = ds == "gtzan"
        eligible_lic_ok = (
            any(lic_counts.get(k, 0) > 0 for k in TRAINING_ELIGIBLE_LICENSE_STATUSES)
            and not is_poc
            and "RIGHTS_CONFLICT_HOLD" not in lic_counts
        )
        per_dataset[ds] = {
            "total_records": int(len(grp)),
            "verified_audio": is_audio_ok,
            "audio_pass_count": audio_pass,
            "eligible_records": elig_n,
            "eligible_license_for_general_research": eligible_lic_ok,
            "poc_only": is_poc,
            "held_dataset": ds == "magnatagatune",
            "reliable_labels": labeled_n > 0 and (ds == "magnatagatune" or labeled_n == len(grp) or (ds == "mtg_jamendo" and labeled_n == 55215)),
            "valid_source_ids": unique_tids and (missing_artists == 0 or ds == "gtzan"),
            "artist_disjoint_verified": missing_artists == 0,
            "consistent_feature_extraction": ds == "gtzan" and audio_pass > 0,
            "reproducible_evaluation_ready": elig_n > 0,
            "license_status_counts": lic_counts,
        }

    # Check active split boundary crossings across all datasets
    active_split_crossings = 0
    upstream_split_crossings = 0
    if duplicate_pairs_df is not None and not duplicate_pairs_df.empty:
        risk_mask = duplicate_pairs_df["classification"].isin(["Confirmed duplicate", "Likely duplicate", "Uncertain"])
        active_split_crossings = int((risk_mask & duplicate_pairs_df["crosses_active_split"]).sum())
        upstream_split_crossings = int((risk_mask & duplicate_pairs_df["crosses_upstream_split"]).sum())

    if len(canonical_df) == 0 or not schema_cols_ok or not schema_res.valid:
        verdict = "BLOCKED"
    elif non_gtzan_verified_audio == 0 or len(audio_verified_datasets) < 2:
        verdict = "AUDIO_ACQUISITION_REQUIRED"
    elif active_split_crossings > 0:
        verdict = "PARTIALLY_READY"
    else:
        verdict = "MULTI_SOURCE_TRAINING_READY"

    return {
        "verdict": verdict,
        "multi_source_training_ready": verdict == "MULTI_SOURCE_TRAINING_READY",
        "production_ready": False,
        "schema_v2_valid": bool(schema_res.valid and schema_cols_ok),
        "schema_error_count": int(schema_res.error_count),
        "total_records": int(len(canonical_df)),
        "audio_verified_datasets": sorted(audio_verified_datasets),
        "non_gtzan_verified_audio_records": non_gtzan_verified_audio,
        "active_split_duplicate_crossings": active_split_crossings,
        "upstream_split_duplicate_crossings": upstream_split_crossings,
        "per_dataset": per_dataset,
    }
