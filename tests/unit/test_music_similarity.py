"""Kiểm thử đơn vị cho Workstream B — Độ tương đồng Âm nhạc & Trang 13 (src/services/music_similarity.py)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from src.preprocessing.dataset_builder import load_metadata_catalog
from src.services.music_similarity import (
    METADATA_NUMERIC_SIMILARITY_FEATURES,
    get_available_similarity_features,
    prepare_scaled_similarity_pool,
    search_similar_tracks,
)
from src.visualization.similarity_charts import (
    similarity_matrix_heatmap,
    similarity_pca_scatter,
    similarity_radar_chart,
    top_similar_tracks_bar,
)

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_metadata_vs_synthetic_feature_pools_and_zero_spotify() -> None:
    meta_df = load_metadata_catalog()
    with pytest.raises(ValueError):
        get_available_similarity_features(meta_df.assign(spotify_energy=0.5), is_metadata_only=True)
    meta_feats = get_available_similarity_features(meta_df, is_metadata_only=True)
    assert meta_feats == list(METADATA_NUMERIC_SIMILARITY_FEATURES)
    assert len(meta_feats) == 5

    # Lọc trên metadata 55,609 tracks với O(N*d) Cosine không tràn bộ nhớ
    pool = prepare_scaled_similarity_pool(
        meta_df,
        meta_feats,
        scaler_name="standard",
        reference_split="train",
        is_metadata_only=True,
    )
    assert pool["valid"] is True
    assert len(pool["df"]) == 55609
    res = search_similar_tracks(pool, str(meta_df["track_id"].iloc[0]), metric="cosine", top_k=5)
    assert res["valid"] is True
    assert len(res["results_df"]) == 5
    assert res["heatmap_df"].shape == (6, 6)


def test_scaler_train_only_fit_duplicates_constants_and_guards() -> None:
    df_fixture = pd.DataFrame(
        [
            {"track_id": "t_q", "split": "train", "tempo_bpm": 1.0, "rms_mean": 1.0, "zcr_mean": 9.0},
            {"track_id": "t_q", "split": "train", "tempo_bpm": 99.0, "rms_mean": 99.0, "zcr_mean": 9.0},  # duplicate ID
            {"track_id": "t_near", "split": "train", "tempo_bpm": 1.1, "rms_mean": 1.0, "zcr_mean": 9.0},
            {"track_id": "t_t3", "split": "train", "tempo_bpm": 2.0, "rms_mean": 1.5, "zcr_mean": 9.0},
            {"track_id": "t_mid", "split": "train", "tempo_bpm": 3.0, "rms_mean": 2.5, "zcr_mean": 9.0},
            {"track_id": "t_t5", "split": "train", "tempo_bpm": 4.0, "rms_mean": 3.5, "zcr_mean": 9.0},
            {"track_id": "t_far", "split": "test", "tempo_bpm": 500.0, "rms_mean": -500.0, "zcr_mean": 9.0},
        ]
    )
    pool_a = prepare_scaled_similarity_pool(
        df_fixture,
        ["tempo_bpm", "rms_mean", "zcr_mean"],
        scaler_name="standard",
        reference_split="train",
    )
    assert pool_a["valid"] is True
    assert len(pool_a["df"]) == 6  # Đã loại duplicate track_id
    assert "zcr_mean" in pool_a["dropped_constant_features"]
    assert "train" in pool_a["fit_scope_note"]

    # Đổi cực trị trên tập test KHÔNG được làm thay đổi vector train sau chuẩn hóa (chống leakage)
    df_shifted_test = df_fixture.copy()
    df_shifted_test.loc[df_shifted_test["track_id"] == "t_far", "tempo_bpm"] = 999999.0
    pool_b = prepare_scaled_similarity_pool(
        df_shifted_test,
        ["tempo_bpm", "rms_mean"],
        scaler_name="standard",
        reference_split="train",
    )
    assert np.allclose(pool_a["X_scaled"][:5], pool_b["X_scaled"][:5])

    # Kiểm tra ranking Euclidean & Manhattan
    res_l2 = search_similar_tracks(pool_a, "t_q", metric="euclidean", top_k=5)
    res_l1 = search_similar_tracks(pool_a, "t_q", metric="manhattan", top_k=5)
    assert list(res_l2["results_df"]["track_id"]) == ["t_near", "t_t3", "t_mid", "t_t5", "t_far"]
    assert list(res_l1["results_df"]["track_id"]) == ["t_near", "t_t3", "t_mid", "t_t5", "t_far"]

    # Kiểm tra bảo vệ Mahalanobis khi số chiều lớn hơn cỡ mẫu tham chiếu
    pool_few = prepare_scaled_similarity_pool(
        pd.DataFrame(
            [
                {"track_id": "a1", "split": "train", "tempo_bpm": 1.0, "rms_mean": 2.0, "spectral_centroid_mean": 3.0},
                {"track_id": "a2", "split": "train", "tempo_bpm": 2.0, "rms_mean": 4.0, "spectral_centroid_mean": 6.0},
                {"track_id": "a3", "split": "train", "tempo_bpm": 3.0, "rms_mean": 1.0, "spectral_centroid_mean": 5.0},
            ]
        ),
        ["tempo_bpm", "rms_mean", "spectral_centroid_mean"],
        reference_split="train",
    )
    res_maha_bad = search_similar_tracks(pool_few, "a1", metric="mahalanobis", top_k=2)
    assert res_maha_bad["valid"] is False

    # Kiểm tra bảo vệ zero-vector trong Cosine
    zero_df = pd.DataFrame(
        [
            {"track_id": "z0", "split": "train", "tempo_bpm": 0.0, "rms_mean": 0.0},
            {"track_id": "z1", "split": "train", "tempo_bpm": 0.0, "rms_mean": 0.0},
            {"track_id": "z2", "split": "train", "tempo_bpm": 1.0, "rms_mean": -1.0},
        ]
    )
    pool_zero = prepare_scaled_similarity_pool(
        zero_df,
        ["tempo_bpm", "rms_mean"],
        scaler_name="minmax",
        reference_split="train",
    )
    res_cos_zero = search_similar_tracks(pool_zero, "z0", metric="cosine", top_k=2)
    assert res_cos_zero["valid"] is True
    assert not res_cos_zero["results_df"]["similarity_score"].isna().any()

    # Kiểm tra 4 biểu đồ dựng thành công không lỗi
    fig1 = top_similar_tracks_bar(res_l2["results_df"], "t_q", "euclidean", "TEST")
    fig2 = similarity_matrix_heatmap(res_l2["heatmap_df"], "euclidean", "TEST")
    fig3 = similarity_pca_scatter(res_l2["pca_df"], res_l2["pca_evr"], "TEST")
    fig4 = similarity_radar_chart(
        [{"label": "t_q", "features": ["tempo_bpm", "rms_mean", "spectral_centroid_mean"], "values": [0.2, 0.8, 0.5]}],
        "TEST",
    )
    for fg in (fig1, fig2, fig3, fig4):
        assert len(fg.data) >= 1


def test_similarity_leakage_firewall_explicit_implicit_and_search_boundary() -> None:
    df_mixed = pd.DataFrame(
        [
            {
                "track_id": "s1",
                "split": "train",
                "tempo_bpm": 100.0,
                "rms_mean": 0.2,
                "primary_label": 1.0,
                "audio_size_bytes": 4096.0,
                "duration_seconds": 120.0,
                "n_genre_tags": 2,
                "n_instrument_tags": 1,
                "n_mood_theme_tags": 1,
                "n_total_tags": 4,
                "tempo_reliable": True,
                "mystery_proxy": 9.9,
            },
            {
                "track_id": "s2",
                "split": "train",
                "tempo_bpm": 110.0,
                "rms_mean": 0.3,
                "primary_label": 2.0,
                "audio_size_bytes": 8192.0,
                "duration_seconds": 150.0,
                "n_genre_tags": 1,
                "n_instrument_tags": 2,
                "n_mood_theme_tags": 0,
                "n_total_tags": 3,
                "tempo_reliable": False,
                "mystery_proxy": 7.7,
            },
            {
                "track_id": "s3",
                "split": "train",
                "tempo_bpm": 130.0,
                "rms_mean": 0.5,
                "primary_label": 3.0,
                "audio_size_bytes": 16384.0,
                "duration_seconds": 210.0,
                "n_genre_tags": 3,
                "n_instrument_tags": 2,
                "n_mood_theme_tags": 2,
                "n_total_tags": 7,
                "tempo_reliable": True,
                "mystery_proxy": 5.5,
            },
        ]
    )

    # Implicit acoustic selection keeps only canonical audio features, blocking forbidden/unknown/bool columns
    pool_implicit_audio = prepare_scaled_similarity_pool(df_mixed, None, is_metadata_only=False)
    assert pool_implicit_audio["valid"] is True
    assert pool_implicit_audio["feature_cols"] == ["tempo_bpm", "rms_mean"]
    assert pool_implicit_audio["leakage_guard_verified"] is True

    # Implicit metadata selection keeps only the 5 documented numeric metadata features
    pool_implicit_meta = prepare_scaled_similarity_pool(df_mixed, None, is_metadata_only=True)
    assert pool_implicit_meta["valid"] is True
    assert pool_implicit_meta["feature_cols"] == list(METADATA_NUMERIC_SIMILARITY_FEATURES)

    # Explicit forbidden / unknown / bool / Spotify columns MUST fail closed at pool preparation
    for bad_cols in (
        ["tempo_bpm", "primary_label"],
        ["tempo_bpm", "audio_size_bytes"],
        ["tempo_bpm", "tempo_reliable"],
        ["tempo_bpm", "mystery_proxy"],
        ["tempo_bpm", "duration_seconds"],  # metadata feature cannot cross into acoustic mode
    ):
        with pytest.raises(ValueError):
            prepare_scaled_similarity_pool(df_mixed, bad_cols, is_metadata_only=False)

    with pytest.raises(ValueError):
        prepare_scaled_similarity_pool(df_mixed, ["duration_seconds", "audio_size_bytes"], is_metadata_only=True)
    with pytest.raises(ValueError):
        prepare_scaled_similarity_pool(df_mixed, ["duration_seconds", "tempo_bpm"], is_metadata_only=True)

    # Search boundary MUST reject spoofed/unvalidated pools and forbidden columns passed directly
    forged_pool = {
        "valid": True,
        "df": df_mixed.copy(),
        "feature_cols": ["tempo_bpm", "primary_label"],
        "X_scaled": df_mixed[["tempo_bpm", "primary_label"]].to_numpy(dtype=float),
        "X_ref": df_mixed[["tempo_bpm", "primary_label"]].to_numpy(dtype=float),
        "is_metadata_only": False,
        "scaler_name": "standard",
        "fit_scope_note": "forged",
    }
    with pytest.raises(ValueError, match="Leakage|unverified|forbidden"):
        search_similar_tracks(forged_pool, "s1", metric="cosine", top_k=2)

    missing_stamp_pool = {**pool_implicit_audio, "leakage_guard_verified": False}
    with pytest.raises(ValueError, match="prepare_scaled_similarity_pool firewall"):
        search_similar_tracks(missing_stamp_pool, "s1", metric="cosine", top_k=2)


def test_page_13_apptest_metadata_and_synthetic_modes() -> None:
    at = AppTest.from_file(str(REPO_ROOT / "pages/13_Music_Similarity.py"), default_timeout=45)
    at.run()
    assert not at.exception
    info_txt = " ".join(i.value for i in at.info)
    assert "METADATA-BASED SIMILARITY" in info_txt

    radio = next(r for r in at.radio if r.key == "sim_dataset_mode")
    radio.set_value("synthetic_audio").run()
    assert not at.exception
    md_txt = " ".join(m.value for m in at.markdown)
    assert "SYNTHETIC" in md_txt
