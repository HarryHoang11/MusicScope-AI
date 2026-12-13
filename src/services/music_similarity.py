"""Dịch vụ Phân tích Độ tương đồng Âm nhạc (Euclidean, Manhattan, Cosine, Pearson, Mahalanobis) chống rò rỉ dữ liệu."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import MinMaxScaler, RobustScaler, StandardScaler

from src.feature_extraction.extractor import FEATURE_NAMES
from src.preprocessing.dataset_builder import (
    FORBIDDEN_MODEL_COLUMNS,
    _select_validated_numeric_columns,
    normalize_column_name,
    select_model_features,
)

METADATA_NUMERIC_SIMILARITY_FEATURES: tuple[str, ...] = (
    "duration_seconds",
    "n_genre_tags",
    "n_instrument_tags",
    "n_mood_theme_tags",
    "n_total_tags",
)
_METADATA_SIMILARITY_FORBIDDEN = FORBIDDEN_MODEL_COLUMNS - frozenset(METADATA_NUMERIC_SIMILARITY_FEATURES)

SIMILARITY_SCALER_DOCS: dict[str, dict[str, str]] = {
    "standard": {
        "label": "StandardScaler (Chuẩn hóa Z-score)",
        "description": "Đưa mọi đặc trưng về trung bình 0 và độ lệch chuẩn 1; cân bằng thang đo khác nhau (Hz, BPM, RMS).",
    },
    "minmax": {
        "label": "MinMaxScaler (Đưa về [0, 1])",
        "description": "Co giãn tuyến tính theo min–max; giữ dấu dương nhưng nhạy cảm với ngoại lai.",
    },
    "robust": {
        "label": "RobustScaler (Trung vị & IQR)",
        "description": "Chuẩn hóa theo trung vị và khoảng tứ phân vị IQR; bền vững khi có ngoại lai cực trị.",
    },
}

SIMILARITY_METRIC_DOCS: dict[str, dict[str, str]] = {
    "cosine": {
        "label": "Cosine Similarity",
        "pros": "Đo góc hướng giữa hai vector đặc trưng, bất biến theo tỷ lệ độ lớn và hiệu quả O(N·d) trên tập dữ liệu lớn.",
        "cons": "Không phân biệt hai bản nhạc có tỷ lệ đặc trưng giống nhau nhưng khác hẳn cường độ tuyệt đối.",
    },
    "euclidean": {
        "label": "Euclidean Distance (L2)",
        "pros": "Trực quan về khoảng cách hình học trong không gian đặc trưng đã chuẩn hóa.",
        "cons": "Nhạy cảm với chiều dữ liệu lớn và ngoại lai nếu chưa chuẩn hóa.",
    },
    "manhattan": {
        "label": "Manhattan Distance (L1)",
        "pros": "Ít bị khuếch đại bởi sai lệch đột biến ở một đặc trưng đơn lẻ so với L2.",
        "cons": "Khoảng cách cộng dồn tăng theo số chiều chọn.",
    },
    "pearson": {
        "label": "Pearson Correlation",
        "pros": "Đo độ tương đồng hình dạng dao động giữa hai profile đặc trưng bất kể độ lệch offset.",
        "cons": "Yêu cầu ít nhất 2 đặc trưng và vector truy vấn không được hằng số.",
    },
    "mahalanobis": {
        "label": "Mahalanobis Distance",
        "pros": "Tính đến hiệp phương sai và tương quan giữa các đặc trưng, bất biến với phép biến đổi tỷ lệ.",
        "cons": "Chỉ hợp lệ khi cỡ mẫu tham chiếu vượt xa số đặc trưng (n > d + 2) và ma trận hiệp phương sai không suy biến.",
    },
}


def _enforce_no_spotify_columns(df: pd.DataFrame) -> None:
    spotify_cols = [str(c) for c in df.columns if "spotify" in str(c).lower()]
    if spotify_cols:
        raise ValueError(f"Vi phạm quy tắc cấm dữ liệu Spotify: {spotify_cols}")


def _validate_similarity_features(
    df: pd.DataFrame,
    feature_cols: list[str] | None,
    *,
    is_metadata_only: bool = False,
) -> pd.DataFrame:
    """Apply fail-closed canonical leakage firewall before similarity selection or scaling."""
    _enforce_no_spotify_columns(df)
    if is_metadata_only:
        return _select_validated_numeric_columns(
            df,
            feature_cols,
            allowed_features=METADATA_NUMERIC_SIMILARITY_FEATURES,
            forbidden_columns=_METADATA_SIMILARITY_FORBIDDEN,
        )
    return select_model_features(df, feature_cols, allowed_features=FEATURE_NAMES)


def get_available_similarity_features(df: pd.DataFrame, is_metadata_only: bool = False) -> list[str]:
    """Chỉ trả về các trường số hợp lệ thực sự tồn tại trong DataFrame (không bịa đặc trưng, không Spotify)."""
    _enforce_no_spotify_columns(df)
    candidates = METADATA_NUMERIC_SIMILARITY_FEATURES if is_metadata_only else FEATURE_NAMES
    candidate_norms = {normalize_column_name(c) for c in candidates}
    if not any(normalize_column_name(col) in candidate_norms for col in df.columns):
        return []
    validated_df = _validate_similarity_features(df, None, is_metadata_only=is_metadata_only)
    return list(validated_df.columns)


def _build_scaler(scaler_name: str) -> Any:
    if scaler_name == "minmax":
        return MinMaxScaler()
    if scaler_name == "robust":
        return RobustScaler()
    if scaler_name == "standard":
        return StandardScaler()
    raise ValueError(f"Bộ chuẩn hóa không hợp lệ: {scaler_name!r}")


def prepare_scaled_similarity_pool(
    df: pd.DataFrame,
    feature_cols: list[str] | None = None,
    scaler_name: str = "standard",
    reference_split: str | None = "train",
    *,
    is_metadata_only: bool = False,
) -> dict[str, Any]:
    """Làm sạch, loại track trùng, loại đặc trưng hằng số và khớp scaler chỉ trên tập tham chiếu."""
    _enforce_no_spotify_columns(df)
    if df.empty:
        return {"valid": False, "reason": "Tập dữ liệu đầu vào rỗng."}
    if "track_id" not in df.columns:
        return {"valid": False, "reason": "Thiếu cột định danh track_id."}
    if feature_cols is not None and not feature_cols:
        return {"valid": False, "reason": "Chưa chọn đặc trưng số hợp lệ nào."}

    validated_df = _validate_similarity_features(df, feature_cols, is_metadata_only=is_metadata_only)
    resolved_cols = list(validated_df.columns)

    raw_len = len(df)
    dedup_df = df.drop_duplicates(subset=["track_id"], keep="first")
    validated_work = validated_df.loc[dedup_df.index].reset_index(drop=True)
    work = dedup_df.reset_index(drop=True)
    dup_removed = raw_len - len(work)

    # Giữ lại các đặc trưng thực sự tồn tại và không hoàn toàn hằng số
    numeric_df = validated_work[resolved_cols].astype(np.float64).replace([np.inf, -np.inf], np.nan)
    kept_cols: list[str] = []
    dropped_const_cols: list[str] = []
    for col in resolved_cols:
        col_vals = numeric_df[col].dropna()
        if col_vals.empty or float(col_vals.std(ddof=0)) <= 1e-12:
            dropped_const_cols.append(col)
        else:
            kept_cols.append(col)

    if not kept_cols:
        return {
            "valid": False,
            "reason": "Toàn bộ đặc trưng đã chọn đều thiếu hoặc có phương sai bằng 0 (hằng số).",
            "dropped_constant_features": dropped_const_cols,
        }

    # Xác định tập tham chiếu để fit imputer + scaler nhằm chống data leakage
    if reference_split and "split" in work.columns and int((work["split"] == reference_split).sum()) >= 5:
        ref_mask = (work["split"] == reference_split).to_numpy()
        fit_scope_note = f"Chỉ khớp scaler trên tập tham chiếu `{reference_split}` ({int(ref_mask.sum()):,} bản nhạc) để chống rò rỉ."
    else:
        ref_mask = np.ones(len(work), dtype=bool)
        fit_scope_note = f"Khớp scaler trên toàn bộ tập hiện hành ({len(work):,} bản nhạc; không phân tách dự đoán nhãn)."

    X_raw = numeric_df[kept_cols].to_numpy(dtype=float)
    imputer = SimpleImputer(strategy="median")
    X_ref_imp = imputer.fit_transform(X_raw[ref_mask])
    X_all_imp = imputer.transform(X_raw)

    scaler = _build_scaler(scaler_name)
    scaler.fit(X_ref_imp)
    X_scaled = scaler.transform(X_all_imp)

    return {
        "valid": True,
        "df": work,
        "feature_cols": kept_cols,
        "dropped_constant_features": dropped_const_cols,
        "duplicates_removed": dup_removed,
        "X_scaled": X_scaled,
        "ref_mask": ref_mask,
        "scaler_name": scaler_name,
        "fit_scope_note": fit_scope_note,
        "is_metadata_only": bool(is_metadata_only),
        "leakage_guard_verified": True,
    }


def search_similar_tracks(
    pool: dict[str, Any],
    query_track_id: str,
    metric: str = "cosine",
    top_k: int = 10,
) -> dict[str, Any]:
    """Tìm Top-K bản nhạc tương đồng trong O(N·d) không tạo ma trận N×N cho dataset lớn."""
    if not pool.get("valid", False):
        return {"valid": False, "reason": pool.get("reason", "Không gian đặc trưng không hợp lệ.")}
    if pool.get("leakage_guard_verified") is not True:
        raise ValueError("Leakage guard triggered: similarity pool must pass prepare_scaled_similarity_pool firewall.")

    df: pd.DataFrame = pool["df"]
    X: np.ndarray = pool["X_scaled"]
    feat_cols: list[str] = pool["feature_cols"]
    _validate_similarity_features(df, list(feat_cols), is_metadata_only=bool(pool.get("is_metadata_only", False)))

    matches = df.index[df["track_id"].astype(str) == str(query_track_id)].tolist()
    if not matches:
        return {"valid": False, "reason": f"Không tìm thấy track_id={query_track_id!r} trong tập dữ liệu."}
    q_idx = int(matches[0])
    q_vec = X[q_idx]

    n_samples, n_dims = X.shape
    warnings: list[str] = []

    if metric == "cosine":
        q_norm = float(np.linalg.norm(q_vec))
        x_norms = np.linalg.norm(X, axis=1)
        denom = x_norms * max(1e-12, q_norm)
        sims = np.where((x_norms > 1e-12) & (q_norm > 1e-12), (X @ q_vec) / np.where(denom > 1e-12, denom, 1.0), 0.0)
        sims = np.clip(sims, -1.0, 1.0)
        if q_norm <= 1e-12 or int(np.sum(x_norms <= 1e-12)) > 0:
            warnings.append("Phát hiện vector chuẩn hóa bằng 0; điểm Cosine được gán an toàn bằng 0.0 thay vì NaN.")
        dists = 1.0 - sims
    elif metric == "euclidean":
        dists = np.linalg.norm(X - q_vec, axis=1)
        sims = 1.0 / (1.0 + dists)
    elif metric == "manhattan":
        dists = np.sum(np.abs(X - q_vec), axis=1)
        sims = 1.0 / (1.0 + dists)
    elif metric == "pearson":
        if n_dims < 2:
            return {"valid": False, "reason": "Pearson Correlation yêu cầu ít nhất 2 đặc trưng biến thiên."}
        q_centered = q_vec - np.mean(q_vec)
        q_std = float(np.linalg.norm(q_centered))
        X_centered = X - np.mean(X, axis=1, keepdims=True)
        x_stds = np.linalg.norm(X_centered, axis=1)
        denom = x_stds * max(1e-12, q_std)
        sims = np.where((x_stds > 1e-12) & (q_std > 1e-12), (X_centered @ q_centered) / np.where(denom > 1e-12, denom, 1.0), 0.0)
        sims = np.clip(sims, -1.0, 1.0)
        if q_std <= 1e-12:
            warnings.append("Vector truy vấn không biến thiên giữa các đặc trưng; Pearson trả 0.0 an toàn.")
        dists = 1.0 - sims
    elif metric == "mahalanobis":
        ref_X = X[pool["ref_mask"]]
        if ref_X.shape[0] <= n_dims + 2:
            return {
                "valid": False,
                "reason": f"Mahalanobis Distance không hợp lệ vì cỡ mẫu tham chiếu ({ref_X.shape[0]}) <= số đặc trưng + 2 ({n_dims + 2}). Hãy chọn Euclidean hoặc Cosine.",
            }
        cov = np.cov(ref_X, rowvar=False)
        cov = np.atleast_2d(cov)
        rank = int(np.linalg.matrix_rank(cov))
        cond = float(np.linalg.cond(cov)) if rank == n_dims else float("inf")
        if rank < n_dims or cond > 1e8 or not np.all(np.isfinite(cov)):
            return {
                "valid": False,
                "reason": "Ma trận hiệp phương sai bị suy biến / đa cộng tuyến quá cao (rank thiếu hoặc điều kiện số > 1e8). Hãy giảm bớt đặc trưng trùng lặp hoặc dùng Cosine/Euclidean.",
            }
        inv_cov = np.linalg.inv(cov)
        diffs = X - q_vec
        quad = np.einsum("ij,jk,ik->i", diffs, inv_cov, diffs)
        dists = np.sqrt(np.maximum(0.0, quad))
        sims = 1.0 / (1.0 + dists)
    else:
        return {"valid": False, "reason": f"Phương pháp similarity không hỗ trợ: {metric!r}"}

    # Sắp xếp ổn định: theo distance tăng dần, nếu hòa thì theo track_id tăng dần (bỏ query khỏi Top-K)
    track_ids = df["track_id"].astype(str).to_numpy()
    order = sorted(
        (i for i in range(n_samples) if i != q_idx),
        key=lambda i: (round(float(dists[i]), 9), track_ids[i]),
    )
    chosen = order[: max(1, min(int(top_k), len(order)))]

    display_meta_cols = [c for c in ("artist_id", "genre_tags", "split", "license_category") if c in df.columns]
    key_feat_preview = feat_cols[:4]

    rows: list[dict[str, Any]] = []
    for rank_no, idx in enumerate(chosen, start=1):
        abs_diffs = np.abs(X[idx] - q_vec)
        top_match_idx = np.argsort(abs_diffs)[: min(3, len(feat_cols))]
        why_feats = ", ".join(f"{feat_cols[j]} (Δz={abs_diffs[j]:.2f})" for j in top_match_idx)
        row: dict[str, Any] = {
            "rank": rank_no,
            "track_id": str(df.iloc[idx]["track_id"]),
        }
        for mc in display_meta_cols:
            row[mc] = df.iloc[idx][mc]
        for kc in key_feat_preview:
            row[kc] = round(float(pd.to_numeric(df.iloc[idx][kc], errors="coerce")), 4)
        row["similarity_score"] = round(float(sims[idx]), 5)
        row["distance"] = round(float(dists[idx]), 5)
        row["explanation"] = f"Tương đồng cao nhất ở: {why_feats}"
        rows.append(row)

    results_df = pd.DataFrame(rows)

    # Tạo ma trận cặp CHỈ trên [query] + Top-K (<= 21x21) để vẽ Heatmap tiết kiệm bộ nhớ
    subset_indices = [q_idx, *chosen]
    X_sub = X[subset_indices]
    if metric in {"cosine", "pearson"}:
        X_use = X_sub - np.mean(X_sub, axis=1, keepdims=True) if metric == "pearson" else X_sub
        norms = np.linalg.norm(X_use, axis=1, keepdims=True)
        X_unit = np.divide(X_use, np.where(norms > 1e-12, norms, 1.0))
        mat = np.clip(X_unit @ X_unit.T, -1.0, 1.0)
    else:
        diff_sub = X_sub[:, None, :] - X_sub[None, :, :]
        d_sub = np.sum(np.abs(diff_sub), axis=2) if metric == "manhattan" else np.linalg.norm(diff_sub, axis=2)
        mat = 1.0 / (1.0 + d_sub)

    sub_labels = [f"[Query] {df.iloc[q_idx]['track_id']}"] + [f"#{r+1} {df.iloc[idx]['track_id']}" for r, idx in enumerate(chosen)]
    heatmap_df = pd.DataFrame(np.round(mat, 4), index=sub_labels, columns=sub_labels)

    # Chiếu PCA 2D trên tập mẫu gọn (query + Top-K + tối đa 500 nền nếu tập quá lớn để giữ phản hồi tức thời)
    bg_indices = [i for i in range(n_samples) if i not in set(subset_indices)]
    if len(bg_indices) > 400:
        rng = np.random.default_rng(42)
        bg_indices = sorted(rng.choice(bg_indices, size=400, replace=False).tolist())
    pca_indices = [*subset_indices, *bg_indices]
    n_comp = min(2, X.shape[1], len(pca_indices))
    pca_df = pd.DataFrame()
    pca_evr = np.zeros(2)
    if n_comp >= 2:
        pca = PCA(n_components=2, random_state=42)
        pca.fit(X[pool["ref_mask"]])
        coords = pca.transform(X[pca_indices])
        pca_evr = pca.explained_variance_ratio_
        groups = ["Bản nhạc Truy vấn (Query)"] + ["Top Tương đồng"] * len(chosen) + ["Tập tham chiếu khác"] * len(bg_indices)
        pca_df = pd.DataFrame(
            {
                "PC1": coords[:, 0],
                "PC2": coords[:, 1],
                "Vai trò": groups,
                "track_id": [str(df.iloc[i]["track_id"]) for i in pca_indices],
            }
        )

    # Radar chuẩn hóa MinMax 0..1 trên query + Top 2 để so sánh profile trực quan
    radar_feats = feat_cols[: min(8, len(feat_cols))]
    f_indices = [feat_cols.index(f) for f in radar_feats]
    f_sub = X[:, f_indices]
    f_min = np.min(f_sub, axis=0)
    f_span = np.where((np.max(f_sub, axis=0) - f_min) > 1e-12, np.max(f_sub, axis=0) - f_min, 1.0)
    radar_rows = []
    for role_lbl, r_idx in zip(["Query", "Hạng #1", "Hạng #2"], [q_idx, *chosen[:2]]):
        norm_vals = (X[r_idx, f_indices] - f_min) / f_span
        radar_rows.append({"label": f"{role_lbl}: {df.iloc[r_idx]['track_id']}", "features": radar_feats, "values": norm_vals.tolist()})

    return {
        "valid": True,
        "query_track_id": str(query_track_id),
        "metric": metric,
        "top_k": len(chosen),
        "warnings": warnings,
        "results_df": results_df,
        "heatmap_df": heatmap_df,
        "pca_df": pca_df,
        "pca_evr": pca_evr,
        "radar_series": radar_rows,
        "dropped_constant_features": pool["dropped_constant_features"],
        "duplicates_removed": pool["duplicates_removed"],
        "fit_scope_note": pool["fit_scope_note"],
    }
