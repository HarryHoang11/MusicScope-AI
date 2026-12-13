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


def _multilabel_feature_frame(
    seed: int = 123,
    include_empty_and_oov_rows: bool = False,
) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows: list[dict[str, object]] = []
    # Distinct multi-label combinations: rock(16/32), electronic(16/32), ambient(10/32)
    regimes = [
        ("rock|electronic", 10, 3, 3, np.array([2.5, 2.5, -1.0] + [0.0] * (len(FEATURE_NAMES) - 3))),
        ("rock", 6, 2, 2, np.array([3.0, -2.5, -1.0] + [0.0] * (len(FEATURE_NAMES) - 3))),
        ("electronic", 6, 2, 2, np.array([-2.5, 3.0, -1.0] + [0.0] * (len(FEATURE_NAMES) - 3))),
        ("ambient", 10, 3, 3, np.array([-1.5, -1.5, 3.5] + [0.0] * (len(FEATURE_NAMES) - 3))),
    ]
    idx_global = 0
    for r_idx, (tags, n_tr, n_va, n_te, shift) in enumerate(regimes):
        splits = ["train"] * n_tr + ["validation"] * n_va + ["test"] * n_te
        for i, sp in enumerate(splits):
            vec = rng.normal(loc=0.0, scale=0.35, size=len(FEATURE_NAMES)) + shift
            row: dict[str, object] = {
                "track_id": f"ml_{idx_global:04d}",
                "artist_id": f"ml_art_{sp}_{r_idx}_{i:02d}",
                "split": sp,
                "target_labels": tags,
                "primary_label": tags.split("|")[0],
                "audio_sha256": f"ml{idx_global:062d}",
            }
            for f_i, fname in enumerate(FEATURE_NAMES):
                row[fname] = float(vec[f_i])
            rows.append(row)
            idx_global += 1

    if include_empty_and_oov_rows:
        for sp_idx, sp in enumerate(("train", "validation", "test")):
            for kind_idx, bad_tag in enumerate(("", "ultra_rare_oov_tag")):
                vec = rng.normal(loc=5.0, scale=0.2, size=len(FEATURE_NAMES))
                row = {
                    "track_id": f"ml_empty_{sp}_{kind_idx}",
                    "artist_id": f"ml_empty_art_{sp}_{sp_idx}_{kind_idx}",
                    "split": sp,
                    "target_labels": bad_tag,
                    "primary_label": bad_tag,
                    "audio_sha256": f"empt{sp_idx}{kind_idx:059d}",
                }
                for f_i, fname in enumerate(FEATURE_NAMES):
                    row[fname] = float(vec[f_i])
                rows.append(row)

    return pd.DataFrame(rows)


def test_benchmark_multilabel_end_to_end_top_k_and_mask_alignment(tmp_path: Path) -> None:
    df = _multilabel_feature_frame(seed=101, include_empty_and_oov_rows=True)
    mel_path = tmp_path / "ml_mel.npz"
    rng = np.random.default_rng(17)
    tensors = {}
    for _, r in df.iterrows():
        lbl = str(r["target_labels"])
        offset = 15.0 if "rock" in lbl else (-15.0 if "electronic" in lbl else 0.0)
        tensors[str(r["track_id"])] = (offset + rng.normal(0.0, 0.8, size=(64, 32))).astype(np.float16)
    np.savez_compressed(mel_path, **tensors)

    # top_k_tags=3 exercises top_k interface & filters 6 empty/OOV rows consistently across X, mel, and y
    report = run_dataset_benchmark(
        dataset_id="magnatagatune",
        df_features=df,
        task_type="multi_label",
        taxonomy_name="mtt_fixture",
        mel_npz_path=mel_path,
        seed=42,
        min_genre_support=3,
        top_k_tags=3,
        allow_synthetic=False,
        experiments_root=tmp_path / "experiments",
        save_artifacts=True,
    )
    assert report["task_type"] == "multi_label"
    assert report["verified_real_data"] is True
    assert report["mel_spectrogram_used"] is True
    assert "MelSpectrogramMLP_OVR" in report["models"]
    assert "LogisticRegression_OVR" in report["models"]
    assert report["class_names"] == ["ambient", "electronic", "rock"]
    assert report["num_classes"] == 3
    assert report["split_sizes"] == {"train": 32, "validation": 10, "test": 10}
    assert report["mask_filtering_audit"]["train_excluded_empty_rows"] == 2
    assert report["mask_filtering_audit"]["validation_excluded_empty_rows"] == 2
    assert report["mask_filtering_audit"]["test_excluded_empty_rows"] == 2
    assert any("non_empty_mask" in w for w in report["leakage_warnings"])
    best = report["best_model"]
    assert best != "DummyPriorBaseline_OVR"
    assert report["models"][best]["test_aggregate"]["macro_f1"] >= 0.7
    assert (tmp_path / "experiments" / "magnatagatune" / "model_bundle.joblib").is_file()


def test_benchmark_multilabel_top_k_caps_vocabulary_size() -> None:
    df = _multilabel_feature_frame(seed=77, include_empty_and_oov_rows=False)
    report = run_dataset_benchmark(
        dataset_id="magnatagatune",
        df_features=df,
        task_type="multi_label",
        taxonomy_name="mtt_topk2",
        mel_npz_path=None,
        seed=42,
        min_genre_support=3,
        top_k_tags=2,
        allow_synthetic=False,
        save_artifacts=False,
    )
    assert report["class_names"] == ["electronic", "rock"]
    assert report["num_classes"] == 2
    assert report["split_sizes"] == {"train": 22, "validation": 7, "test": 7}
    assert report["mask_filtering_audit"]["train_excluded_empty_rows"] == 10
    assert report["mask_filtering_audit"]["validation_excluded_empty_rows"] == 3
    assert report["mask_filtering_audit"]["test_excluded_empty_rows"] == 3


def test_benchmark_multilabel_rejects_invalid_inputs() -> None:
    df = _multilabel_feature_frame(seed=55, include_empty_and_oov_rows=False)
    with pytest.raises(ValueError, match="Unsupported task_type"):
        run_dataset_benchmark("mtt", df, task_type="regression", taxonomy_name="bad", save_artifacts=False)
    with pytest.raises(ValueError, match="positive integers"):
        run_dataset_benchmark("mtt", df, task_type="multi_label", taxonomy_name="bad", top_k_tags=0, save_artifacts=False)
    with pytest.raises(ValueError, match="no multi-label targets meeting support"):
        run_dataset_benchmark("mtt", df, task_type="multi_label", taxonomy_name="bad", min_genre_support=999, save_artifacts=False)

    # All validation rows lack tags inside training vocabulary -> must raise cleanly
    df_empty_val = df.copy()
    df_empty_val.loc[df_empty_val["split"] == "validation", "target_labels"] = "unseen_only"
    with pytest.raises(ValueError, match="splits are insufficient"):
        run_dataset_benchmark(
            "mtt",
            df_empty_val,
            task_type="multi_label",
            taxonomy_name="bad_val",
            min_genre_support=3,
            top_k_tags=2,
            save_artifacts=False,
        )
