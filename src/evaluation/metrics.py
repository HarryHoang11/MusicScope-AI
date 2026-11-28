"""Complete multi-label classification evaluation metrics and error analysis."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    classification_report,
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
        if y_scores is not None and yt.sum() > 0:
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

    return {
        "aggregate": aggregate,
        "per_label_df": pd.DataFrame(per_label_rows),
        "confusion_matrices": {label: cm_all[i].tolist() for i, label in enumerate(label_names)},
        "classification_report": cls_rep,
        "pr_curves": pr_curves,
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
