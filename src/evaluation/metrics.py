"""Complete multi-label classification evaluation metrics and error analysis."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    hamming_loss,
    multilabel_confusion_matrix,
    precision_recall_curve,
    precision_score,
    recall_score,
)


def evaluate_multilabel_predictions(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    y_scores: np.ndarray | None,
    label_names: list[str],
) -> dict[str, Any]:
    """Compute Micro/Macro/Weighted F1, Precision, Recall, Hamming Loss, Subset Accuracy, and per-label reports."""
    aggregate = {
        "micro_precision": float(precision_score(y_true, y_pred, average="micro", zero_division=0)),
        "micro_recall": float(recall_score(y_true, y_pred, average="micro", zero_division=0)),
        "micro_f1": float(f1_score(y_true, y_pred, average="micro", zero_division=0)),
        "macro_precision": float(precision_score(y_true, y_pred, average="macro", zero_division=0)),
        "macro_recall": float(recall_score(y_true, y_pred, average="macro", zero_division=0)),
        "macro_f1": float(f1_score(y_true, y_pred, average="macro", zero_division=0)),
        "weighted_f1": float(f1_score(y_true, y_pred, average="weighted", zero_division=0)),
        "hamming_loss": float(hamming_loss(y_true, y_pred)),
        "subset_accuracy": float(accuracy_score(y_true, y_pred)),
    }

    cm_all = multilabel_confusion_matrix(y_true, y_pred)
    per_label_rows: list[dict[str, Any]] = []
    pr_curves: dict[str, dict[str, list[float]]] = {}

    for idx, label in enumerate(label_names):
        yt = y_true[:, idx]
        yp = y_pred[:, idx]
        tn, fp, fn, tp = (int(v) for v in cm_all[idx].ravel())
        ap = float("nan")
        if y_scores is not None and yt.sum() > 0 and yt.sum() < len(yt):
            ap = float(average_precision_score(yt, y_scores[:, idx]))
            prec_c, rec_c, _ = precision_recall_curve(yt, y_scores[:, idx])
            pr_curves[label] = {
                "precision": prec_c.tolist(),
                "recall": rec_c.tolist(),
            }
        per_label_rows.append(
            {
                "label": label,
                "support": int(yt.sum()),
                "predicted_positives": int(yp.sum()),
                "precision": float(precision_score(yt, yp, zero_division=0)),
                "recall": float(recall_score(yt, yp, zero_division=0)),
                "f1": float(f1_score(yt, yp, zero_division=0)),
                "average_precision": ap,
                "tn": tn,
                "fp": fp,
                "fn": fn,
                "tp": tp,
            }
        )

    cls_rep = classification_report(
        y_true,
        y_pred,
        target_names=label_names,
        zero_division=0,
        output_dict=True,
    )

    valid_aps = [row["average_precision"] for row in per_label_rows if not np.isnan(row["average_precision"])]
    aggregate["map"] = float(np.mean(valid_aps)) if valid_aps else float("nan")

    return {
        "aggregate": aggregate,
        "per_label_df": pd.DataFrame(per_label_rows),
        "confusion_matrices": {label: cm_all[i].tolist() for i, label in enumerate(label_names)},
        "classification_report": cls_rep,
        "pr_curves": pr_curves,
    }


def evaluate_single_label_predictions(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    y_scores: np.ndarray | None,
    class_names: list[str],
) -> dict[str, Any]:
    """Compute single-label Accuracy, Macro/Micro/Weighted F1, mAP, per-class metrics, and C×C confusion matrix."""
    y_true_arr = np.asarray(y_true)
    y_pred_arr = np.asarray(y_pred)
    labels_idx = list(range(len(class_names))) if np.issubdtype(y_true_arr.dtype, np.integer) else class_names

    cm = confusion_matrix(y_true_arr, y_pred_arr, labels=labels_idx)
    prec_c = precision_score(y_true_arr, y_pred_arr, labels=labels_idx, average=None, zero_division=0)
    rec_c = recall_score(y_true_arr, y_pred_arr, labels=labels_idx, average=None, zero_division=0)
    f1_c = f1_score(y_true_arr, y_pred_arr, labels=labels_idx, average=None, zero_division=0)

    per_class_rows: list[dict[str, Any]] = []
    valid_aps: list[float] = []
    for i, cname in enumerate(class_names):
        label_val = labels_idx[i]
        yt_bin = (y_true_arr == label_val).astype(int)
        ap = float("nan")
        if y_scores is not None and y_scores.ndim == 2 and y_scores.shape[1] == len(class_names):
            if yt_bin.sum() > 0 and yt_bin.sum() < len(yt_bin):
                ap = float(average_precision_score(yt_bin, y_scores[:, i]))
                valid_aps.append(ap)
        per_class_rows.append(
            {
                "label": cname,
                "support": int(yt_bin.sum()),
                "predicted_count": int((y_pred_arr == label_val).sum()),
                "precision": float(prec_c[i]),
                "recall": float(rec_c[i]),
                "f1": float(f1_c[i]),
                "average_precision": ap,
            }
        )

    aggregate = {
        "accuracy": float(accuracy_score(y_true_arr, y_pred_arr)),
        "balanced_accuracy": float(balanced_accuracy_score(y_true_arr, y_pred_arr)),
        "micro_precision": float(precision_score(y_true_arr, y_pred_arr, average="micro", zero_division=0)),
        "micro_recall": float(recall_score(y_true_arr, y_pred_arr, average="micro", zero_division=0)),
        "micro_f1": float(f1_score(y_true_arr, y_pred_arr, average="micro", zero_division=0)),
        "macro_precision": float(precision_score(y_true_arr, y_pred_arr, average="macro", zero_division=0)),
        "macro_recall": float(recall_score(y_true_arr, y_pred_arr, average="macro", zero_division=0)),
        "macro_f1": float(f1_score(y_true_arr, y_pred_arr, average="macro", zero_division=0)),
        "weighted_f1": float(f1_score(y_true_arr, y_pred_arr, average="weighted", zero_division=0)),
        "map": float(np.mean(valid_aps)) if valid_aps else float("nan"),
    }

    return {
        "aggregate": aggregate,
        "per_label_df": pd.DataFrame(per_class_rows),
        "confusion_matrix": cm.tolist(),
        "class_names": list(class_names),
    }


def compute_threshold_sensitivity(
    y_true: np.ndarray,
    y_scores: np.ndarray,
    thresholds: list[float] | None = None,
) -> pd.DataFrame:
    """Compute aggregate multi-label metrics across global decision thresholds."""
    grid = thresholds or [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
    rows = []
    for t in grid:
        yp = (y_scores >= t).astype(int)
        rows.append(
            {
                "threshold": t,
                "micro_f1": float(f1_score(y_true, yp, average="micro", zero_division=0)),
                "macro_f1": float(f1_score(y_true, yp, average="macro", zero_division=0)),
                "hamming_loss": float(hamming_loss(y_true, yp)),
                "subset_accuracy": float(accuracy_score(y_true, yp)),
            }
        )
    return pd.DataFrame(rows)



def bootstrap_metric_intervals(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    n_bootstrap: int = 1000,
    confidence_level: float = 0.95,
    random_state: int = 42,
) -> dict[str, dict[str, float]]:
    """Estimate row-bootstrap confidence intervals for held-out multilabel metrics.

    Resampling is performed only on already-held-out predictions; this function
    does not tune models or thresholds and must not be used to select a model.
    """
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    if y_true.ndim != 2 or y_pred.shape != y_true.shape:
        raise ValueError("y_true and y_pred must be 2D arrays with identical shapes.")
    if y_true.shape[0] < 2:
        raise ValueError("At least two held-out rows are required for bootstrap intervals.")
    if n_bootstrap < 100:
        raise ValueError("n_bootstrap must be at least 100 for a useful interval estimate.")
    if not 0 < confidence_level < 1:
        raise ValueError("confidence_level must be strictly between 0 and 1.")
    rng = np.random.default_rng(random_state)
    n_rows = y_true.shape[0]
    micro_f1: list[float] = []
    macro_f1: list[float] = []
    hamming: list[float] = []
    for _ in range(n_bootstrap):
        indices = rng.integers(0, n_rows, size=n_rows)
        yt, yp = y_true[indices], y_pred[indices]
        micro_f1.append(float(f1_score(yt, yp, average="micro", zero_division=0)))
        macro_f1.append(float(f1_score(yt, yp, average="macro", zero_division=0)))
        hamming.append(float(hamming_loss(yt, yp)))
    alpha = (1.0 - confidence_level) / 2.0
    intervals: dict[str, dict[str, float]] = {}
    for name, values in (("micro_f1", micro_f1), ("macro_f1", macro_f1), ("hamming_loss", hamming)):
        intervals[name] = {
            "lower": float(np.quantile(values, alpha)),
            "median": float(np.quantile(values, 0.5)),
            "upper": float(np.quantile(values, 1.0 - alpha)),
            "confidence_level": float(confidence_level),
            "n_bootstrap": int(n_bootstrap),
        }
    return intervals
