"""Kiểm thử toàn diện Phase 6: Listener Trends (schemas, missing values, duplicates, timestamps, privacy, empty states, charts, AppTest)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from src.listener_analytics import (
    analyze_genre_preferences,
    analyze_listening_habits,
    analyze_music_and_mood,
    analyze_music_trends,
    check_no_pii_or_spotify_leak,
    delete_listener_records_by_id,
    generate_synthetic_listener_demo,
    inspect_listener_data_status,
    segment_listeners,
    validate_session_dataframe,
    validate_survey_dataframe,
)
from src.listener_analytics.analytics import INSUFFICIENT_DATA_STATUS, compare_listener_groups
from src.visualization.listener_charts import (
    cohort_stacked_bar_chart,
    duration_distribution_chart,
    genre_preference_bar_and_donut,
    listener_segmentation_scatter,
    listening_time_heatmap,
    mood_genre_heatmap,
    music_trend_over_time_chart,
    weekly_listening_chart,
)

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_empty_state_enforces_insufficient_data_without_fabricated_claims() -> None:
    st = inspect_listener_data_status()
    assert st.real_survey_count == 0
    assert st.real_sessions_count == 0
    assert st.real_data_available is False
    assert st.spotify_allowed is False
    assert st.listener_data_status == "INSUFFICIENT REAL LISTENER DATA"

    empty_s = pd.DataFrame()
    empty_l = pd.DataFrame()
    res_a = analyze_genre_preferences(empty_s)
    res_b = analyze_listening_habits(empty_s, empty_l)
    res_c = analyze_music_and_mood(empty_s, empty_l)
    res_d = segment_listeners(empty_s, empty_l)
    res_e = analyze_music_trends(empty_l, empty_s)

    for res in (res_a, res_b, res_c, res_d, res_e):
        assert res["status"] == "INSUFFICIENT REAL LISTENER DATA"
    assert res_e["forecast_status"] == "INSUFFICIENT DATA"


def test_schema_missing_values_duplicates_and_timestamps_validation() -> None:
    # 1. Thiếu giá trị tùy chọn nhưng đủ bắt buộc + consent -> hợp lệ
    df_missing_opt = pd.DataFrame(
        [
            {
                "anonymous_listener_id": "anon_01",
                "survey_date": "2026-11-20",
                "consent_given": True,
                "preferred_genres": None,
                "listening_context": "",
            },
            {
                "anonymous_listener_id": "anon_02",
                "survey_date": "2026-11-21",
                "consent_given": True,
                "preferred_genres": "ambient|piano",
                "listening_context": None,
            },
        ]
    )
    val_ok = validate_survey_dataframe(df_missing_opt)
    assert val_ok.valid is True
    assert val_ok.missing_optional_counts["preferred_genres"] == 1

    # 2. Thiếu consent, sai ngày, trùng bản ghi -> bị phát hiện và chặn
    df_bad_survey = pd.DataFrame(
        [
            {"anonymous_listener_id": "anon_01", "survey_date": "2026-11-20", "consent_given": False},
            {"anonymous_listener_id": "anon_01", "survey_date": "2026-11-20", "consent_given": True},
            {"anonymous_listener_id": "anon_03", "survey_date": "not-a-date", "consent_given": True},
        ]
    )
    val_bad = validate_survey_dataframe(df_bad_survey)
    assert val_bad.valid is False
    assert val_bad.duplicate_count == 1
    assert val_bad.invalid_timestamp_count == 1

    # 3. Session timestamp, duration, completion_ratio & duplicate check
    df_bad_sess = pd.DataFrame(
        [
            {
                "anonymous_listener_id": "anon_01",
                "track_id": "t1",
                "listening_timestamp": "2026-11-20T10:00:00",
                "listening_duration_seconds": 120.0,
                "completion_ratio": 0.9,
            },
            {
                "anonymous_listener_id": "anon_01",
                "track_id": "t1",
                "listening_timestamp": "2026-11-20T10:00:00",
                "listening_duration_seconds": 120.0,
                "completion_ratio": 1.5,
            },
            {
                "anonymous_listener_id": "anon_02",
                "track_id": "t2",
                "listening_timestamp": "invalid-ts",
                "listening_duration_seconds": -5.0,
                "completion_ratio": 0.4,
            },
        ]
    )
    sess_res = validate_session_dataframe(df_bad_sess)
    assert sess_res.valid is False
    assert sess_res.duplicate_count == 1
    assert sess_res.invalid_timestamp_count == 1


def test_privacy_guards_block_pii_spotify_and_support_deletion() -> None:
    df_pii = pd.DataFrame(
        [
            {
                "anonymous_listener_id": "user@example.com",
                "survey_date": "2026-11-20",
                "email": "test@example.com",
                "spotify_user_id": "sp_123",
                "consent_given": True,
            }
        ]
    )
    issues = check_no_pii_or_spotify_leak(df_pii)
    assert len(issues) >= 3
    assert validate_survey_dataframe(df_pii).valid is False

    with pytest.raises(ValueError):
        segment_listeners(df_pii, pd.DataFrame(), n_clusters=2)

    s_df, l_df = generate_synthetic_listener_demo(n_listeners=20, n_sessions=40)
    target = str(s_df["anonymous_listener_id"].iloc[0])
    s_clean, l_clean, receipt = delete_listener_records_by_id(s_df, l_df, target)
    assert receipt["status"] == "DELETED"
    assert receipt["deleted_survey_records"] == 1
    assert receipt["deleted_session_records"] >= 1
    assert target not in set(s_clean["anonymous_listener_id"])
    assert target not in set(l_clean["anonymous_listener_id"])


def test_synthetic_analytics_subsystems_warnings_and_charts() -> None:
    s_df, l_df = generate_synthetic_listener_demo()
    assert validate_survey_dataframe(s_df).valid is True
    assert validate_session_dataframe(l_df).valid is True
    assert (s_df["data_origin"] == "SYNTHETIC DATA — FOR UI TESTING ONLY").all()
    assert (l_df["data_origin"] == "SYNTHETIC DATA — FOR UI TESTING ONLY").all()

    res_a = analyze_genre_preferences(s_df)
    res_b = analyze_listening_habits(s_df, l_df)
    res_c = analyze_music_and_mood(s_df, l_df)
    res_d_km = segment_listeners(s_df, l_df, method="kmeans", n_clusters=3)
    res_d_hc = segment_listeners(s_df, l_df, method="hierarchical", n_clusters=3)
    res_e = analyze_music_trends(l_df, s_df, min_periods_for_forecast=6)

    assert res_a["status"] == "SYNTHETIC DATA — FOR UI TESTING ONLY"
    assert res_e["forecast_status"] == "INSUFFICIENT DATA"
    assert len(res_d_km["profile_df"]) == 3
    assert len(res_d_hc["profile_df"]) == 3

    bar_f, donut_f = genre_preference_bar_and_donut(res_a["genre_counts_df"], res_a["status"])
    stk_f = cohort_stacked_bar_chart(res_a["cohort_genre_df"], res_a["status"])
    hm_f = listening_time_heatmap(res_b["heatmap_df"], res_b["status"])
    wk_f = weekly_listening_chart(res_b["weekly_df"], res_b["status"])
    dur_f = duration_distribution_chart(res_b["duration_df"], res_b["status"])
    mood_f = mood_genre_heatmap(res_c["mood_genre_df"], res_c["status"])
    seg_f = listener_segmentation_scatter(res_d_km["points_df"], res_d_km["variance_ratio_2d"], "K-Means", res_d_km["status"])
    tr_f = music_trend_over_time_chart(res_e["monthly_trend_df"], res_e["status"], res_e["forecast_status"])

    for fig in (bar_f, donut_f, stk_f, hm_f, wk_f, dur_f, mood_f, seg_f, tr_f):
        assert len(fig.data) >= 1
        title_txt = fig.layout.title.text or ""
        assert "SYNTHETIC DATA — FOR UI TESTING ONLY" in title_txt


def test_page_12_apptest_empty_and_synthetic_toggle_and_docs() -> None:
    at = AppTest.from_file(str(REPO_ROOT / "pages/12_Listener_Trends.py"), default_timeout=45)
    at.run()
    assert not at.exception

    err_txt = " ".join(e.value for e in at.error)
    assert "INSUFFICIENT REAL LISTENER DATA" in err_txt
    assert "INSUFFICIENT DATA" in err_txt

    toggle = next(t for t in at.toggle if t.key == "listener_synth_toggle")
    toggle.set_value(True).run()
    assert not at.exception

    all_md = " ".join(m.value for m in at.markdown)
    all_warn = " ".join(w.value for w in at.warning)
    assert "SYNTHETIC DATA — FOR UI TESTING ONLY" in all_md
    assert "DỮ LIỆU MÔ PHỎNG — CHỈ DÙNG CHO KIỂM THỬ VÀ MINH HỌA" in all_md
    assert "INSUFFICIENT DATA" in all_warn

    for doc_rel in ("docs/LISTENER_TRENDS_METHODOLOGY.md", "docs/LISTENER_DATA_DICTIONARY.md"):
        assert (REPO_ROOT / doc_rel).is_file()


def test_phase7_listener_group_comparison_cluster_indices_and_moving_avg_changepoint() -> None:
    s_df, l_df = generate_synthetic_listener_demo(seed=42, n_listeners=45, n_sessions=180)
    groups = sorted(s_df["participant_group"].unique().tolist())
    cmp_res = compare_listener_groups(s_df, groups[0], groups[1], target_genre="electronic")
    assert cmp_res["valid"] is True
    assert cmp_res["sampling_metadata"]["sample_size"] == 45
    assert "sampling_method" in cmp_res["sampling_metadata"]
    assert "potential_sampling_bias" in cmp_res["sampling_metadata"]
    assert 0.0 <= cmp_res["group_a"]["wilson_ci95"][0] <= cmp_res["group_a"]["wilson_ci95"][1] <= 100.0
    assert cmp_res["proportion_hypothesis_test"]["test_type"] == "chi_square"
    assert cmp_res["duration_hypothesis_test"]["test_type"] == "mann_whitney_u"

    seg_km = segment_listeners(s_df, l_df, method="kmeans", n_clusters=3)
    assert "davies_bouldin" in seg_km and "calinski_harabasz" in seg_km and "k_selection_note" in seg_km

    # Bơm tuần đột biến để xác minh Change Point Detection |Z| >= 1.8
    spike_rows = []
    for idx in range(45):
        spike_rows.append(
            {
                "anonymous_listener_id": f"anon_spike_{idx}",
                "track_id": f"track_sp_{idx}",
                "listening_timestamp": "2026-10-01T12:00:00",
                "listening_duration_seconds": 180.0,
                "completion_ratio": 0.9,
                "genre_tag": "ambient",
                "data_origin": "SYNTHETIC DATA — FOR UI TESTING ONLY",
            }
        )
    l_with_spike = pd.concat([l_df, pd.DataFrame(spike_rows)], ignore_index=True)
    tr_res = analyze_music_trends(l_with_spike, s_df, min_periods_for_forecast=6)
    assert tr_res["forecast_status"] == INSUFFICIENT_DATA_STATUS
    assert "Moving Avg (3 tuần)" in tr_res["weekly_trend_df"].columns
    assert "Moving Avg (7 ngày)" in tr_res["daily_trend_df"].columns
    assert not tr_res["change_points_df"].empty
    assert (tr_res["change_points_df"]["Z-score"].abs() >= 1.8).all()
