"""Reproducible real-data single-label model training, baseline comparison, CV, CIs, and provenance for GTZAN Schema v2."""

from __future__ import annotations

import hashlib
import json
import math
import os
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import librosa
import numpy as np
import pandas as pd
import sklearn
import soundfile as sf
from sklearn.calibration import CalibratedClassifierCV
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import ExtraTreesClassifier, HistGradientBoostingClassifier, RandomForestClassifier, VotingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.svm import SVC, LinearSVC

from src.config import PROJECT_ROOT
from src.data.atomic_io import atomic_write_text, sha256_file
from src.data.canonical_schema_v2 import assert_no_synthetic_records, validate_canonical_v2_dataframe
from src.evaluation.metrics import evaluate_single_label_predictions
from src.feature_extraction.extractor import FEATURE_NAMES, extract_features_from_waveform, select_deterministic_window
from src.preprocessing.dataset_builder import select_model_features

MODEL_TRAINER_VERSION = "gtzan_v2_trainer_1.0.0"


def _sanitize_json(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {str(k): _sanitize_json(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_sanitize_json(v) for v in obj]
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating, float)):
        v = float(obj)
        return None if (math.isnan(v) or math.isinf(v)) else v
    if isinstance(obj, (np.bool_, bool)):
        return bool(obj)
    if isinstance(obj, np.ndarray):
        return _sanitize_json(obj.tolist())
    return obj


def _compute_mel_summary_by_ids(track_ids: list[str], mel_npz_path: Path) -> np.ndarray:
    """Compute aligned (N, 192) mean/std/max Mel band summaries from finite cached float16 spectrograms."""
    rows: list[np.ndarray] = []
    with np.load(mel_npz_path) as npz:
        keys = set(npz.files)
        for tid in track_ids:
            if tid not in keys:
                raise KeyError(f"Track {tid!r} missing from Mel spectrogram cache {mel_npz_path}")
            arr = np.asarray(npz[tid], dtype=np.float32)
            if arr.ndim != 2 or not bool(np.all(np.isfinite(arr))):
                raise ValueError(f"Invalid Mel tensor for {tid!r}: shape={arr.shape}")
            rows.append(np.concatenate([arr.mean(axis=1), arr.std(axis=1), arr.max(axis=1)], axis=0))
    return np.vstack(rows).astype(np.float64)


def _single_label_bootstrap_ci(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    *,
    n_bootstrap: int = 1000,
    confidence_level: float = 0.95,
    seed: int = 42,
) -> dict[str, dict[str, float]]:
    rng = np.random.default_rng(seed)
    n = len(y_true)
    accs: list[float] = []
    mf1s: list[float] = []
    for _ in range(n_bootstrap):
        idx = rng.integers(0, n, size=n)
        yt, yp = y_true[idx], y_pred[idx]
        accs.append(float(accuracy_score(yt, yp)))
        mf1s.append(float(f1_score(yt, yp, average="macro", zero_division=0)))
    alpha = (1.0 - confidence_level) / 2.0
    out: dict[str, dict[str, float]] = {}
    for metric, vals in (("accuracy", accs), ("macro_f1", mf1s)):
        out[metric] = {
            "lower": float(np.quantile(vals, alpha)),
            "median": float(np.quantile(vals, 0.5)),
            "upper": float(np.quantile(vals, 1.0 - alpha)),
            "confidence_level": float(confidence_level),
            "n_bootstrap": int(n_bootstrap),
        }
    return out


def _git_head_sha() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=PROJECT_ROOT, text=True).strip()
    except Exception:
        return "unknown"


def train_and_evaluate_gtzan_v2(
    *,
    migration_dir: Path | None = None,
    split_dir: Path | None = None,
    cache_dir: Path | None = None,
    output_dir: Path | None = None,
    seed: int = 42,
    save_artifacts: bool = True,
) -> dict[str, Any]:
    """Train and evaluate single-label models exclusively on verified Schema v2 GTZAN real audio."""
    mig_root = Path(migration_dir) if migration_dir is not None else (PROJECT_ROOT / "data" / "processed" / "migration" / "gtzan")
    spl_root = Path(split_dir) if split_dir is not None else (PROJECT_ROOT / "data" / "processed" / "splits" / "gtzan_v2")
    cac_root = Path(cache_dir) if cache_dir is not None else (PROJECT_ROOT / "data" / "processed" / "cache_v2" / "gtzan" / "acoustic")
    exp_root = Path(output_dir) if output_dir is not None else (PROJECT_ROOT / "models" / "experiments" / "gtzan_v2")

    df_elig = pd.read_parquet(mig_root / "eligible_tracks.parquet")
    assert_no_synthetic_records(df_elig, context="gtzan_v2_trainer:eligible_tracks")
    val_res = validate_canonical_v2_dataframe(
        df_elig,
        task_type="single_label",
        validation_mode="training",
        allow_internal_poc=True,
        require_single_dataset=True,
    )
    if not val_res.valid:
        raise ValueError(f"Canonical v2 training validation failed: {val_res.summary_by_error_code}")

    df_splits = pd.read_parquet(spl_root / "split_assignments.parquet")
    assert_no_synthetic_records(df_splits, context="gtzan_v2_trainer:split_assignments")
    df_feat = pd.read_parquet(cac_root / "features.parquet")
    assert_no_synthetic_records(df_feat, context="gtzan_v2_trainer:acoustic_cache")
    if {"split", "primary_label", "target_labels"} & set(df_feat.columns):
        raise AssertionError("Acoustic cache violates Phase 4 decoupling contract by embedding split/label columns.")

    # Enforce strict 1-to-1 SHA-256 & track_id alignment across migration, split, and acoustic cache
    merged = (
        df_elig[["track_id", "dataset_id", "dataset_track_id", "audio_sha256", "primary_label"]]
        .merge(df_splits[["track_id", "audio_sha256", "split"]], on=["track_id", "audio_sha256"], how="inner")
        .merge(df_feat[["track_id", "audio_sha256", "extractor_fingerprint", *FEATURE_NAMES]], on=["track_id", "audio_sha256"], how="inner")
    )
    if len(merged) != len(df_elig) or len(merged) != len(df_splits) or len(merged) != len(df_feat):
        raise AssertionError(
            f"Alignment mismatch: eligible={len(df_elig)}, splits={len(df_splits)}, cache={len(df_feat)}, joined={len(merged)}"
        )
    if merged["audio_sha256"].nunique() != len(merged):
        raise AssertionError("Duplicate audio_sha256 detected in training join.")

    # Verify pairwise zero SHA overlap once more
    for s_a, s_b in (("train", "validation"), ("train", "test"), ("validation", "test")):
        ha = set(merged.loc[merged["split"] == s_a, "audio_sha256"])
        hb = set(merged.loc[merged["split"] == s_b, "audio_sha256"])
        if ha & hb:
            raise AssertionError(f"Cross-split SHA leakage detected between {s_a} and {s_b}")

    mel_npz = cac_root / "mel_spectrograms.npz"
    X_mel = _compute_mel_summary_by_ids(merged["track_id"].tolist(), mel_npz)
    X_tab = select_model_features(merged, list(FEATURE_NAMES), require_all_allowed=True).to_numpy(dtype=np.float64)
    X_hyb = np.hstack([X_tab, X_mel])

    le = LabelEncoder()
    y_all = le.fit_transform(merged["primary_label"].astype(str).to_numpy())
    class_names = [str(c) for c in le.classes_]

    tr_mask = (merged["split"] == "train").to_numpy()
    va_mask = (merged["split"] == "validation").to_numpy()
    te_mask = (merged["split"] == "test").to_numpy()
    tv_mask = tr_mask | va_mask

    y_tr, y_va, y_te = y_all[tr_mask], y_all[va_mask], y_all[te_mask]
    inputs_map = {
        "librosa_65f": (X_tab[tr_mask], X_tab[va_mask], X_tab[te_mask], X_tab[tv_mask]),
        "log_mel_192d": (X_mel[tr_mask], X_mel[va_mask], X_mel[te_mask], X_mel[tv_mask]),
        "hybrid_257d": (X_hyb[tr_mask], X_hyb[va_mask], X_hyb[te_mask], X_hyb[tv_mask]),
    }

    min_tr_cnt = int(pd.Series(y_tr).value_counts().min())
    cv_folds = max(2, min(3, min_tr_cnt))

    candidate_specs: list[tuple[str, str, Any]] = [
        (
            "DummyPriorBaseline_65f",
            "librosa_65f",
            Pipeline([("imputer", SimpleImputer(strategy="median")), ("clf", DummyClassifier(strategy="prior", random_state=seed))]),
        ),
        (
            "LogisticRegression_65f",
            "librosa_65f",
            Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler()), ("clf", LogisticRegression(C=1.0, max_iter=2000, random_state=seed))]),
        ),
        (
            "RandomForest_65f",
            "librosa_65f",
            Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler()), ("clf", RandomForestClassifier(n_estimators=300, random_state=seed, n_jobs=-1))]),
        ),
        (
            "LinearSVC_Calibrated_65f",
            "librosa_65f",
            Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler()), ("clf", CalibratedClassifierCV(LinearSVC(random_state=seed, max_iter=3000), cv=cv_folds))]),
        ),
        (
            "HistGradientBoosting_65f",
            "librosa_65f",
            Pipeline([("imputer", SimpleImputer(strategy="median")), ("clf", HistGradientBoostingClassifier(max_iter=200, learning_rate=0.08, random_state=seed))]),
        ),
        (
            "MelSpectrogramMLP_192d",
            "log_mel_192d",
            Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler()), ("clf", MLPClassifier(hidden_layer_sizes=(128, 64), alpha=1e-3, max_iter=350, early_stopping=len(y_tr) >= 50, random_state=seed))]),
        ),
        (
            "HybridRBF_SVC_257d",
            "hybrid_257d",
            Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler()), ("clf", SVC(C=5.0, kernel="rbf", gamma="scale", probability=True, random_state=seed))]),
        ),
        (
            "HybridExtraTrees_257d",
            "hybrid_257d",
            Pipeline([("imputer", SimpleImputer(strategy="median")), ("clf", ExtraTreesClassifier(n_estimators=400, random_state=seed, n_jobs=-1))]),
        ),
        (
            "HybridMLP_257d",
            "hybrid_257d",
            Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler()), ("clf", MLPClassifier(hidden_layer_sizes=(192, 96), alpha=0.01, max_iter=400, early_stopping=len(y_tr) >= 50, random_state=seed))]),
        ),
        (
            "HybridSoftVoting_257d",
            "hybrid_257d",
            Pipeline(
                [
                    ("imputer", SimpleImputer(strategy="median")),
                    ("scaler", StandardScaler()),
                    (
                        "clf",
                        VotingClassifier(
                            estimators=[
                                ("svc", SVC(C=5.0, kernel="rbf", gamma="scale", probability=True, random_state=seed)),
                                ("lr", LogisticRegression(C=0.5, max_iter=2000, random_state=seed)),
                                ("et", ExtraTreesClassifier(n_estimators=400, random_state=seed, n_jobs=-1)),
                            ],
                            voting="soft",
                            weights=[2, 1, 1],
                        ),
                    ),
                ]
            ),
        ),
    ]

    model_results: dict[str, Any] = {}
    trained_pipes: dict[str, tuple[str, Any]] = {}
    test_preds: dict[str, tuple[np.ndarray, np.ndarray | None]] = {}

    best_name = ""
    best_val_f1 = -1.0

    for name, feat_key, pipe in candidate_specs:
        X_tr_m, X_va_m, X_te_m, _ = inputs_map[feat_key]
        pipe.fit(X_tr_m, y_tr)

        va_pred = pipe.predict(X_va_m)
        va_scores = pipe.predict_proba(X_va_m) if hasattr(pipe, "predict_proba") else None
        va_eval = evaluate_single_label_predictions(y_va, va_pred, va_scores, class_names)

        te_pred = pipe.predict(X_te_m)
        te_scores = pipe.predict_proba(X_te_m) if hasattr(pipe, "predict_proba") else None
        te_eval = evaluate_single_label_predictions(y_te, te_pred, te_scores, class_names)
        cls_rep = classification_report(
            y_te,
            te_pred,
            labels=list(range(len(class_names))),
            target_names=class_names,
            zero_division=0,
            output_dict=True,
        )

        model_results[name] = {
            "feature_input": feat_key,
            "feature_dims": int(X_tr_m.shape[1]),
            "validation_aggregate": va_eval["aggregate"],
            "test_aggregate": te_eval["aggregate"],
            "test_per_class": te_eval["per_label_df"].to_dict(orient="records"),
            "confusion_matrix": te_eval["confusion_matrix"],
            "sklearn_classification_report": cls_rep,
            "class_names": class_names,
        }
        trained_pipes[name] = (feat_key, pipe)
        test_preds[name] = (te_pred, te_scores)

        val_mf1 = float(va_eval["aggregate"]["macro_f1"])
        if name != "DummyPriorBaseline_65f" and val_mf1 > best_val_f1:
            best_val_f1 = val_mf1
            best_name = name

    # Stratified K-Fold CV strictly over train+validation (NEVER touching test!)
    best_feat_key, best_pipe = trained_pipes[best_name]
    _, _, _, X_tv_best = inputs_map[best_feat_key]
    y_tv = y_all[tv_mask]
    n_splits_cv = min(5, int(pd.Series(y_tv).value_counts().min()))
    cv = StratifiedKFold(n_splits=n_splits_cv, shuffle=True, random_state=seed)
    cv_scores = cross_validate(
        best_pipe,
        X_tv_best,
        y_tv,
        cv=cv,
        scoring=("accuracy", "f1_macro"),
        n_jobs=1,
    )
    cv_summary = {
        "scope": "train_plus_validation_only_no_test_leakage",
        "n_samples": int(len(y_tv)),
        "n_splits": int(n_splits_cv),
        "cv_accuracy_mean": float(np.mean(cv_scores["test_accuracy"])),
        "cv_accuracy_std": float(np.std(cv_scores["test_accuracy"], ddof=1)),
        "cv_macro_f1_mean": float(np.mean(cv_scores["test_f1_macro"])),
        "cv_macro_f1_std": float(np.std(cv_scores["test_f1_macro"], ddof=1)),
    }

    best_te_pred, best_te_scores = test_preds[best_name]
    bootstrap_ci = _single_label_bootstrap_ci(y_te, best_te_pred, n_bootstrap=1000, seed=seed)

    # Error analysis on held-out test set
    near_dup_path = spl_root / "near_duplicate_candidates.csv"
    near_dup_cross_tracks: set[str] = set()
    if near_dup_path.is_file():
        nd_df = pd.read_csv(near_dup_path)
        for row in nd_df[nd_df["cross_split"]].itertuples(index=False):
            near_dup_cross_tracks.add(str(row.track_a))
            near_dup_cross_tracks.add(str(row.track_b))

    te_meta = merged.loc[te_mask].reset_index(drop=True)
    misclassified: list[dict[str, Any]] = []
    confusion_pairs: dict[tuple[str, str], int] = {}
    for pos in range(len(te_meta)):
        t_idx, p_idx = int(y_te[pos]), int(best_te_pred[pos])
        if t_idx != p_idx:
            t_lbl, p_lbl = class_names[t_idx], class_names[p_idx]
            confusion_pairs[(t_lbl, p_lbl)] = confusion_pairs.get((t_lbl, p_lbl), 0) + 1
            conf = float(best_te_scores[pos, p_idx]) if best_te_scores is not None else None
            tid = str(te_meta.loc[pos, "track_id"])
            misclassified.append(
                {
                    "track_id": tid,
                    "true_label": t_lbl,
                    "predicted_label": p_lbl,
                    "predicted_probability": round(conf, 4) if conf is not None else None,
                    "cross_split_layer2_near_dup_flag": tid in near_dup_cross_tracks,
                }
            )
    top_confusions = [
        {"true_label": k[0], "predicted_label": k[1], "count": int(v)}
        for k, v in sorted(confusion_pairs.items(), key=lambda kv: (-kv[1], kv[0][0], kv[0][1]))
    ]
    error_analysis = {
        "best_model": best_name,
        "test_total": int(len(te_meta)),
        "test_correct": int(len(te_meta) - len(misclassified)),
        "test_misclassified_count": int(len(misclassified)),
        "test_error_rate": float(len(misclassified) / len(te_meta)),
        "top_confusion_pairs": top_confusions,
        "misclassified_tracks": misclassified,
    }

    # Baseline comparison table on identical held-out test set
    dummy_agg = model_results["DummyPriorBaseline_65f"]["test_aggregate"]
    lr_agg = model_results["LogisticRegression_65f"]["test_aggregate"]
    svc_agg = model_results["LinearSVC_Calibrated_65f"]["test_aggregate"]
    best_agg = model_results[best_name]["test_aggregate"]

    baseline_comparison = {
        "evaluation_split": "test",
        "test_size": int(len(y_te)),
        "best_model": best_name,
        "best_test_accuracy": best_agg["accuracy"],
        "best_test_macro_f1": best_agg["macro_f1"],
        "delta_vs_dummy_prior": {
            "accuracy": float(best_agg["accuracy"] - dummy_agg["accuracy"]),
            "macro_f1": float(best_agg["macro_f1"] - dummy_agg["macro_f1"]),
        },
        "delta_vs_logistic_65f": {
            "accuracy": float(best_agg["accuracy"] - lr_agg["accuracy"]),
            "macro_f1": float(best_agg["macro_f1"] - lr_agg["macro_f1"]),
        },
        "delta_vs_linearsvc_65f": {
            "accuracy": float(best_agg["accuracy"] - svc_agg["accuracy"]),
            "macro_f1": float(best_agg["macro_f1"] - svc_agg["macro_f1"]),
        },
        "beats_dummy_baseline": bool(best_agg["macro_f1"] > dummy_agg["macro_f1"]),
        "beats_65f_logistic": bool(best_agg["macro_f1"] > lr_agg["macro_f1"]),
        "beats_65f_linearsvc": bool(best_agg["macro_f1"] > svc_agg["macro_f1"]),
    }

    leaderboard = sorted(
        [
            {
                "model": m_name,
                "feature_input": m_res["feature_input"],
                "feature_dims": m_res["feature_dims"],
                "val_macro_f1": m_res["validation_aggregate"]["macro_f1"],
                "val_accuracy": m_res["validation_aggregate"]["accuracy"],
                "test_macro_f1": m_res["test_aggregate"]["macro_f1"],
                "test_micro_f1": m_res["test_aggregate"]["micro_f1"],
                "test_weighted_f1": m_res["test_aggregate"]["weighted_f1"],
                "test_macro_precision": m_res["test_aggregate"]["macro_precision"],
                "test_macro_recall": m_res["test_aggregate"]["macro_recall"],
                "test_balanced_accuracy": m_res["test_aggregate"]["balanced_accuracy"],
                "test_accuracy": m_res["test_aggregate"]["accuracy"],
                "test_map": m_res["test_aggregate"]["map"],
            }
            for m_name, m_res in model_results.items()
        ],
        key=lambda row: float(row["val_macro_f1"] or 0.0),
        reverse=True,
    )

    trained_at = datetime.now(timezone.utc).isoformat()
    ext_fingerprint = str(merged["extractor_fingerprint"].iloc[0])
    mig_man_sha = sha256_file(mig_root / "migration_manifest.json") if (mig_root / "migration_manifest.json").is_file() else None
    spl_man_sha = sha256_file(spl_root / "split_manifest.json") if (spl_root / "split_manifest.json").is_file() else None
    feat_sha = sha256_file(cac_root / "features.parquet")
    mel_sha = sha256_file(mel_npz)

    report = {
        "dataset_id": "gtzan",
        "schema_version": "canonical_schema_v2",
        "taxonomy_name": "gtzan_10_genres",
        "task_type": "single_label",
        "policy_disposition": "INTERNAL_POC_ONLY",
        "promoted_to_production": False,
        "verified_real_data": True,
        "trained_at_utc": trained_at,
        "random_seed": int(seed),
        "selection_split": "validation",
        "evaluation_split": "test",
        "best_model": best_name,
        "best_feature_input": best_feat_key,
        "split_sizes": {"train": int(tr_mask.sum()), "validation": int(va_mask.sum()), "test": int(te_mask.sum())},
        "total_clean_tracks": int(len(merged)),
        "feature_count": len(FEATURE_NAMES),
        "mel_spectrogram_used": True,
        "class_names": class_names,
        "num_classes": len(class_names),
        "cv_train_val_only": cv_summary,
        "test_bootstrap_95ci": bootstrap_ci,
        "baseline_comparison": baseline_comparison,
        "error_analysis_summary": {
            "test_misclassified_count": error_analysis["test_misclassified_count"],
            "test_error_rate": error_analysis["test_error_rate"],
            "top_confusion_pairs": top_confusions[:8],
        },
        "leakage_warnings": [
            "Layer-1 byte-SHA deduplication completed BEFORE stratified splitting (0 exact duplicates across splits).",
            "GTZAN lacks upstream artist_id metadata; artist_disjoint_verified=False (Sturm, 2013 caveat).",
            "Dataset carries RESEARCH_ONLY_UNCLEAR_COPYRIGHT; artifact remains isolated under models/experiments/gtzan_v2/.",
        ],
        "leaderboard": leaderboard,
        "models": model_results,
    }

    config_snapshot = {
        "dataset_id": "gtzan",
        "taxonomy_name": "gtzan_10_genres",
        "task_type": "single_label",
        "policy_disposition": "INTERNAL_POC_ONLY",
        "random_seed": int(seed),
        "best_model": best_name,
        "best_feature_input": best_feat_key,
        "feature_names": list(FEATURE_NAMES),
        "mel_summary_dims": int(X_mel.shape[1]),
        "hybrid_dims": int(X_hyb.shape[1]),
        "trainer_version": MODEL_TRAINER_VERSION,
        "git_head_sha": _git_head_sha(),
        "extractor_fingerprint": ext_fingerprint,
        "dataset_manifest_sha256": mig_man_sha,
        "split_manifest_sha256": spl_man_sha,
        "feature_cache_parquet_sha256": feat_sha,
        "mel_npz_sha256": mel_sha,
        "target_encoder": {"type": "LabelEncoder", "classes": class_names},
        "software_versions": {
            "python": platform.python_version(),
            "scikit_learn": sklearn.__version__,
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "librosa": librosa.__version__,
            "soundfile": sf.__version__,
            "joblib": joblib.__version__,
        },
    }

    clean_report = _sanitize_json(report)
    clean_config = _sanitize_json(config_snapshot)
    clean_err = _sanitize_json(error_analysis)

    if save_artifacts:
        exp_root.mkdir(parents=True, exist_ok=True)
        bundle_path = exp_root / "model_bundle.joblib"
        tmp_bundle = bundle_path.with_name(f".{bundle_path.name}.{os.getpid()}.tmp")
        try:
            joblib.dump(
                {
                    "dataset_id": "gtzan",
                    "schema_version": "canonical_schema_v2",
                    "policy_disposition": "INTERNAL_POC_ONLY",
                    "taxonomy_name": "gtzan_10_genres",
                    "task_type": "single_label",
                    "best_model": best_name,
                    "feature_input": best_feat_key,
                    "pipeline": best_pipe,
                    "class_names": class_names,
                    "target_encoder": {"type": "LabelEncoder", "classes": class_names},
                    "feature_names": list(FEATURE_NAMES),
                    "mel_summary_dims": int(X_mel.shape[1]),
                    "verified_real_data": True,
                    "extractor_fingerprint": ext_fingerprint,
                    "dataset_manifest_sha256": mig_man_sha,
                    "split_manifest_sha256": spl_man_sha,
                },
                tmp_bundle,
            )
            os.replace(tmp_bundle, bundle_path)
        finally:
            if tmp_bundle.exists():
                tmp_bundle.unlink(missing_ok=True)

        model_sha256 = sha256_file(bundle_path)
        clean_report["model_sha256"] = model_sha256

        p_cfg = atomic_write_text(exp_root / "model_config.json", json.dumps(clean_config, indent=2))
        p_err = atomic_write_text(exp_root / "error_analysis.json", json.dumps(clean_err, indent=2))
        p_rep = atomic_write_text(exp_root / "evaluation_report.json", json.dumps(clean_report, indent=2))

        provenance_doc = {
            "artifact_dir": str(exp_root),
            "dataset_id": "gtzan",
            "policy_disposition": "INTERNAL_POC_ONLY",
            "promoted_to_production": False,
            "spotify_data_used": False,
            "synthetic_data_used": False,
            "trained_at_utc": trained_at,
            "training_seed": int(seed),
            "trainer_version": MODEL_TRAINER_VERSION,
            "git_commit_sha": config_snapshot["git_head_sha"],
            "model_bundle_file": bundle_path.name,
            "model_bundle_bytes": int(bundle_path.stat().st_size),
            "model_sha256": model_sha256,
            "dataset_manifest_sha256": mig_man_sha,
            "split_manifest_sha256": spl_man_sha,
            "feature_cache_parquet_sha256": feat_sha,
            "mel_npz_sha256": mel_sha,
            "extractor_fingerprint": ext_fingerprint,
            "evaluation_report_sha256": sha256_file(p_rep),
            "model_config_sha256": sha256_file(p_cfg),
            "error_analysis_sha256": sha256_file(p_err),
            "software_versions": clean_config["software_versions"],
        }
        atomic_write_text(exp_root / "model_provenance.json", json.dumps(provenance_doc, indent=2))
        clean_report["artifact_dir"] = str(exp_root)

    return clean_report


def predict_gtzan_v2_poc_from_waveform(
    waveform: np.ndarray,
    sr: int,
    features_dict: dict[str, Any] | None = None,
    *,
    bundle_dir: Path | None = None,
) -> dict[str, Any]:
    """Run experimental GTZAN Schema v2 (10-genre, INTERNAL_POC_ONLY) inference on an in-memory waveform."""
    if sr is None or int(sr) <= 0:
        raise ValueError(f"Sample rate must be positive for GTZAN v2 inference (got {sr!r}).")
    wave_arr = np.asarray(waveform, dtype=np.float32)
    if wave_arr.ndim != 1 or wave_arr.size == 0:
        raise ValueError("Waveform must be a non-empty 1-D mono array.")
    if not bool(np.all(np.isfinite(wave_arr))):
        raise ValueError("Waveform contains NaN or Inf values.")

    exp_root = Path(bundle_dir) if bundle_dir is not None else (PROJECT_ROOT / "models" / "experiments" / "gtzan_v2")
    bundle_path = exp_root / "model_bundle.joblib"
    if not bundle_path.is_file():
        if features_dict is not None:
            missing_default = [name for name in FEATURE_NAMES if name not in features_dict]
            if missing_default:
                raise ValueError(
                    f"Missing required audio features for GTZAN v2 inference: {missing_default[:5]}"
                )
        return {
            "available": False,
            "model_status_code": "MODEL_NOT_PACKAGED",
            "best_model": "HybridSoftVoting_257d",
            "policy_disposition": "INTERNAL_POC_ONLY",
            "promoted_to_production": False,
            "reason": (
                "MODEL_NOT_PACKAGED: Chưa có gói mô hình chuẩn GTZAN v2 (HybridSoftVoting_257d) trong môi trường hiện tại — "
                "suy luận POC bị tắt và không fallback sang mô hình cũ."
            ),
        }

    try:
        bundle = joblib.load(bundle_path)
    except Exception as exc:
        return {
            "available": False,
            "model_status_code": "MODEL_NOT_AVAILABLE",
            "best_model": "HybridSoftVoting_257d",
            "policy_disposition": "INTERNAL_POC_ONLY",
            "promoted_to_production": False,
            "reason": (
                f"MODEL_NOT_AVAILABLE: Không thể nạp model bundle GTZAN v2 (HybridSoftVoting_257d) trong môi trường thực thi hiện tại "
                f"({type(exc).__name__}: {exc}). Đã tắt suy luận POC an toàn."
            ),
        }
    feature_names = [str(c) for c in bundle.get("feature_names", FEATURE_NAMES)]
    feats = features_dict if features_dict is not None else extract_features_from_waveform(wave_arr, sr=int(sr))
    missing_feats = [name for name in feature_names if name not in feats]
    if missing_feats:
        raise ValueError(f"Missing required audio features for GTZAN v2 inference: {missing_feats[:5]}")
    x_tab = np.asarray([[float(feats[name]) for name in feature_names]], dtype=np.float64)
    if not bool(np.all(np.isfinite(x_tab))):
        raise ValueError("Audio feature vector contains NaN or Inf values.")

    feat_input = str(bundle.get("feature_input", "librosa_65f"))
    if feat_input in {"log_mel_192d", "hybrid_257d"}:
        from src.feature_extraction.pipeline import compute_log_mel_spectrogram

        win = select_deterministic_window(waveform, int(sr), max_seconds=30.0)
        mel = compute_log_mel_spectrogram(
            win,
            sr=int(sr),
            n_mels=64,
            n_fft=2048,
            hop_length=512,
            window_seconds=30.0,
            target_frames=128,
        ).astype(np.float32)
        mel_summary = np.concatenate([mel.mean(axis=1), mel.std(axis=1), mel.max(axis=1)], axis=0).astype(np.float64)
        x_mel = mel_summary.reshape(1, -1)
        x_in = x_mel if feat_input == "log_mel_192d" else np.hstack([x_tab, x_mel])
    else:
        x_in = x_tab

    pipe = bundle["pipeline"]
    expected_in_dims = getattr(pipe, "n_features_in_", None)
    if expected_in_dims is not None and int(x_in.shape[1]) != int(expected_in_dims):
        raise ValueError(
            f"Feature dimension mismatch for GTZAN v2 inference: expected {expected_in_dims}, got {x_in.shape[1]}"
        )
    class_names = [str(c) for c in bundle["class_names"]]
    pred_raw = int(pipe.predict(x_in)[0])
    pred_genre = class_names[pred_raw] if 0 <= pred_raw < len(class_names) else str(pred_raw)

    top_probs: list[dict[str, Any]] = []
    if hasattr(pipe, "predict_proba"):
        probs = pipe.predict_proba(x_in)[0]
        pipe_classes = [int(c) for c in getattr(pipe, "classes_", range(len(class_names)))]
        scored = [
            {
                "genre": class_names[cid] if 0 <= cid < len(class_names) else str(cid),
                "probability": round(float(p), 4),
            }
            for cid, p in zip(pipe_classes, probs.tolist())
        ]
        top_probs = sorted(scored, key=lambda item: item["probability"], reverse=True)

    prov_path = exp_root / "model_provenance.json"
    model_sha = None
    if prov_path.is_file():
        try:
            model_sha = json.loads(prov_path.read_text(encoding="utf-8")).get("model_sha256")
        except (OSError, json.JSONDecodeError):
            model_sha = None

    return {
        "available": True,
        "model_status_code": "AVAILABLE",
        "dataset_id": str(bundle.get("dataset_id", "gtzan")),
        "taxonomy_name": str(bundle.get("taxonomy_name", "gtzan_10_genres")),
        "policy_disposition": str(bundle.get("policy_disposition", "INTERNAL_POC_ONLY")),
        "promoted_to_production": False,
        "verified_real_data": bool(bundle.get("verified_real_data", True)),
        "best_model": str(bundle.get("best_model", "HybridSoftVoting_257d")),
        "feature_input": feat_input,
        "model_sha256": model_sha,
        "predicted_genre": pred_genre,
        "confidence": top_probs[0]["probability"] if top_probs else None,
        "top_probabilities": top_probs,
        "experimental_disclaimer": (
            "[EXPERIMENTAL / INTERNAL POC ONLY — GTZAN 10 GENRES — NOT FOR PRODUCTION OR REDISTRIBUTION]"
        ),
    }


if __name__ == "__main__":
    out = train_and_evaluate_gtzan_v2(save_artifacts=True)
    print(
        json.dumps(
            {
                "best_model": out["best_model"],
                "best_feature_input": out["best_feature_input"],
                "split_sizes": out["split_sizes"],
                "cv_train_val_only": out["cv_train_val_only"],
                "test_bootstrap_95ci": out["test_bootstrap_95ci"],
                "baseline_comparison": out["baseline_comparison"],
                "model_sha256": out.get("model_sha256"),
                "leaderboard": out["leaderboard"],
            },
            indent=2,
        )
    )
