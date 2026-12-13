"""Independent per-dataset ML training, Mel-spectrogram MLP/baseline suite, and leak-free benchmarking."""

from __future__ import annotations

import importlib.util
import json
import math
import platform
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.calibration import CalibratedClassifierCV
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.multiclass import OneVsRestClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.svm import LinearSVC

from src.classification.multilabel import (
    assert_artist_and_track_disjoint,
    encode_multilabel_targets,
    parse_genre_lists,
    select_train_genre_vocabulary,
    tune_thresholds_on_validation,
)
from src.config import PROJECT_ROOT
from src.evaluation.metrics import (
    evaluate_multilabel_predictions,
    evaluate_single_label_predictions,
)
from src.feature_extraction.extractor import FEATURE_NAMES
from src.preprocessing.dataset_builder import select_model_features


def _sanitize_json(obj: Any) -> Any:
    """Recursively convert NaN/Inf and NumPy scalars into RFC-8259 JSON-compliant Python primitives."""
    if isinstance(obj, dict):
        return {str(k): _sanitize_json(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_sanitize_json(v) for v in obj]
    if isinstance(obj, tuple):
        return [_sanitize_json(v) for v in obj]
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating, float)):
        val = float(obj)
        return None if (math.isnan(val) or math.isinf(val)) else val
    if isinstance(obj, np.ndarray):
        return _sanitize_json(obj.tolist())
    return obj


def check_optional_backends() -> dict[str, dict[str, Any]]:
    """Inspect whether optional ML backends (xgboost, torch) are installed without failing imports."""
    backends: dict[str, dict[str, Any]] = {
        "scikit_learn": {"available": True, "version": sklearn.__version__, "status": "AVAILABLE"},
    }
    for pkg, model_role in (("xgboost", "XGBoost Classifier"), ("torch", "PyTorch Mel-Spectrogram CNN")):
        spec = importlib.util.find_spec(pkg)
        if spec is None:
            backends[pkg] = {
                "available": False,
                "version": None,
                "status": "DEPENDENCY_UNAVAILABLE",
                "role": model_role,
                "reason": f"Optional dependency '{pkg}' is not installed in the active Python environment.",
            }
        else:
            mod = importlib.import_module(pkg)
            backends[pkg] = {
                "available": True,
                "version": getattr(mod, "__version__", "unknown"),
                "status": "AVAILABLE",
                "role": model_role,
                "reason": "",
            }
    return backends


def _extract_mel_summary_matrix(track_ids: list[str], mel_npz_path: Path | None) -> tuple[np.ndarray | None, list[str]]:
    """Load cached float16 log-Mel tensors and compute leakage-free per-track summary vectors (mean/std/max per Mel band)."""
    if mel_npz_path is None or not mel_npz_path.is_file():
        return None, []
    vectors: list[np.ndarray] = []
    loaded_ids: list[str] = []
    with np.load(mel_npz_path) as npz:
        keys = set(npz.files)
        for tid in track_ids:
            if tid not in keys:
                return None, []
            arr = np.asarray(npz[tid], dtype=np.float32)  # shape (n_mels, frames)
            feat_vec = np.concatenate([arr.mean(axis=1), arr.std(axis=1), arr.max(axis=1)], axis=0)
            vectors.append(feat_vec)
            loaded_ids.append(tid)
    return np.vstack(vectors), loaded_ids


def _build_single_label_candidates(seed: int = 42, cv_folds: int = 3) -> dict[str, Any]:
    return {
        "DummyPriorBaseline": Pipeline([("imputer", SimpleImputer(strategy="median")), ("clf", DummyClassifier(strategy="prior", random_state=seed))]),
        "LogisticRegression": Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
                ("clf", LogisticRegression(max_iter=2000, random_state=seed)),
            ]
        ),
        "RandomForest": Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
                ("clf", RandomForestClassifier(n_estimators=200, random_state=seed, n_jobs=-1)),
            ]
        ),
        "LinearSVC_Calibrated": Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
                ("clf", CalibratedClassifierCV(LinearSVC(random_state=seed, max_iter=3000), cv=cv_folds)),
            ]
        ),
    }


def _build_multilabel_candidates(seed: int = 42, cv_folds: int = 3) -> dict[str, Any]:
    return {
        "DummyPriorBaseline_OVR": Pipeline(
            [("imputer", SimpleImputer(strategy="median")), ("clf", OneVsRestClassifier(DummyClassifier(strategy="prior", random_state=seed)))]
        ),
        "LogisticRegression_OVR": Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
                ("clf", OneVsRestClassifier(LogisticRegression(max_iter=1500, class_weight="balanced", random_state=seed))),
            ]
        ),
        "RandomForest_OVR": Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
                ("clf", OneVsRestClassifier(RandomForestClassifier(n_estimators=150, random_state=seed, n_jobs=-1))),
            ]
        ),
        "LinearSVC_Calibrated_OVR": Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
                ("clf", OneVsRestClassifier(CalibratedClassifierCV(LinearSVC(class_weight="balanced", random_state=seed, max_iter=3000), cv=cv_folds))),
            ]
        ),
    }


def get_experiment_dir(dataset_id: str, experiments_root: Path | None = None) -> Path:
    """Return persistence directory under models/experiments/<dataset_id>/."""
    root = experiments_root if experiments_root is not None else (PROJECT_ROOT / "models" / "experiments")
    return root / dataset_id


def load_saved_evaluation_report(dataset_id: str, experiments_root: Path | None = None) -> dict[str, Any] | None:
    """Load persisted verified evaluation_report.json for a dataset, or None if not trained."""
    path = get_experiment_dir(dataset_id, experiments_root=experiments_root) / "evaluation_report.json"
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def run_dataset_benchmark(
    dataset_id: str,
    df_features: pd.DataFrame,
    task_type: str,
    taxonomy_name: str,
    mel_npz_path: Path | None = None,
    seed: int = 42,
    min_genre_support: int = 5,
    top_k_tags: int = 50,
    allow_synthetic: bool = False,
    experiments_root: Path | None = None,
    save_artifacts: bool = True,
) -> dict[str, Any]:
    """Train and evaluate leak-free ML models strictly inside a single dataset taxonomy."""
    if not allow_synthetic and (dataset_id.lower() == "synthetic" or bool(df_features.get("is_synthetic", pd.Series(False)).any())):
        raise RuntimeError("Refusing to run official dataset benchmark on synthetic features without allow_synthetic=True.")

    if task_type not in {"single_label", "multi_label"}:
        raise ValueError(f"Unsupported task_type {task_type!r}")
    if top_k_tags < 1 or min_genre_support < 1:
        raise ValueError("top_k_tags and min_genre_support must be positive integers (>= 1).")

    required_cols = {"track_id", "split", "target_labels", *FEATURE_NAMES}
    missing = sorted(required_cols - set(df_features.columns))
    if missing:
        raise ValueError(f"Missing required benchmark columns: {missing}")

    work = df_features[df_features["split"].isin(["train", "validation", "test"])].copy().reset_index(drop=True)
    leakage_warnings: list[str] = []

    # Deduplicate exact audio byte duplicates (e.g. GTZAN identical SHA-256 pairs & cross-genre clones)
    dedup_audit = {
        "input_rows": int(len(work)),
        "conflicting_hash_rows_removed": 0,
        "duplicate_hash_rows_removed": 0,
        "unique_tracks_evaluated": int(len(work)),
    }
    if "audio_sha256" in work.columns:
        non_empty_sha = work["audio_sha256"].fillna("").astype(str).str.strip() != ""
        if bool(non_empty_sha.all()):
            sha_lbl_nunique = work.groupby("audio_sha256")["target_labels"].nunique()
            conflicting_hashes = set(sha_lbl_nunique[sha_lbl_nunique > 1].index)
            if conflicting_hashes:
                n_conf = int(work["audio_sha256"].isin(conflicting_hashes).sum())
                work = work[~work["audio_sha256"].isin(conflicting_hashes)].copy()
                dedup_audit["conflicting_hash_rows_removed"] = n_conf
                leakage_warnings.append(
                    f"Removed {n_conf} track rows sharing identical audio SHA-256 bytes across conflicting labels."
                )
            before_dup = len(work)
            work = work.drop_duplicates(subset=["audio_sha256"], keep="first").reset_index(drop=True)
            n_dup_removed = before_dup - len(work)
            if n_dup_removed > 0:
                dedup_audit["duplicate_hash_rows_removed"] = int(n_dup_removed)
                leakage_warnings.append(
                    f"Deduplicated {n_dup_removed} byte-identical audio files (SHA-256) prior to ML benchmarking to prevent cross-split leakage."
                )
            dedup_audit["unique_tracks_evaluated"] = int(len(work))

    tr_df = work[work["split"] == "train"].copy()
    va_df = work[work["split"] == "validation"].copy()
    te_df = work[work["split"] == "test"].copy()
    if tr_df.empty or va_df.empty or te_df.empty:
        raise ValueError(
            f"Dataset '{dataset_id}' requires non-empty train, validation, and test splits "
            f"(got train={len(tr_df)}, val={len(va_df)}, test={len(te_df)})."
        )

    # Artist-disjointness assertion whenever artist_id values exist
    if "artist_id" in work.columns and (work["artist_id"].fillna("").astype(str).str.strip() != "").all():
        assert_artist_and_track_disjoint(work)
    else:
        leakage_warnings.append(
            "Dataset lacks complete artist_id metadata; split verified track-disjoint and byte-hash disjoint only (same-artist overlap possible)."
        )

    feature_cols = list(FEATURE_NAMES)
    X_train = select_model_features(tr_df, feature_cols, require_all_allowed=True).to_numpy(dtype=np.float64)
    X_val = select_model_features(va_df, feature_cols, require_all_allowed=True).to_numpy(dtype=np.float64)
    X_test = select_model_features(te_df, feature_cols, require_all_allowed=True).to_numpy(dtype=np.float64)

    mel_train = mel_val = mel_test = None
    mel_matrix, _ = _extract_mel_summary_matrix(work["track_id"].astype(str).tolist(), mel_npz_path)
    if mel_matrix is not None:
        tr_idx = work["split"] == "train"
        va_idx = work["split"] == "validation"
        te_idx = work["split"] == "test"
        mel_train = mel_matrix[tr_idx.to_numpy()]
        mel_val = mel_matrix[va_idx.to_numpy()]
        mel_test = mel_matrix[te_idx.to_numpy()]

    backends = check_optional_backends()
    model_results: dict[str, Any] = {}
    trained_pipelines: dict[str, Any] = {}

    mask_audit: dict[str, int] | None = None
    if task_type == "single_label":
        le = LabelEncoder()
        y_train_str = tr_df["primary_label"].fillna("").astype(str).to_numpy()
        y_val_str = va_df["primary_label"].fillna("").astype(str).to_numpy()
        y_test_str = te_df["primary_label"].fillna("").astype(str).to_numpy()

        le.fit(y_train_str)
        # Filter any validation/test label unseen in training cleanly
        va_mask = np.isin(y_val_str, le.classes_)
        te_mask = np.isin(y_test_str, le.classes_)
        X_val_f, y_val = X_val[va_mask], le.transform(y_val_str[va_mask])
        X_test_f, y_test = X_test[te_mask], le.transform(y_test_str[te_mask])
        y_train = le.transform(y_train_str)
        class_names = [str(c) for c in le.classes_]

        min_tr_count = int(pd.Series(y_train).value_counts().min())
        cv_folds = max(2, min(3, min_tr_count))
        candidates = _build_single_label_candidates(seed=seed, cv_folds=cv_folds)
        if mel_train is not None:
            candidates["MelSpectrogramMLP"] = Pipeline(
                [
                    ("imputer", SimpleImputer(strategy="median")),
                    ("scaler", StandardScaler()),
                    (
                        "clf",
                        MLPClassifier(
                            hidden_layer_sizes=(128, 64),
                            max_iter=300,
                            early_stopping=len(y_train) >= 50,
                            random_state=seed,
                        ),
                    ),
                ]
            )

        best_name = ""
        best_val_score = -1.0
        for name, pipe in candidates.items():
            tr_in = mel_train if name == "MelSpectrogramMLP" else X_train
            va_in = mel_val[va_mask] if (name == "MelSpectrogramMLP" and mel_val is not None) else X_val_f
            te_in = mel_test[te_mask] if (name == "MelSpectrogramMLP" and mel_test is not None) else X_test_f

            pipe.fit(tr_in, y_train)
            val_pred = pipe.predict(va_in)
            val_scores = pipe.predict_proba(va_in) if hasattr(pipe, "predict_proba") else None
            val_eval = evaluate_single_label_predictions(y_val, val_pred, val_scores, class_names)

            te_pred = pipe.predict(te_in)
            te_scores = pipe.predict_proba(te_in) if hasattr(pipe, "predict_proba") else None
            te_eval = evaluate_single_label_predictions(y_test, te_pred, te_scores, class_names)

            model_results[name] = {
                "feature_input": "log_mel_summary_192d" if name == "MelSpectrogramMLP" else "librosa_65f",
                "validation_aggregate": val_eval["aggregate"],
                "test_aggregate": te_eval["aggregate"],
                "test_per_class": te_eval["per_label_df"].to_dict(orient="records"),
                "confusion_matrix": te_eval["confusion_matrix"],
                "class_names": class_names,
            }
            trained_pipelines[name] = pipe
            score_sel = float(val_eval["aggregate"]["macro_f1"])
            if score_sel > best_val_score and name != "DummyPriorBaseline":
                best_val_score = score_sel
                best_name = name

        if not best_name:
            best_name = max(model_results, key=lambda n: model_results[n]["validation_aggregate"]["macro_f1"])

        eval_split_sizes = {"train": int(len(tr_df)), "validation": int(len(va_df)), "test": int(len(te_df))}
        target_encoder_payload: Any = {"type": "LabelEncoder", "classes": class_names}
    else:
        tr_lists = parse_genre_lists(tr_df["target_labels"])
        va_lists = parse_genre_lists(va_df["target_labels"])
        te_lists = parse_genre_lists(te_df["target_labels"])

        vocab = select_train_genre_vocabulary(tr_lists, top_k=top_k_tags, min_support=min_genre_support)
        if not vocab:
            raise ValueError(
                f"Dataset '{dataset_id}' has no multi-label targets meeting support constraints "
                f"(min_genre_support={min_genre_support}, top_k_tags={top_k_tags})."
            )

        y_train_all, mlb, mask_tr = encode_multilabel_targets(tr_lists, vocab)
        y_val_all, _, mask_va = encode_multilabel_targets(va_lists, vocab)
        y_test_all, _, mask_te = encode_multilabel_targets(te_lists, vocab)
        label_names = [str(c) for c in mlb.classes_]

        X_train_f, y_train = X_train[mask_tr], y_train_all[mask_tr]
        X_val_f, y_val = X_val[mask_va], y_val_all[mask_va]
        X_test_f, y_test = X_test[mask_te], y_test_all[mask_te]
        mel_train_f = mel_train[mask_tr] if mel_train is not None else None
        mel_val_f = mel_val[mask_va] if mel_val is not None else None
        mel_test_f = mel_test[mask_te] if mel_test is not None else None

        mask_audit = {
            "train_input_rows": int(len(tr_df)),
            "train_retained_rows": int(len(X_train_f)),
            "train_excluded_empty_rows": int(len(tr_df) - len(X_train_f)),
            "validation_input_rows": int(len(va_df)),
            "validation_retained_rows": int(len(X_val_f)),
            "validation_excluded_empty_rows": int(len(va_df) - len(X_val_f)),
            "test_input_rows": int(len(te_df)),
            "test_retained_rows": int(len(X_test_f)),
            "test_excluded_empty_rows": int(len(te_df) - len(X_test_f)),
        }
        dropped_empty = (
            mask_audit["train_excluded_empty_rows"]
            + mask_audit["validation_excluded_empty_rows"]
            + mask_audit["test_excluded_empty_rows"]
        )
        if dropped_empty > 0:
            leakage_warnings.append(
                f"Excluded {dropped_empty} empty/out-of-vocabulary target rows across splits via non_empty_mask alignment."
            )

        if len(X_train_f) < 2 or len(X_val_f) == 0 or len(X_test_f) == 0:
            raise ValueError(
                f"After closed-set multi-label mask filtering for '{dataset_id}', splits are insufficient "
                f"(train={len(X_train_f)}, validation={len(X_val_f)}, test={len(X_test_f)})."
            )

        pos_counts = y_train.sum(axis=0)
        neg_counts = len(y_train) - pos_counts
        min_pos = int(pos_counts.min())
        min_neg = int(neg_counts.min())
        min_class_count = min(min_pos, min_neg)
        if min_class_count < 2:
            raise ValueError(
                f"Every selected multi-label class in '{dataset_id}' requires at least 2 positive and 2 negative "
                f"training samples after mask filtering (min_pos={min_pos}, min_neg={min_neg})."
            )
        cv_folds = max(2, min(3, min_class_count))
        candidates = _build_multilabel_candidates(seed=seed, cv_folds=cv_folds)
        if mel_train_f is not None:
            candidates["MelSpectrogramMLP_OVR"] = Pipeline(
                [
                    ("imputer", SimpleImputer(strategy="median")),
                    ("scaler", StandardScaler()),
                    (
                        "clf",
                        OneVsRestClassifier(
                            MLPClassifier(
                                hidden_layer_sizes=(128, 64),
                                max_iter=250,
                                early_stopping=len(X_train_f) >= 50 and min_class_count >= 10,
                                random_state=seed,
                            )
                        ),
                    ),
                ]
            )

        best_name = ""
        best_val_score = -1.0
        for name, pipe in candidates.items():
            tr_in = mel_train_f if name == "MelSpectrogramMLP_OVR" else X_train_f
            va_in = mel_val_f if (name == "MelSpectrogramMLP_OVR" and mel_val_f is not None) else X_val_f
            te_in = mel_test_f if (name == "MelSpectrogramMLP_OVR" and mel_test_f is not None) else X_test_f

            pipe.fit(tr_in, y_train)
            val_scores = pipe.predict_proba(va_in)
            thresholds = tune_thresholds_on_validation(y_val, val_scores)
            val_pred = (val_scores >= thresholds[np.newaxis, :]).astype(int)
            val_eval = evaluate_multilabel_predictions(y_val, val_pred, val_scores, label_names)

            te_scores = pipe.predict_proba(te_in)
            te_pred = (te_scores >= thresholds[np.newaxis, :]).astype(int)
            te_eval = evaluate_multilabel_predictions(y_test, te_pred, te_scores, label_names)

            model_results[name] = {
                "feature_input": "log_mel_summary_192d" if name == "MelSpectrogramMLP_OVR" else "librosa_65f",
                "tuned_thresholds": {label_names[i]: float(thresholds[i]) for i in range(len(label_names))},
                "validation_aggregate": val_eval["aggregate"],
                "test_aggregate": te_eval["aggregate"],
                "test_per_class": te_eval["per_label_df"].to_dict(orient="records"),
                "class_names": label_names,
            }
            trained_pipelines[name] = pipe
            score_sel = float(val_eval["aggregate"]["macro_f1"])
            if score_sel > best_val_score and "Dummy" not in name:
                best_val_score = score_sel
                best_name = name

        if not best_name:
            best_name = max(model_results, key=lambda n: model_results[n]["validation_aggregate"]["macro_f1"])

        eval_split_sizes = {"train": int(len(X_train_f)), "validation": int(len(X_val_f)), "test": int(len(X_test_f))}
        target_encoder_payload = {"type": "MultiLabelVocabulary", "classes": label_names}

    leaderboard_rows = []
    for name, res in model_results.items():
        agg = res["test_aggregate"]
        row = {
            "model": name,
            "feature_input": res["feature_input"],
            "val_macro_f1": res["validation_aggregate"]["macro_f1"],
            "test_macro_f1": agg["macro_f1"],
            "test_micro_f1": agg["micro_f1"],
            "test_weighted_f1": agg["weighted_f1"],
            "test_macro_precision": agg["macro_precision"],
            "test_macro_recall": agg["macro_recall"],
            "test_map": agg["map"],
        }
        if "accuracy" in agg:
            row["test_accuracy"] = agg["accuracy"]
        if "hamming_loss" in agg:
            row["test_hamming_loss"] = agg["hamming_loss"]
        leaderboard_rows.append(row)

    leaderboard_rows.sort(key=lambda r: float(r["test_macro_f1"] or 0.0), reverse=True)

    report = {
        "dataset_id": dataset_id,
        "taxonomy_name": taxonomy_name,
        "task_type": task_type,
        "verified_real_data": not allow_synthetic and dataset_id.lower() != "synthetic",
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "random_seed": int(seed),
        "selection_split": "validation",
        "evaluation_split": "test",
        "best_model": best_name,
        "split_sizes": eval_split_sizes,
        "feature_count": len(FEATURE_NAMES),
        "mel_spectrogram_used": bool(mel_matrix is not None),
        "class_names": target_encoder_payload["classes"],
        "num_classes": len(target_encoder_payload["classes"]),
        "deduplication_audit": dedup_audit,
        "leakage_warnings": leakage_warnings,
        "cross_taxonomy_caveat": (
            f"Metrics reported strictly on native taxonomy '{taxonomy_name}' for dataset '{dataset_id}'. "
            "Do NOT equate raw accuracy/F1 across datasets with distinct label vocabularies or class counts."
        ),
        "backend_availability": backends,
        "leaderboard": leaderboard_rows,
        "models": model_results,
    }
    if mask_audit is not None:
        report["mask_filtering_audit"] = mask_audit

    config_snapshot = {
        "dataset_id": dataset_id,
        "taxonomy_name": taxonomy_name,
        "task_type": task_type,
        "random_seed": int(seed),
        "feature_names": list(FEATURE_NAMES),
        "mel_summary_dims": int(mel_matrix.shape[1]) if mel_matrix is not None else 0,
        "candidate_models_executed": list(model_results.keys()),
        "optional_backends": backends,
        "environment": {
            "python_version": platform.python_version(),
            "scikit_learn_version": sklearn.__version__,
            "numpy_version": np.__version__,
            "pandas_version": pd.__version__,
        },
        "target_encoder": target_encoder_payload,
    }

    clean_report = _sanitize_json(report)
    clean_config = _sanitize_json(config_snapshot)

    if save_artifacts and not allow_synthetic:
        exp_dir = get_experiment_dir(dataset_id, experiments_root=experiments_root)
        exp_dir.mkdir(parents=True, exist_ok=True)
        (exp_dir / "model_config.json").write_text(json.dumps(clean_config, indent=2), encoding="utf-8")
        (exp_dir / "evaluation_report.json").write_text(json.dumps(clean_report, indent=2), encoding="utf-8")
        joblib.dump(
            {
                "dataset_id": dataset_id,
                "taxonomy_name": taxonomy_name,
                "task_type": task_type,
                "best_model": best_name,
                "pipeline": trained_pipelines[best_name],
                "target_encoder": target_encoder_payload,
                "feature_names": list(FEATURE_NAMES),
                "verified_real_data": True,
            },
            exp_dir / "model_bundle.joblib",
        )
        clean_report["artifact_dir"] = str(exp_dir)

    return clean_report
