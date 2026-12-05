"""Unit tests for single-label / multi-label ML benchmarks, metrics, and leakage guards."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.classification.benchmark import (
    check_optional_backends,
    load_saved_evaluation_report,
    run_dataset_benchmark,
)
from src.evaluation.metrics import (
    evaluate_multilabel_predictions,
    evaluate_single_label_predictions,
)
from src.feature_extraction.extractor import FEATURE_NAMES


def _synthetic_feature_frame(
    n_per_class: int = 24,
    classes: tuple[str, ...] = ("blues", "classical", "jazz"),
    seed: int = 42,
) -> tuple[pd.DataFrame, Path | None]:
    rng = np.random.default_rng(seed)
    rows = []
    splits = (["train"] * 14 + ["validation"] * 5 + ["test"] * 5)
    assert len(splits) == n_per_class
    for c_idx, cname in enumerate(classes):
        for i in range(n_per_class):
            row: dict[str, object] = {
                "track_id": f"{cname}_{i:03d}",
                "artist_id": f"art_{cname}_{i:03d}",
                "split": splits[i],
                "target_labels": cname,
                "primary_label": cname,
                "audio_sha256": f"{c_idx:02d}{i:062d}",
            }
            base = rng.normal(loc=c_idx * 3.0, scale=0.6, size=len(FEATURE_NAMES))
            for f_i, fname in enumerate(FEATURE_NAMES):
                row[fname] = float(base[f_i])
            rows.append(row)
    return pd.DataFrame(rows), None


def test_evaluate_single_label_and_multilabel_include_map_and_confusion_matrix() -> None:
    y_true = np.array([0, 1, 2, 0, 1, 2])
    y_pred = np.array([0, 1, 2, 0, 2, 2])
    y_scores = np.array(
        [
            [0.9, 0.05, 0.05],
            [0.1, 0.8, 0.1],
            [0.1, 0.1, 0.8],
            [0.85, 0.1, 0.05],
            [0.1, 0.3, 0.6],
            [0.05, 0.15, 0.8],
        ]
    )
    res_sl = evaluate_single_label_predictions(y_true, y_pred, y_scores, ["blues", "classical", "jazz"])
    assert len(res_sl["confusion_matrix"]) == 3
    assert len(res_sl["confusion_matrix"][0]) == 3
    assert 0.0 <= res_sl["aggregate"]["macro_f1"] <= 1.0
    assert 0.0 <= res_sl["aggregate"]["map"] <= 1.0

    ym_true = np.array([[1, 0], [0, 1], [1, 1], [0, 1]])
    ym_pred = np.array([[1, 0], [0, 1], [1, 0], [0, 1]])
    ym_scr = np.array([[0.9, 0.1], [0.2, 0.8], [0.7, 0.4], [0.1, 0.9]])
    res_ml = evaluate_multilabel_predictions(ym_true, ym_pred, ym_scr, ["guitar", "classical"])
    assert "map" in res_ml["aggregate"]
    assert 0.0 <= res_ml["aggregate"]["map"] <= 1.0


def test_benchmark_single_label_with_mel_cache_and_deduplication(tmp_path: Path) -> None:
    df, _ = _synthetic_feature_frame()
    # Add conflicting cross-label duplicate and same-label duplicate that benchmark MUST exclude
    dup_same = df.iloc[0].copy()
    dup_same["track_id"] = "dup_same"
    dup_same["artist_id"] = "art_dup_same"
    dup_same["split"] = "test"
    dup_conflict = df.iloc[1].copy()
    dup_conflict["track_id"] = "dup_conflict"
    dup_conflict["artist_id"] = "art_dup_conflict"
    dup_conflict["target_labels"] = "jazz"
    dup_conflict["primary_label"] = "jazz"
    dup_conflict["split"] = "test"
    df_aug = pd.concat([df, pd.DataFrame([dup_same, dup_conflict])], ignore_index=True)

    mel_path = tmp_path / "mel_spectrograms.npz"
    rng = np.random.default_rng(7)
    tensors = {}
    for _, r in df_aug.iterrows():
        cls_offset = {"blues": -20.0, "classical": 0.0, "jazz": 20.0}[str(r["primary_label"])]
        tensors[str(r["track_id"])] = (cls_offset + rng.normal(0, 1.0, size=(64, 32))).astype(np.float16)
    np.savez_compressed(mel_path, **tensors)

    report = run_dataset_benchmark(
        dataset_id="gtzan",
        df_features=df_aug,
        task_type="single_label",
        taxonomy_name="gtzan_test_fixture",
        mel_npz_path=mel_path,
        seed=42,
        allow_synthetic=False,
        experiments_root=tmp_path / "experiments",
        save_artifacts=True,
    )
    assert report["best_model"] != "DummyPriorBaseline"
    assert report["mel_spectrogram_used"] is True
    assert "MelSpectrogramMLP" in report["models"]
    assert report["deduplication_audit"]["conflicting_hash_rows_removed"] == 2
    assert report["deduplication_audit"]["duplicate_hash_rows_removed"] == 1
    assert report["models"][report["best_model"]]["test_aggregate"]["accuracy"] >= 0.8

    loaded = load_saved_evaluation_report("gtzan", experiments_root=tmp_path / "experiments")
    assert loaded is not None
    # Verify valid JSON (no raw NaN)
    json.loads((tmp_path / "experiments" / "gtzan" / "evaluation_report.json").read_text(encoding="utf-8"))


def test_benchmark_refuses_synthetic_dataset_unless_explicit() -> None:
    df, _ = _synthetic_feature_frame()
    with pytest.raises(RuntimeError, match="synthetic"):
        run_dataset_benchmark(
            dataset_id="synthetic",
            df_features=df,
            task_type="single_label",
            taxonomy_name="fake",
            allow_synthetic=False,
        )


def test_optional_backends_report_honest_availability() -> None:
    backends = check_optional_backends()
    assert backends["scikit_learn"]["available"] is True
    assert "xgboost" in backends and "torch" in backends
    for k in ("xgboost", "torch"):
        if not backends[k]["available"]:
            assert backends[k]["status"] == "DEPENDENCY_UNAVAILABLE"
