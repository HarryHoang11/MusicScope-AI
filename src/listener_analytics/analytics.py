"""Động cơ phân tích xu hướng âm nhạc & hành vi người nghe (tách biệt hoàn toàn khỏi MTG-Jamendo metadata)."""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.metrics import calinski_harabasz_score, davies_bouldin_score, silhouette_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.config import PROJECT_ROOT
from src.listener_analytics.privacy import check_no_pii_or_spotify_leak
from src.listener_analytics.schemas import (
    validate_session_dataframe,
    validate_survey_dataframe,
)
from src.services.advanced_statistics import run_hypothesis_test

LISTENER_DATA_DIR: Path = PROJECT_ROOT / "data" / "listener_data"
SYNTHETIC_LISTENER_ORIGIN = "SYNTHETIC DATA — FOR UI TESTING ONLY"
INSUFFICIENT_REAL_STATUS = "INSUFFICIENT REAL LISTENER DATA"
INSUFFICIENT_DATA_STATUS = "INSUFFICIENT DATA"

DAY_ORDER_VI = [
    "Thứ Hai",
    "Thứ Ba",
    "Thứ Tư",
    "Thứ Năm",
    "Thứ Sáu",
    "Thứ Bảy",
    "Chủ Nhật",
]

FREQ_SCORE_MAP: dict[str, float] = {
    "Hàng ngày": 4.0,
    "Vài lần/tuần": 3.0,
    "Cuối tuần": 2.0,
    "Thỉnh thoảng": 1.0,
}


@dataclass(frozen=True)
class ListenerDataStatus:
    """Trạng thái dữ liệu người nghe thực tế (tách biệt với MTG-Jamendo metadata)."""

    real_survey_count: int
    real_sessions_count: int
    listener_data_status: str
    real_data_available: bool
    spotify_allowed: bool


def inspect_listener_data_status(listener_dir: Path | None = None) -> ListenerDataStatus:
    """Kiểm tra xem dự án có dữ liệu khảo sát hoặc phiên nghe thật hợp lệ hay chưa."""
    target_dir = listener_dir or LISTENER_DATA_DIR
    survey_count = 0
    sessions_count = 0

    for fname in ("survey_records.parquet", "survey_records.csv"):
        p = target_dir / fname
        if p.is_file():
            df = pd.read_parquet(p) if p.suffix == ".parquet" else pd.read_csv(p)
            if validate_survey_dataframe(df).valid and not df.empty:
                survey_count = len(df)
            break

    for fname in ("listening_sessions.parquet", "listening_sessions.csv"):
        p = target_dir / fname
        if p.is_file():
            df = pd.read_parquet(p) if p.suffix == ".parquet" else pd.read_csv(p)
            if validate_session_dataframe(df).valid and not df.empty:
                sessions_count = len(df)
            break

    available = (survey_count > 0) or (sessions_count > 0)
    return ListenerDataStatus(
        real_survey_count=survey_count,
        real_sessions_count=sessions_count,
        listener_data_status="VERIFIED" if available else INSUFFICIENT_REAL_STATUS,
        real_data_available=available,
        spotify_allowed=False,
    )


def generate_synthetic_listener_demo(
    seed: int = 42,
    n_listeners: int = 120,
    n_sessions: int = 480,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Sinh dữ liệu khảo sát & phiên nghe mô phỏng cô lập CHỈ phục vụ kiểm thử giao diện UI."""
    rng = np.random.default_rng(seed)
    genres_pool = ["electronic", "pop", "rock", "ambient", "classical", "soundtrack", "chillout", "indie"]
    freqs = ["Hàng ngày", "Vài lần/tuần", "Cuối tuần", "Thỉnh thoảng"]
    periods = ["Sáng (06-12h)", "Chiều (12-18h)", "Tối (18-22h)", "Đêm (22-06h)"]
    contexts = ["Học tập / Làm việc", "Thư giãn", "Di chuyển", "Thể thao"]
    moods = ["Tập trung", "Thư thái", "Vui vẻ", "Năng lượng cao", "Suy tư"]
    cohorts = ["Học sinh / Sinh viên", "Người đi làm", "Nhóm tự chọn"]

    survey_dates = pd.date_range("2026-06-01", "2026-11-25", periods=n_listeners)
    survey_rows: list[dict[str, Any]] = []
    listener_profiles: dict[str, dict[str, Any]] = {}

    for i in range(n_listeners):
        lid = f"anon_ui_{i + 1:04d}"
        cohort = cohorts[i % len(cohorts)]
        # Chọn 1-3 thể loại mô phỏng theo cụm hành vi ẩn để thuật toán phân khúc tách nhóm rõ
        archetype = i % 3
        if archetype == 0:
            pref = list(rng.choice(["electronic", "pop", "indie"], size=int(rng.integers(1, 4)), replace=False))
            mood = str(rng.choice(["Năng lượng cao", "Vui vẻ"]))
            freq = str(rng.choice(["Hàng ngày", "Vài lần/tuần"], p=[0.7, 0.3]))
            dur = float(np.round(np.clip(rng.normal(75, 18), 20, 180), 1))
        elif archetype == 1:
            pref = list(rng.choice(["ambient", "classical", "chillout", "soundtrack"], size=int(rng.integers(1, 4)), replace=False))
            mood = str(rng.choice(["Tập trung", "Thư thái"]))
            freq = str(rng.choice(["Hàng ngày", "Vài lần/tuần"], p=[0.55, 0.45]))
            dur = float(np.round(np.clip(rng.normal(55, 15), 15, 150), 1))
        else:
            pref = list(rng.choice(["rock", "pop", "soundtrack"], size=int(rng.integers(1, 3)), replace=False))
            mood = str(rng.choice(["Suy tư", "Vui vẻ", "Tập trung"]))
            freq = str(rng.choice(["Cuối tuần", "Thỉnh thoảng", "Vài lần/tuần"]))
            dur = float(np.round(np.clip(rng.normal(35, 12), 10, 120), 1))

        # Mô phỏng dữ liệu thiếu tự chọn (~5% để kiểm thử khả năng chịu lỗi giá trị thiếu)
        optional_context: str | None = str(rng.choice(contexts)) if rng.random() > 0.05 else None
        survey_rows.append(
            {
                "anonymous_listener_id": lid,
                "survey_date": survey_dates[i].strftime("%Y-%m-%d"),
                "preferred_genres": "|".join(pref),
                "listening_frequency": freq,
                "average_listening_duration": dur,
                "preferred_listening_period": str(rng.choice(periods)),
                "listening_context": optional_context,
                "self_reported_mood": mood,
                "participant_group": cohort,
                "consent_given": True,
                "is_synthetic": True,
                "data_origin": SYNTHETIC_LISTENER_ORIGIN,
            }
        )
        listener_profiles[lid] = {"archetype": archetype, "pref": pref, "context": optional_context or "Thư giãn"}

    base_ts = pd.Timestamp("2026-06-01 08:00:00")
    session_rows: list[dict[str, Any]] = []
    lids = list(listener_profiles.keys())
    for idx in range(n_sessions):
        lid = lids[idx % len(lids)]
        prof = listener_profiles[lid]
        month_offset = int((idx / n_sessions) * 175)
        day_offset = int(rng.integers(0, 6))
        hour_pref = int(rng.choice([8, 10, 14, 16, 20, 21, 22, 23], p=[0.08, 0.1, 0.12, 0.12, 0.22, 0.18, 0.12, 0.06]))
        ts = base_ts + pd.Timedelta(days=month_offset + day_offset, hours=hour_pref - 8, minutes=int(rng.integers(0, 60)), seconds=int(rng.integers(0, 60)))
        chosen_genre = str(rng.choice(prof["pref"])) if rng.random() < 0.8 else str(rng.choice(genres_pool))
        sec = float(np.round(np.clip(rng.normal(195, 45), 35, 420), 1))
        comp = float(np.round(np.clip(rng.beta(4.0, 1.4), 0.1, 1.0), 3))
        tempo_val = float(np.round(np.clip(124 + (15 if chosen_genre in {"electronic", "rock"} else -24) + rng.normal(0, 9), 65, 165), 1))
        energy_val = float(np.round(np.clip(0.14 + (0.08 if chosen_genre in {"electronic", "rock"} else -0.04) + rng.normal(0, 0.025), 0.02, 0.35), 4))
        session_rows.append(
            {
                "anonymous_listener_id": lid,
                "track_id": f"synth_track_{(idx % 200):05d}",
                "genre_tag": chosen_genre,
                "listening_timestamp": ts.isoformat(),
                "listening_duration_seconds": sec,
                "completion_ratio": comp,
                "context_category": prof["context"],
                "tempo_bpm": tempo_val,
                "rms_mean": energy_val,
                "is_synthetic": True,
                "data_origin": SYNTHETIC_LISTENER_ORIGIN,
            }
        )

    return pd.DataFrame(survey_rows), pd.DataFrame(session_rows)


def _resolve_origin_status(df: pd.DataFrame) -> str:
    if df.empty:
        return INSUFFICIENT_REAL_STATUS
    if "is_synthetic" in df.columns and bool(df["is_synthetic"].any()):
        return SYNTHETIC_LISTENER_ORIGIN
    return "VERIFIED"


def analyze_genre_preferences(
    survey_df: pd.DataFrame,
    metadata_df: pd.DataFrame | None = None,
) -> dict[str, Any]:
    """Phân hệ A: Phân tích sở thích thể loại người nghe (tách biệt hoàn toàn với tag kho MTG-Jamendo)."""
    meta_top = pd.DataFrame()
    if metadata_df is not None and not metadata_df.empty and "genre_tags" in metadata_df.columns:
        meta_top = (
            metadata_df["genre_tags"]
            .loc[metadata_df["genre_tags"].fillna("") != ""]
            .str.split("|")
            .explode()
            .value_counts()
            .head(12)
            .rename_axis("Thể loại (Metadata)")
            .reset_index(name="Số bản nhạc MTG-Jamendo")
        )

    if survey_df.empty or "preferred_genres" not in survey_df.columns:
        return {
            "status": INSUFFICIENT_REAL_STATUS,
            "genre_counts_df": pd.DataFrame(),
            "cohort_genre_df": pd.DataFrame(),
            "metadata_baseline_df": meta_top,
        }

    origin = _resolve_origin_status(survey_df)
    valid = survey_df.copy()
    valid["preferred_genres"] = valid["preferred_genres"].fillna("").astype(str)
    exploded = (
        valid.assign(genre=valid["preferred_genres"].str.split(r"[|;]"))
        .explode("genre")
    )
    exploded["genre"] = exploded["genre"].astype(str).str.strip()
    exploded = exploded[exploded["genre"] != ""]
    if exploded.empty:
        return {
            "status": INSUFFICIENT_DATA_STATUS,
            "genre_counts_df": pd.DataFrame(),
            "cohort_genre_df": pd.DataFrame(),
            "metadata_baseline_df": meta_top,
        }

    counts_df = (
        exploded["genre"]
        .value_counts()
        .rename_axis("Thể loại")
        .reset_index(name="Số lượt chọn")
    )
    total_votes = max(1, int(counts_df["Số lượt chọn"].sum()))
    counts_df["Tỷ lệ (%)"] = (100.0 * counts_df["Số lượt chọn"] / total_votes).round(2)

    cohort_df = pd.DataFrame()
    if "participant_group" in exploded.columns and exploded["participant_group"].notna().any():
        cohort_df = (
            exploded.dropna(subset=["participant_group"])
            .groupby(["participant_group", "genre"], as_index=False)
            .size()
            .rename(columns={"participant_group": "Nhóm tham gia", "genre": "Thể loại", "size": "Số lượt chọn"})
        )

    return {
        "status": origin,
        "genre_counts_df": counts_df,
        "cohort_genre_df": cohort_df,
        "metadata_baseline_df": meta_top,
    }


def analyze_listening_habits(
    survey_df: pd.DataFrame,
    sessions_df: pd.DataFrame,
) -> dict[str, Any]:
    """Phân hệ B: Thói quen khung giờ, ngày trong tuần và phân bố thời lượng nghe."""
    if sessions_df.empty and survey_df.empty:
        return {
            "status": INSUFFICIENT_REAL_STATUS,
            "heatmap_df": pd.DataFrame(),
            "weekly_df": pd.DataFrame(),
            "duration_df": pd.DataFrame(),
            "frequency_df": pd.DataFrame(),
        }

    origin = _resolve_origin_status(sessions_df if not sessions_df.empty else survey_df)
    heatmap_df = pd.DataFrame()
    weekly_df = pd.DataFrame()

    if not sessions_df.empty and "listening_timestamp" in sessions_df.columns:
        work = sessions_df.copy()
        work["ts"] = pd.to_datetime(work["listening_timestamp"], errors="coerce")
        work = work.dropna(subset=["ts"])
        if not work.empty:
            work["hour"] = work["ts"].dt.hour
            work["day_idx"] = work["ts"].dt.day_of_week
            work["day_vi"] = work["day_idx"].map(lambda idx: DAY_ORDER_VI[int(idx)])
            piv = (
                work.pivot_table(index="day_vi", columns="hour", values="track_id", aggfunc="count", fill_value=0)
                .reindex(index=DAY_ORDER_VI, columns=list(range(24)), fill_value=0)
            )
            heatmap_df = piv

            work["duration_min"] = pd.to_numeric(work["listening_duration_seconds"], errors="coerce").fillna(0.0) / 60.0
            weekly_df = (
                work.groupby(["day_idx", "day_vi"], as_index=False)
                .agg(session_count=("track_id", "count"), total_minutes=("duration_min", "sum"))
                .sort_values("day_idx")
                .rename(columns={"day_vi": "Ngày trong tuần", "session_count": "Số phiên nghe", "total_minutes": "Tổng phút nghe"})
            )
            weekly_df["Tổng phút nghe"] = weekly_df["Tổng phút nghe"].round(1)

    duration_df = pd.DataFrame()
    frequency_df = pd.DataFrame()
    if not survey_df.empty:
        if "average_listening_duration" in survey_df.columns:
            dvals = pd.to_numeric(survey_df["average_listening_duration"], errors="coerce").dropna()
            if not dvals.empty:
                duration_df = pd.DataFrame({"Thời lượng nghe (phút/ngày)": dvals})
        if "listening_frequency" in survey_df.columns:
            freq_clean = survey_df["listening_frequency"].dropna().astype(str).str.strip()
            freq_clean = freq_clean[freq_clean != ""]
            if not freq_clean.empty:
                frequency_df = freq_clean.value_counts().rename_axis("Tần suất nghe").reset_index(name="Số người tham gia")

    return {
        "status": origin,
        "heatmap_df": heatmap_df,
        "weekly_df": weekly_df,
        "duration_df": duration_df,
        "frequency_df": frequency_df,
    }


def analyze_music_and_mood(
    survey_df: pd.DataFrame,
    sessions_df: pd.DataFrame,
) -> dict[str, Any]:
    """Phân hệ C: Đối chiếu tâm trạng tự báo cáo, thể loại và đặc trưng tín hiệu độc lập (không suy luận nhân quả)."""
    caution_note = (
        "Lưu ý khoa học & đạo đức: Tâm trạng (`self_reported_mood`) là cảm nhận chủ quan do người tham gia tự báo cáo. "
        "Tuyệt đối không suy luận chẩn đoán tâm lý và không khẳng định âm nhạc gây ra cảm xúc chỉ từ liên kết thống kê."
    )
    if survey_df.empty or "self_reported_mood" not in survey_df.columns:
        return {
            "status": INSUFFICIENT_REAL_STATUS,
            "mood_genre_df": pd.DataFrame(),
            "mood_acoustic_df": pd.DataFrame(),
            "acousticness_status": INSUFFICIENT_DATA_STATUS,
            "caution_note": caution_note,
        }

    origin = _resolve_origin_status(survey_df)
    sub = survey_df.dropna(subset=["self_reported_mood"]).copy()
    sub["preferred_genres"] = sub["preferred_genres"].fillna("").astype(str)
    exp = sub.assign(genre=sub["preferred_genres"].str.split(r"[|;]")).explode("genre", ignore_index=True)
    exp["genre"] = exp["genre"].astype(str).str.strip()
    exp = exp[(exp["genre"] != "") & (exp["self_reported_mood"].astype(str).str.strip() != "")]

    mood_genre_df = pd.DataFrame()
    if not exp.empty:
        mood_genre_df = pd.crosstab(exp["self_reported_mood"], exp["genre"])

    mood_acoustic_df = pd.DataFrame()
    if not sessions_df.empty and {"anonymous_listener_id", "tempo_bpm", "rms_mean"}.issubset(sessions_df.columns):
        merged = sessions_df.merge(
            survey_df[["anonymous_listener_id", "self_reported_mood"]].dropna(),
            on="anonymous_listener_id",
            how="inner",
        )
        if not merged.empty:
            mood_acoustic_df = merged[["self_reported_mood", "tempo_bpm", "rms_mean", "context_category"]].copy()

    return {
        "status": origin,
        "mood_genre_df": mood_genre_df,
        "mood_acoustic_df": mood_acoustic_df,
        "acousticness_status": "INSUFFICIENT DATA (Không dùng Spotify; chưa trích xuất đặc trưng audio MTG-Jamendo thật)",
        "caution_note": caution_note,
    }


def segment_listeners(
    survey_df: pd.DataFrame,
    sessions_df: pd.DataFrame,
    method: str = "kmeans",
    n_clusters: int = 3,
    random_state: int = 42,
) -> dict[str, Any]:
    """Phân hệ D: Phân nhóm hành vi ẩn danh bằng K-Means hoặc Hierarchical Clustering + chiếu PCA 2D."""
    issues = check_no_pii_or_spotify_leak(survey_df)
    if issues:
        raise ValueError(f"Vi phạm kiểm soát quyền riêng tư: {issues}")

    if survey_df.empty or len(survey_df) < max(6, n_clusters + 2):
        return {
            "status": INSUFFICIENT_REAL_STATUS if survey_df.empty else INSUFFICIENT_DATA_STATUS,
            "points_df": pd.DataFrame(),
            "profile_df": pd.DataFrame(),
            "silhouette": float("nan"),
        }

    origin = _resolve_origin_status(survey_df)
    work = survey_df.copy()
    work["preferred_genres"] = work["preferred_genres"].fillna("").astype(str)

    # Trích xuất chỉ số hành vi phi định danh cho mỗi anonymous_listener_id
    genres_list = work["preferred_genres"].map(lambda s: [g.strip() for g in s.replace(";", "|").split("|") if g.strip()])
    top_vocab = [g for g, _ in Counter(g for gl in genres_list for g in gl).most_common(5)]

    session_agg = pd.DataFrame()
    if not sessions_df.empty and "anonymous_listener_id" in sessions_df.columns:
        s_clean = sessions_df.copy()
        s_clean["comp"] = pd.to_numeric(s_clean.get("completion_ratio", 0.75), errors="coerce").fillna(0.75)
        s_clean["sec"] = pd.to_numeric(s_clean["listening_duration_seconds"], errors="coerce").fillna(0.0)
        session_agg = (
            s_clean.groupby("anonymous_listener_id", as_index=False)
            .agg(session_count=("track_id", "count"), mean_completion=("comp", "mean"), session_avg_min=("sec", lambda v: float(np.mean(v)) / 60.0))
        )

    feat_rows: list[dict[str, float]] = []
    for idx, row in work.iterrows():
        gl = genres_list.loc[idx]
        div = float(len(set(gl)))
        freq_score = FREQ_SCORE_MAP.get(str(row.get("listening_frequency", "")), 2.0)
        avg_dur = float(pd.to_numeric(row.get("average_listening_duration"), errors="coerce") or 45.0)
        if math.isnan(avg_dur):
            avg_dur = 45.0
        item: dict[str, float] = {
            "listening_frequency_score": freq_score,
            "avg_duration_minutes": avg_dur,
            "music_diversity_count": div,
            "preference_consistency": float(1.0 / max(1.0, div)),
        }
        for tg in top_vocab:
            item[f"pref_{tg}"] = 1.0 if tg in gl else 0.0
        feat_rows.append(item)

    feat_df = pd.DataFrame(feat_rows)
    if not session_agg.empty:
        merged_s = work[["anonymous_listener_id"]].merge(session_agg, on="anonymous_listener_id", how="left")
        feat_df["session_count"] = merged_s["session_count"].fillna(0.0).to_numpy()
        feat_df["preference_consistency"] = merged_s["mean_completion"].fillna(feat_df["preference_consistency"]).to_numpy()

    prep = Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())])
    X_scaled = prep.fit_transform(feat_df)

    if method == "hierarchical":
        labels = AgglomerativeClustering(n_clusters=n_clusters).fit_predict(X_scaled)
    else:
        labels = KMeans(n_clusters=n_clusters, n_init=20, random_state=random_state).fit_predict(X_scaled)

    sil = float(silhouette_score(X_scaled, labels)) if 1 < len(set(labels)) < len(X_scaled) else float("nan")
    dbi = float(davies_bouldin_score(X_scaled, labels)) if 1 < len(set(labels)) < len(X_scaled) else float("nan")
    chi = float(calinski_harabasz_score(X_scaled, labels)) if 1 < len(set(labels)) < len(X_scaled) else float("nan")
    pca = PCA(n_components=2, random_state=random_state)
    coords = pca.fit_transform(X_scaled)

    points_df = pd.DataFrame(
        {
            "PC1": coords[:, 0],
            "PC2": coords[:, 1],
            "Nhóm người nghe": [f"Nhóm {int(lbl) + 1}" for lbl in labels],
            "anonymous_listener_id": work["anonymous_listener_id"].astype(str).to_numpy(),
            "Thể loại ưa thích": work["preferred_genres"].to_numpy(),
            "Tần suất nghe": work.get("listening_frequency", pd.Series(["Chưa rõ"] * len(work))).fillna("Chưa rõ").to_numpy(),
            "Thời lượng TB (phút)": feat_df["avg_duration_minutes"].round(1).to_numpy(),
            "Độ đa dạng thể loại": feat_df["music_diversity_count"].to_numpy(),
        }
    )

    prof_cols = ["listening_frequency_score", "avg_duration_minutes", "music_diversity_count", "preference_consistency"]
    prof_src = feat_df[prof_cols].copy()
    prof_src["Nhóm người nghe"] = [f"Nhóm {int(lbl) + 1}" for lbl in labels]
    profile_df = prof_src.groupby("Nhóm người nghe", as_index=False).mean().round(2)

    return {
        "status": origin,
        "method": method,
        "points_df": points_df,
        "profile_df": profile_df,
        "silhouette": sil,
        "davies_bouldin": dbi,
        "calinski_harabasz": chi,
        "k_selection_note": "Không chọn K chỉ để làm đẹp biểu đồ; đối chiếu đồng thời Silhouette (cao), Davies–Bouldin (thấp) và Calinski–Harabasz (cao).",
        "variance_ratio_2d": pca.explained_variance_ratio_,
    }


def compare_listener_groups(
    survey_df: pd.DataFrame,
    group_a: str,
    group_b: str,
    target_genre: str = "electronic",
    alpha: float = 0.05,
) -> dict[str, Any]:
    """So sánh sở thích (tỷ lệ + Wilson CI + Chi-square) và thời lượng nghe (Mann–Whitney U) giữa 2 nhóm khảo sát."""
    if survey_df.empty or "participant_group" not in survey_df.columns:
        return {"status": INSUFFICIENT_REAL_STATUS, "valid": False}

    origin = _resolve_origin_status(survey_df)
    total_cells = max(1, survey_df.size)
    missing_rate_pct = round(100.0 * float(survey_df.isna().sum().sum()) / total_cells, 2)
    sampling_meta = {
        "sample_size": len(survey_df),
        "sampling_method": "Khảo sát thuận tiện tự nguyện (Convenience Sampling)",
        "missing_data_rate_pct": missing_rate_pct,
        "potential_sampling_bias": (
            "Mẫu khảo sát thuận tiện không đại diện cho toàn bộ dân số người nghe; "
            "có thể tồn tại thiên kiến tự chọn theo nhóm người dùng tham gia."
        ),
    }

    sub_a = survey_df[survey_df["participant_group"] == group_a]
    sub_b = survey_df[survey_df["participant_group"] == group_b]
    if len(sub_a) < 2 or len(sub_b) < 2:
        return {"status": INSUFFICIENT_DATA_STATUS, "valid": False, "sampling_metadata": sampling_meta}

    def _has_genre(df_part: pd.DataFrame) -> np.ndarray:
        return df_part["preferred_genres"].fillna("").astype(str).str.contains(target_genre, regex=False).to_numpy()

    def _wilson_ci(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
        if n <= 0:
            return (0.0, 0.0)
        p = k / n
        denom = 1.0 + z * z / n
        center = (p + z * z / (2.0 * n)) / denom
        half = (z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n)) / denom
        return (round(max(0.0, center - half) * 100.0, 2), round(min(1.0, center + half) * 100.0, 2))

    ha = _has_genre(sub_a)
    hb = _has_genre(sub_b)
    ka, na = int(ha.sum()), len(sub_a)
    kb, nb = int(hb.sum()), len(sub_b)
    ct = np.array([[ka, na - ka], [kb, nb - kb]], dtype=float)
    prop_test = run_hypothesis_test("chi_square", contingency_table=ct, alpha=alpha)

    dur_a = pd.to_numeric(sub_a.get("average_listening_duration"), errors="coerce").dropna().to_numpy()
    dur_b = pd.to_numeric(sub_b.get("average_listening_duration"), errors="coerce").dropna().to_numpy()
    dur_test = (
        run_hypothesis_test("mann_whitney_u", groups=[dur_a, dur_b], alpha=alpha)
        if len(dur_a) >= 2 and len(dur_b) >= 2
        else None
    )

    return {
        "status": origin,
        "valid": True,
        "target_genre": target_genre,
        "sampling_metadata": sampling_meta,
        "group_a": {"name": group_a, "n": na, "genre_count": ka, "share_pct": round(100.0 * ka / na, 2), "wilson_ci95": _wilson_ci(ka, na)},
        "group_b": {"name": group_b, "n": nb, "genre_count": kb, "share_pct": round(100.0 * kb / nb, 2), "wilson_ci95": _wilson_ci(kb, nb)},
        "proportion_hypothesis_test": prop_test,
        "duration_hypothesis_test": dur_test,
    }


def analyze_music_trends(
    sessions_df: pd.DataFrame,
    survey_df: pd.DataFrame,
    min_periods_for_forecast: int = 6,
) -> dict[str, Any]:
    """Phân hệ E: Xu hướng ngày/tuần/tháng, Moving Average, phát hiện điểm gãy & chặn dự báo giả."""
    if sessions_df.empty or "listening_timestamp" not in sessions_df.columns or "genre_tag" not in sessions_df.columns:
        return {
            "status": INSUFFICIENT_REAL_STATUS,
            "forecast_status": INSUFFICIENT_DATA_STATUS,
            "monthly_trend_df": pd.DataFrame(),
            "weekly_trend_df": pd.DataFrame(),
            "daily_trend_df": pd.DataFrame(),
            "trend_delta_df": pd.DataFrame(),
            "seasonal_df": pd.DataFrame(),
            "change_points_df": pd.DataFrame(),
        }

    origin = _resolve_origin_status(sessions_df)
    is_synth = origin == SYNTHETIC_LISTENER_ORIGIN

    work = sessions_df.copy()
    work["ts"] = pd.to_datetime(work["listening_timestamp"], errors="coerce")
    work = work.dropna(subset=["ts"])
    work["genre_tag"] = work["genre_tag"].fillna("").astype(str).str.strip()
    work = work[work["genre_tag"] != ""]
    if work.empty:
        return {
            "status": INSUFFICIENT_DATA_STATUS,
            "forecast_status": INSUFFICIENT_DATA_STATUS,
            "monthly_trend_df": pd.DataFrame(),
            "weekly_trend_df": pd.DataFrame(),
            "daily_trend_df": pd.DataFrame(),
            "trend_delta_df": pd.DataFrame(),
            "seasonal_df": pd.DataFrame(),
            "change_points_df": pd.DataFrame(),
        }

    work["month"] = work["ts"].dt.to_period("M").astype(str)
    work["week"] = work["ts"].dt.to_period("W").astype(str)
    work["day"] = work["ts"].dt.strftime("%Y-%m-%d")
    months_sorted = sorted(work["month"].unique().tolist())

    monthly = (
        work.groupby(["month", "genre_tag"], as_index=False)
        .size()
        .rename(columns={"month": "Tháng", "genre_tag": "Thể loại", "size": "Số phiên"})
    )
    month_totals = monthly.groupby("Tháng")["Số phiên"].transform("sum")
    monthly["Tỷ trọng (%)"] = (100.0 * monthly["Số phiên"] / month_totals).round(2)

    weekly_trend = (
        work.groupby("week", as_index=False)
        .size()
        .sort_values("week")
        .rename(columns={"week": "Tuần", "size": "Số phiên"})
    )
    weekly_trend["Moving Avg (3 tuần)"] = weekly_trend["Số phiên"].rolling(window=3, min_periods=1).mean().round(2)

    daily_trend = (
        work.groupby("day", as_index=False)
        .size()
        .sort_values("day")
        .rename(columns={"day": "Ngày", "size": "Số phiên"})
    )
    daily_trend["Moving Avg (7 ngày)"] = daily_trend["Số phiên"].rolling(window=7, min_periods=1).mean().round(2)

    # Phát hiện điểm thay đổi (Change Point Detection) bằng z-score trên chuỗi tuần
    cp_rows: list[dict[str, Any]] = []
    if len(weekly_trend) >= 5 and float(weekly_trend["Số phiên"].std(ddof=1)) > 1e-9:
        w_vals = weekly_trend["Số phiên"].to_numpy(dtype=float)
        z_scores = (w_vals - np.mean(w_vals)) / np.std(w_vals, ddof=1)
        for row_idx, z in enumerate(z_scores):
            if abs(z) >= 1.8:
                cp_rows.append(
                    {
                        "Mốc tuần": weekly_trend.iloc[row_idx]["Tuần"],
                        "Số phiên": int(weekly_trend.iloc[row_idx]["Số phiên"]),
                        "Z-score": round(float(z), 2),
                        "Nhận xét": "Biến động đột biến cao" if z > 0 else "Biến động giảm mạnh",
                    }
                )
    change_points_df = pd.DataFrame(cp_rows)

    trend_delta_df = pd.DataFrame()
    if len(months_sorted) >= 2:
        mid = len(months_sorted) // 2
        early_m = set(months_sorted[:mid])
        late_m = set(months_sorted[mid:])
        early_share = monthly[monthly["Tháng"].isin(early_m)].groupby("Thể loại")["Tỷ trọng (%)"].mean()
        late_share = monthly[monthly["Tháng"].isin(late_m)].groupby("Thể loại")["Tỷ trọng (%)"].mean()
        delta_rows = []
        for g in sorted(set(monthly["Thể loại"])):
            e_val = float(early_share.get(g, 0.0))
            l_val = float(late_share.get(g, 0.0))
            diff = round(l_val - e_val, 2)
            delta_rows.append(
                {
                    "Thể loại": g,
                    "Nửa đầu (%)": round(e_val, 2),
                    "Nửa sau (%)": round(l_val, 2),
                    "Chênh lệch (điểm %)": diff,
                    "Xu hướng quan sát": "Tăng tỷ trọng" if diff > 0.5 else ("Giảm tỷ trọng" if diff < -0.5 else "Ổn định"),
                }
            )
        trend_delta_df = pd.DataFrame(delta_rows).sort_values("Chênh lệch (điểm %)", ascending=False)

    seasonal_df = pd.DataFrame()
    if not survey_df.empty and "preferred_listening_period" in survey_df.columns:
        per_clean = survey_df["preferred_listening_period"].dropna().astype(str).str.strip()
        if not per_clean.empty:
            seasonal_df = per_clean.value_counts().rename_axis("Khung thời gian").reset_index(name="Số người nghe")

    can_forecast = (not is_synth) and (len(months_sorted) >= min_periods_for_forecast)
    forecast_status = "VERIFIED_FORECAST_READY" if can_forecast else INSUFFICIENT_DATA_STATUS

    return {
        "status": origin,
        "forecast_status": forecast_status,
        "n_months": len(months_sorted),
        "monthly_trend_df": monthly,
        "weekly_trend_df": weekly_trend,
        "daily_trend_df": daily_trend,
        "trend_delta_df": trend_delta_df,
        "seasonal_df": seasonal_df,
        "change_points_df": change_points_df,
    }
