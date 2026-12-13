"""Three-layer deduplication verification and deterministic leakage-safe split manager for Schema v2."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import librosa
import numpy as np
import pandas as pd
import soundfile as sf
from sklearn.model_selection import GroupShuffleSplit, StratifiedShuffleSplit

from src.config import PROJECT_ROOT
from src.data.atomic_io import (
    atomic_write_csv,
    atomic_write_parquet,
    atomic_write_text,
    sha256_file,
)
from src.data.canonical_schema_v2 import assert_no_synthetic_records


def _compute_near_dup_fingerprint(audio_path: Path, max_seconds: float = 15.0) -> np.ndarray:
    """Extract lightweight normalized spectral+MFCC fingerprint directly from decoded audio."""
    data, sr = sf.read(str(audio_path), dtype="float32", always_2d=True)
    y = data.mean(axis=1)
    max_samples = int(round(max_seconds * sr))
    if y.size > max_samples:
        start = (y.size - max_samples) // 2
        y = y[start : start + max_samples]
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
    cent = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
    rms = librosa.feature.rms(y=y)[0]
    vec = np.concatenate(
        [
            mfcc.mean(axis=1),
            mfcc.std(axis=1),
            np.array([float(np.mean(cent)), float(np.std(cent)), float(np.mean(rms)), float(np.std(rms))], dtype=np.float64),
        ]
    )
    return vec.astype(np.float64)


def find_near_duplicate_candidates(
    track_ids: list[str],
    labels: list[str],
    splits: list[str],
    feature_matrix: np.ndarray,
    *,
    cosine_threshold: float = 0.992,
    strict_cosine_threshold: float = 0.996,
) -> pd.DataFrame:
    """Identify acoustic near-duplicate candidate pairs without silently deleting records."""
    n = len(track_ids)
    cols = [
        "track_a",
        "track_b",
        "label_a",
        "label_b",
        "split_a",
        "split_b",
        "same_label",
        "cross_split",
        "cosine_similarity",
        "high_confidence_flag",
    ]
    if n < 2:
        return pd.DataFrame(columns=cols)

    # Z-score standardize descriptors before L2 cosine normalization so scales (MFCC vs centroid) balance fairly
    mean = feature_matrix.mean(axis=0, keepdims=True)
    std = feature_matrix.std(axis=0, keepdims=True)
    std[std < 1e-8] = 1.0
    z = (feature_matrix - mean) / std
    norms = np.linalg.norm(z, axis=1, keepdims=True)
    norms[norms < 1e-12] = 1.0
    unit = z / norms

    sim = unit @ unit.T
    tri_i, tri_j = np.triu_indices(n, k=1)
    pair_sims = sim[tri_i, tri_j]
    keep_mask = pair_sims >= cosine_threshold
    sel_i = tri_i[keep_mask]
    sel_j = tri_j[keep_mask]
    sel_s = pair_sims[keep_mask]

    rows = []
    for i, j, s in zip(sel_i.tolist(), sel_j.tolist(), sel_s.tolist()):
        sa, sb = splits[i], splits[j]
        la, lb = labels[i], labels[j]
        rows.append(
            {
                "track_a": track_ids[i],
                "track_b": track_ids[j],
                "label_a": la,
                "label_b": lb,
                "split_a": sa,
                "split_b": sb,
                "same_label": bool(la == lb),
                "cross_split": bool(sa != sb),
                "cosine_similarity": round(float(s), 6),
                "high_confidence_flag": bool(s >= strict_cosine_threshold),
            }
        )
    df_out = pd.DataFrame(rows, columns=cols)
    if not df_out.empty:
        df_out = df_out.sort_values(["cosine_similarity", "track_a", "track_b"], ascending=[False, True, True]).reset_index(drop=True)
    return df_out


def assign_post_dedup_splits(
    df_eligible: pd.DataFrame,
    *,
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    test_ratio: float = 0.15,
    seed: int = 42,
) -> tuple[pd.Series, dict[str, Any]]:
    """Assign deterministic train/validation/test partitions AFTER exact byte deduplication."""
    assert_no_synthetic_records(df_eligible, context="assign_post_dedup_splits")
    if not np.isclose(train_ratio + val_ratio + test_ratio, 1.0, atol=1e-6):
        raise ValueError("train_ratio + val_ratio + test_ratio must equal 1.0")
    if df_eligible.empty:
        raise ValueError("Cannot assign splits on empty eligible dataset")
    if df_eligible["audio_sha256"].nunique() != len(df_eligible):
        raise ValueError("Exact SHA-256 duplicates remain in df_eligible; run Layer-1 deduplication BEFORE splitting.")

    df = df_eligible.reset_index(drop=True)
    n = len(df)
    idx = np.arange(n)
    splits = pd.Series("unassigned", index=df.index, dtype="object")

    has_artists = bool(
        "artist_id" in df.columns
        and df["artist_id"].notna().all()
        and (df["artist_id"].astype(str).str.strip() != "").all()
        and df["artist_id"].astype(str).nunique() >= 3
    )
    rel_val = val_ratio / (train_ratio + val_ratio)

    if has_artists:
        groups = df["artist_id"].astype(str).to_numpy()
        gss_test = GroupShuffleSplit(n_splits=1, test_size=test_ratio, random_state=seed)
        tv_idx, test_idx = next(gss_test.split(idx, groups=groups))
        gss_val = GroupShuffleSplit(n_splits=1, test_size=rel_val, random_state=seed + 1)
        tr_sub, va_sub = next(gss_val.split(tv_idx, groups=groups[tv_idx]))
        train_idx = tv_idx[tr_sub]
        val_idx = tv_idx[va_sub]
        strategy = "artist_grouped_disjoint"
    else:
        y = df["primary_label"].astype(str).to_numpy()
        n_cls = int(len(np.unique(y)))
        min_cls = int(pd.Series(y).value_counts().min())
        if n_cls >= 2 and min_cls >= 3 and int(round(n * test_ratio)) >= n_cls and int(round(n * val_ratio)) >= n_cls:
            sss_test = StratifiedShuffleSplit(n_splits=1, test_size=test_ratio, random_state=seed)
            tv_idx, test_idx = next(sss_test.split(idx, y))
            sss_val = StratifiedShuffleSplit(n_splits=1, test_size=rel_val, random_state=seed + 1)
            tr_sub, va_sub = next(sss_val.split(tv_idx, y[tv_idx]))
            train_idx = tv_idx[tr_sub]
            val_idx = tv_idx[va_sub]
            strategy = "none_stratified_track_only_after_sha_dedup"
        else:
            # Small-fixture fallback preserving proportional label coverage per class
            rng = np.random.default_rng(seed)
            tr_parts, va_parts, te_parts = [], [], []
            for cls in sorted(np.unique(y)):
                c_pos = rng.permutation(idx[y == cls])
                if len(c_pos) >= 3:
                    n_te = max(1, int(round(len(c_pos) * test_ratio)))
                    n_va = max(1, int(round(len(c_pos) * val_ratio)))
                    while n_te + n_va >= len(c_pos):
                        if n_te > 1:
                            n_te -= 1
                        else:
                            n_va = max(1, n_va - 1)
                    te_parts.append(c_pos[:n_te])
                    va_parts.append(c_pos[n_te : n_te + n_va])
                    tr_parts.append(c_pos[n_te + n_va :])
                else:
                    tr_parts.append(c_pos)
            train_idx = np.concatenate(tr_parts)
            val_idx = np.concatenate(va_parts) if va_parts else np.array([], dtype=int)
            test_idx = np.concatenate(te_parts) if te_parts else np.array([], dtype=int)
            strategy = "per_class_deterministic_small_fallback"

    splits.iloc[train_idx] = "train"
    splits.iloc[val_idx] = "validation"
    splits.iloc[test_idx] = "test"

    info = {
        "artist_disjoint_verified": bool(has_artists),
        "grouping_strategy": strategy,
        "random_seed": int(seed),
    }
    return splits, info


def verify_pairwise_split_integrity(
    df_split: pd.DataFrame,
    *,
    artist_disjoint_verified: bool,
    min_train_per_class: int = 2,
    min_eval_per_class: int = 1,
) -> dict[str, Any]:
    """Audit all three pairwise split combinations across track_id, dataset_track_id, SHA-256, and artist_id."""
    partitions = {
        name: df_split[df_split["split"] == name].reset_index(drop=True)
        for name in ("train", "validation", "test")
    }
    pair_names = (("train", "validation"), ("train", "test"), ("validation", "test"))
    pairwise_report: dict[str, Any] = {}
    failures: list[str] = []

    for a_name, b_name in pair_names:
        pa, pb = partitions[a_name], partitions[b_name]
        tid_ov = sorted(set(pa["track_id"]) & set(pb["track_id"]))
        dtid_ov = sorted(set(pa["dataset_track_id"]) & set(pb["dataset_track_id"]))
        sha_ov = sorted(set(pa["audio_sha256"]) & set(pb["audio_sha256"]))
        if artist_disjoint_verified:
            art_ov = sorted(set(pa["artist_id"].dropna().astype(str)) & set(pb["artist_id"].dropna().astype(str)))
            art_field: Any = len(art_ov)
            if art_ov:
                failures.append(f"{a_name}_vs_{b_name}: artist_id overlap={len(art_ov)}")
        else:
            art_field = "NOT_APPLICABLE_MISSING_ARTIST_ID"

        if tid_ov:
            failures.append(f"{a_name}_vs_{b_name}: track_id overlap={len(tid_ov)}")
        if dtid_ov:
            failures.append(f"{a_name}_vs_{b_name}: dataset_track_id overlap={len(dtid_ov)}")
        if sha_ov:
            failures.append(f"{a_name}_vs_{b_name}: audio_sha256 overlap={len(sha_ov)}")

        pairwise_report[f"{a_name}_vs_{b_name}"] = {
            "track_id_overlap": len(tid_ov),
            "dataset_track_id_overlap": len(dtid_ov),
            "audio_sha256_overlap": len(sha_ov),
            "artist_id_overlap": art_field,
        }

    class_support: dict[str, dict[str, int]] = {}
    for sp_name, part in partitions.items():
        if part.empty:
            failures.append(f"Empty split partition: {sp_name}")
            class_support[sp_name] = {}
            continue
        counts = {str(k): int(v) for k, v in part["primary_label"].value_counts().sort_index().items()}
        class_support[sp_name] = counts
        floor = min_train_per_class if sp_name == "train" else min_eval_per_class
        if min(counts.values()) < floor:
            failures.append(f"{sp_name} minimum class count {min(counts.values())} < {floor}")

    all_classes = {str(c) for c in df_split["primary_label"].unique()}
    for sp_name, counts in class_support.items():
        missing_cls = sorted(all_classes - set(counts))
        if missing_cls:
            failures.append(f"{sp_name} missing class coverage: {missing_cls}")

    if failures:
        status = "FAIL"
    elif artist_disjoint_verified:
        status = "PASS_FULL_DISJOINT"
    else:
        status = "PASS_TRACK_ONLY_NO_ARTIST_ID"

    return {
        "status": status,
        "failures": failures,
        "split_sizes": {k: int(len(v)) for k, v in partitions.items()},
        "pairwise_checks": pairwise_report,
        "class_support_by_split": class_support,
        "artist_disjoint_verified": bool(artist_disjoint_verified),
    }


def build_gtzan_splits_and_dedup_v2(
    *,
    migration_dir: Path | None = None,
    source_root: Path | None = None,
    output_dir: Path | None = None,
    seed: int = 42,
    cosine_threshold: float = 0.992,
    scan_near_duplicates: bool = True,
) -> dict[str, Any]:
    """Execute Phase 3 three-layer dedup & split pipeline from verified Phase 2 migration outputs."""
    mig_root = Path(migration_dir) if migration_dir is not None else (PROJECT_ROOT / "data" / "processed" / "migration" / "gtzan")
    src_root = Path(source_root) if source_root is not None else (PROJECT_ROOT / "data" / "backup" / "gtzan")
    out_root = Path(output_dir) if output_dir is not None else (PROJECT_ROOT / "data" / "processed" / "splits" / "gtzan_v2")

    df_elig = pd.read_parquet(mig_root / "eligible_tracks.parquet").copy()
    df_map = pd.read_csv(mig_root / "source_to_canonical_mapping.csv")

    if df_elig["audio_sha256"].nunique() != len(df_elig):
        raise AssertionError("Phase 3 invariant violated: exact duplicate hashes found in eligible_tracks.parquet")

    splits_s, split_meta = assign_post_dedup_splits(df_elig, seed=seed)
    df_split = df_elig[
        ["track_id", "dataset_id", "dataset_track_id", "artist_id", "audio_path", "audio_sha256", "primary_label"]
    ].copy()
    df_split["split"] = splits_s.to_numpy()

    integrity = verify_pairwise_split_integrity(
        df_split,
        artist_disjoint_verified=split_meta["artist_disjoint_verified"],
    )
    if integrity["status"] == "FAIL":
        raise AssertionError(f"Split integrity failed: {integrity['failures']}")

    # Layer 1 duplicate mapping table (preserving all excluded & quarantined lineages explicitly)
    dup_df = df_map[df_map["disposition"] != "ELIGIBLE"].copy().reset_index(drop=True)

    # Layer 2 non-destructive acoustic near-duplicate scan
    if scan_near_duplicates:
        vecs = [
            _compute_near_dup_fingerprint(src_root / str(rel))
            for rel in df_split["audio_path"].tolist()
        ]
        feat_mat = np.vstack(vecs)
        near_df = find_near_duplicate_candidates(
            df_split["track_id"].tolist(),
            df_split["primary_label"].astype(str).tolist(),
            df_split["split"].tolist(),
            feat_mat,
            cosine_threshold=cosine_threshold,
            strict_cosine_threshold=0.996,
        )
    else:
        near_df = find_near_duplicate_candidates([], [], [], np.empty((0, 1)), cosine_threshold=cosine_threshold)

    out_root.mkdir(parents=True, exist_ok=True)
    p_split_pq = atomic_write_parquet(df_split, out_root / "split_assignments.parquet")
    p_split_csv = atomic_write_csv(df_split, out_root / "split_assignments.csv")
    p_dup_csv = atomic_write_csv(dup_df, out_root / "duplicate_mapping.csv")
    p_near_csv = atomic_write_csv(near_df, out_root / "near_duplicate_candidates.csv")

    cross_split_near = int(near_df["cross_split"].sum()) if not near_df.empty else 0
    high_conf_near = int(near_df["high_confidence_flag"].sum()) if not near_df.empty else 0
    cross_split_high_conf_near = int((near_df["cross_split"] & near_df["high_confidence_flag"]).sum()) if not near_df.empty else 0

    artifacts = {
        p.name: {"bytes": int(p.stat().st_size), "sha256": sha256_file(p)}
        for p in (p_split_pq, p_split_csv, p_dup_csv, p_near_csv)
    }

    manifest = {
        "dataset_id": "gtzan",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "migration_manifest_sha256": sha256_file(mig_root / "migration_manifest.json") if (mig_root / "migration_manifest.json").is_file() else None,
        "split_status": integrity["status"],
        "split_sizes": integrity["split_sizes"],
        "total_eligible_split": int(len(df_split)),
        "layer_1_exact_sha_dedup": {
            "residual_duplicate_hashes_in_splits": 0,
            "excluded_exact_duplicates": int((dup_df["exclusion_reason"] == "EXACT_SHA_DUPLICATE").sum()),
            "quarantined_conflicting_sha": int((dup_df["exclusion_reason"] == "CONFLICTING_LABEL_SHA").sum()),
            "quarantined_corrupt_audio": int((dup_df["exclusion_reason"] == "CORRUPT_AUDIO").sum()),
        },
        "layer_2_near_duplicate_scan": {
            "executed": bool(scan_near_duplicates),
            "descriptor": "15s_mono_13mfcc_centroid_rms_zscore_cosine",
            "cosine_threshold": float(cosine_threshold),
            "strict_cosine_threshold": 0.996,
            "candidate_pairs_total": int(len(near_df)),
            "high_confidence_pairs_total": high_conf_near,
            "cross_split_candidate_pairs": cross_split_near,
            "cross_split_high_confidence_pairs": cross_split_high_conf_near,
            "silent_deletions_performed": 0,
        },
        "layer_3_artist_grouping": {
            "grouping_strategy": split_meta["grouping_strategy"],
            "artist_disjoint_verified": bool(split_meta["artist_disjoint_verified"]),
            "disclosure": (
                "GTZAN lacks upstream artist metadata (artist_id is 100% None). Stratified track-level splitting "
                "was applied after Layer-1 byte-SHA deduplication; same-artist/recording overlap cannot be excluded "
                "(Sturm, 2013)."
            ),
        },
        "random_seed": int(seed),
        "pairwise_checks": integrity["pairwise_checks"],
        "class_support_by_split": integrity["class_support_by_split"],
        "artifacts": artifacts,
    }
    p_man = atomic_write_text(out_root / "split_manifest.json", json.dumps(manifest, indent=2))
    manifest["split_manifest_sha256"] = sha256_file(p_man)
    return manifest
