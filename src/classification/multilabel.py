"""Multi-label genre classification with train-only vocabulary, validation thresholding, and leakage gates."""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.decomposition import PCA
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.multiclass import OneVsRestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MultiLabelBinarizer, StandardScaler
from sklearn.svm import LinearSVC

from src.config import inspect_platform_status
from src.data.canonical_schema_v2 import assert_no_synthetic_records
from src.evaluation.metrics import evaluate_multilabel_predictions
from src.preprocessing.dataset_builder import select_model_features


def parse_genre_lists(series: pd.Series) -> list[list[str]]:
    """Convert delimited genre tag strings into lists of clean tags."""
    out: list[list[str]] = []
    for val in series.fillna("").astype(str):
        tags = [t.strip() for t in val.replace(";", "|").split("|") if t.strip()]
        out.append(tags)
    return out


def select_train_genre_vocabulary(
    train_genres: list[list[str]],
    top_k: int = 8,
    min_support: int = 5,
) -> list[str]:
    """Select target genre vocabulary strictly from training partition counts."""
    counts: Counter[str] = Counter()
    for tags in train_genres:
        counts.update(set(tags))
    n_rows = len(train_genres)
    # A one-vs-rest classifier needs both positive and negative examples.
    selected = [
        tag for tag, cnt in counts.most_common()
        if cnt >= min_support and (n_rows - cnt) >= 3
    ][:top_k]
    return sorted(selected)


def encode_multilabel_targets(
    genre_lists: list[list[str]],
    vocabulary: list[str],
) -> tuple[np.ndarray, MultiLabelBinarizer, np.ndarray]:
    """Encode multi-hot target matrix for frozen vocabulary and return non-empty mask."""
    filtered = [[t for t in tags if t in vocabulary] for tags in genre_lists]
    mlb = MultiLabelBinarizer(classes=vocabulary)
    Y = mlb.fit_transform(filtered)
    non_empty_mask = Y.sum(axis=1) > 0
    return Y, mlb, non_empty_mask


def assert_artist_and_track_disjoint(
    df: pd.DataFrame,
    split_col: str = "split",
    track_col: str = "track_id",
    artist_col: str = "artist_id",
) -> None:
    """Enforce zero artist and track overlap across train/validation/test."""
    splits = {s: df[df[split_col] == s] for s in ("train", "validation", "test")}
    for a, b in (("train", "validation"), ("train", "test"), ("validation", "test")):
        artist_overlap = set(splits[a][artist_col]) & set(splits[b][artist_col])
        track_overlap = set(splits[a][track_col]) & set(splits[b][track_col])
        if artist_overlap or track_overlap:
            raise ValueError(
                f"Leakage detected between {a} and {b}: "
                f"artists={len(artist_overlap)}, tracks={len(track_overlap)}"
            )


def build_candidate_pipelines(
    random_state: int = 42,
    pca_components: float | int | None = None,
) -> dict[str, Pipeline]:
    """Construct baseline and candidate multi-label scikit-learn pipelines."""
    def _wrap(steps: list[tuple[str, Any]]) -> Pipeline:
        if pca_components is not None:
            steps = [*steps[:-1], ("pca", PCA(n_components=pca_components, random_state=random_state)), steps[-1]]
        return Pipeline(steps)

    return {
        "DummyPriorBaseline": Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median")),
                ("clf", OneVsRestClassifier(DummyClassifier(strategy="prior"))),
            ]
        ),
        "LogisticRegression_OVR": _wrap(
            [
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
                (
                    "clf",
                    OneVsRestClassifier(
                        LogisticRegression(class_weight="balanced", max_iter=2000, random_state=random_state)
                    ),
                ),
            ]
        ),
        "RandomForest_OVR": _wrap(
            [
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
                (
                    "clf",
                    OneVsRestClassifier(
                        RandomForestClassifier(
                            n_estimators=150,
                            class_weight="balanced_subsample",
                            random_state=random_state,
                            n_jobs=-1,
                        )
                    ),
                ),
            ]
        ),
        "LinearSVC_Calibrated_OVR": _wrap(
            [
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
                (
                    "clf",
                    OneVsRestClassifier(
                        CalibratedClassifierCV(
                            LinearSVC(class_weight="balanced", max_iter=5000, random_state=random_state),
                            cv=3,
                        )
                    ),
                ),
            ]
        ),
    }


def tune_thresholds_on_validation(
    y_val_true: np.ndarray,
    y_val_prob: np.ndarray,
    threshold_grid: list[float] | None = None,
) -> np.ndarray:
    """Tune per-label binary decision thresholds strictly on validation probabilities."""
    y_val_true = np.asarray(y_val_true)
    y_val_prob = np.asarray(y_val_prob, dtype=float)
    if y_val_true.ndim != 2 or y_val_prob.shape != y_val_true.shape:
        raise ValueError("Validation targets and scores must be 2D arrays with identical shapes.")
    if y_val_true.shape[0] == 0 or y_val_true.shape[1] == 0:
        raise ValueError("Validation data must contain at least one row and one label.")
    if not np.isfinite(y_val_prob).all() or ((y_val_prob < 0) | (y_val_prob > 1)).any():
        raise ValueError("Validation scores must be finite probabilities in [0, 1].")
    grid = sorted(set(threshold_grid or [0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70]))
    if not grid or any(not np.isfinite(t) or t < 0 or t > 1 for t in grid):
        raise ValueError("Threshold grid must contain finite values in [0, 1].")
    n_labels = y_val_true.shape[1]
    best_thresholds = np.full(n_labels, 0.5, dtype=float)
    for j in range(n_labels):
        # A validation column with only one class cannot identify a useful threshold.
        if np.unique(y_val_true[:, j]).size < 2:
            continue
        best_f1 = -1.0
        best_t = 0.5
        for t in grid:
            preds = (y_val_prob[:, j] >= t).astype(int)
            score = f1_score(y_val_true[:, j], preds, zero_division=0)
            # On ties, prefer the threshold closest to 0.5 to reduce unstable extremes.
            if score > best_f1 or (np.isclose(score, best_f1) and abs(t - 0.5) < abs(best_t - 0.5)):
                best_f1 = score
                best_t = float(t)
        best_thresholds[j] = best_t
    return best_thresholds


def _predict_scores(model: Pipeline, X: pd.DataFrame) -> np.ndarray:
    if hasattr(model, "predict_proba"):
        return np.asarray(model.predict_proba(X), dtype=float)
    return np.asarray(model.predict(X), dtype=float)


def train_and_evaluate_multilabel_suite(
    df: pd.DataFrame,
    feature_cols: list[str],
    random_state: int = 42,
    top_k_labels: int = 6,
    min_train_support: int = 5,
    pca_components: float | int | None = None,
    allow_synthetic: bool = False,
) -> dict[str, Any]:
    """Run leak-free train -> validation threshold tuning -> single held-out test evaluation.

    Blocks execution on real datasets unless verified audio status is confirmed.
    """
    synth_series = df["is_synthetic"].fillna(False).astype(bool) if "is_synthetic" in df.columns else pd.Series(False, index=df.index)
    all_synth = bool(len(df) > 0 and synth_series.all())
    any_synth = bool(synth_series.any())
    if any_synth and not all_synth:
        raise RuntimeError("SYNTHETIC_CONTAMINATION_REJECTED: Mixed real and synthetic records are strictly prohibited in model training.")
    is_synth = all_synth
    if not is_synth:
        status = inspect_platform_status()
        if status.audio_status != "VERIFIED":
            raise RuntimeError(
                "TRAINING BLOCKED: Real MTG-Jamendo audio pilot is BLOCKED/NOT VERIFIED. "
                "Refusing to train production models without verified audio."
            )
        assert_no_synthetic_records(df, context="train_and_evaluate_multilabel_suite")
    elif not allow_synthetic:
        raise RuntimeError("Pass allow_synthetic=True explicitly when running synthetic verification fixtures.")

    required_meta_cols = {"split", "track_id", "artist_id", "genre_tags"}
    missing_meta = sorted(required_meta_cols.difference(df.columns))
    if missing_meta:
        raise ValueError(f"Dataset is missing required columns: {missing_meta}")
    if not feature_cols:
        raise ValueError("feature_cols must be non-empty and contain no duplicates.")
    assert_artist_and_track_disjoint(df)
    X_validated_all = select_model_features(df, list(feature_cols))
    validated_cols = list(X_validated_all.columns)

    train_mask = df["split"] == "train"
    val_mask = df["split"] == "validation"
    test_mask = df["split"] == "test"
    train_df = df[train_mask].copy()
    val_df = df[val_mask].copy()
    test_df = df[test_mask].copy()
    if train_df.empty or val_df.empty or test_df.empty:
        raise ValueError("Train, validation, and test partitions must all be non-empty.")

    train_lists = parse_genre_lists(train_df["genre_tags"])
    vocab = select_train_genre_vocabulary(train_lists, top_k=top_k_labels, min_support=min_train_support)
    if not vocab:
        raise ValueError("No genre labels met minimum training support.")

    Y_tr_all, mlb, mask_tr = encode_multilabel_targets(train_lists, vocab)
    Y_va_all, _, mask_va = encode_multilabel_targets(parse_genre_lists(val_df["genre_tags"]), vocab)
    Y_te_all, _, mask_te = encode_multilabel_targets(parse_genre_lists(test_df["genre_tags"]), vocab)

    X_tr, Y_tr = X_validated_all.loc[train_df.index].loc[mask_tr], Y_tr_all[mask_tr]
    X_va, Y_va = X_validated_all.loc[val_df.index].loc[mask_va], Y_va_all[mask_va]
    X_te, Y_te = X_validated_all.loc[test_df.index].loc[mask_te], Y_te_all[mask_te]
    if len(X_tr) < 2 or len(X_va) == 0 or len(X_te) == 0:
        raise ValueError(
            "After closed-set label filtering, train needs at least 2 rows and "
            "validation/test must each contain at least 1 row."
        )
    if any(np.unique(Y_tr[:, j]).size < 2 for j in range(Y_tr.shape[1])):
        raise ValueError("Every selected training label must contain positive and negative examples.")

    pipelines = build_candidate_pipelines(random_state=random_state, pca_components=pca_components)
    results: dict[str, Any] = {}
    comparison_rows: list[dict[str, Any]] = []

    for name, pipe in pipelines.items():
        pipe.fit(X_tr, Y_tr)
        val_scores = _predict_scores(pipe, X_va)
        thresholds = (
            np.full(len(vocab), 0.5)
            if name == "DummyPriorBaseline"
            else tune_thresholds_on_validation(Y_va, val_scores)
        )
        val_preds = (val_scores >= thresholds).astype(int)
        val_eval = evaluate_multilabel_predictions(Y_va, val_preds, val_scores, vocab)

        # Single held-out evaluation after freezing model & validation thresholds
        test_scores = _predict_scores(pipe, X_te)
        test_preds = (test_scores >= thresholds).astype(int)
        test_eval = evaluate_multilabel_predictions(Y_te, test_preds, test_scores, vocab)

        results[name] = {
            "pipeline": pipe,
            "thresholds": thresholds.tolist(),
            "validation_eval": val_eval,
            "test_eval": test_eval,
            "validation_threshold_diagnostics": {
                "labels_without_both_classes": [
                    vocab[j] for j in range(len(vocab)) if np.unique(Y_va[:, j]).size < 2
                ],
                "threshold_source": "validation_only",
            },
        }
        summary_row = {"model": name, **test_eval["aggregate"]}
        comparison_rows.append(summary_row)

    return {
        "is_synthetic": is_synth,
        "data_origin": "SYNTHETIC DATA — FOR UI/TESTING ONLY" if is_synth else "MTG_JAMENDO_VERIFIED_PILOT",
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "random_state": random_state,
        "vocabulary": vocab,
        "feature_columns": validated_cols,
        "partition_counts": {"train": int(len(X_tr)), "validation": int(len(X_va)), "test": int(len(X_te))},
        "comparison_df": pd.DataFrame(comparison_rows),
        "models": results,
    }


def save_verified_model_bundle(
    model_bundle: dict[str, Any],
    output_path: Path,
) -> None:
    """Persist ONLY verified non-synthetic trained model bundles to disk."""
    if model_bundle.get("is_synthetic", True):
        raise RuntimeError("Refusing to persist synthetic model artifact into production models/trained/.")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model_bundle, output_path)
