"""Trang 15: Linear Regression Analysis — Phân tích Hồi quy Tuyến tính Đơn biến (y = ax + b)."""

from __future__ import annotations

import html

import pandas as pd
import streamlit as st

from dashboard.components.charts import render_plotly_chart
from dashboard.components.metrics import render_kpi_card
from dashboard.components.page_helpers import init_page
from dashboard.components.status import render_provenance_summary, render_scientific_metrics, render_synthetic_warning_banner, render_user_error
from src.i18n.regression_i18n import REGRESSION_TEXT
from src.i18n.vi import get_ui_status_meta
from src.services.analytics_service import build_csv_export_bytes
from src.services.linear_regression_service import (
    apply_regression_filters,
    list_regression_datasets,
    load_regression_dataset,
)
from src.statistical_analysis.linear_regression import (
    format_number_adaptive,
    predict_linear_value,
    run_simple_linear_regression,
)
from src.visualization.plotly_charts import (
    linear_regression_residual_plots,
    linear_regression_scatter_plot,
)

lang = st.session_state.get("lr_lang", "vi")
if lang not in REGRESSION_TEXT:
    lang = "vi"
t = REGRESSION_TEXT[lang]

init_page(t["page_title"], t["hero_title"], t["hero_sub"])

top_left, top_right = st.columns([3, 1.3])
with top_left:
    st.info(t["scope_banner"], icon="📐")
with top_right:
    selected_lang = st.radio(
        t["lang_label"],
        options=["vi", "en"],
        format_func=lambda code: "Tiếng Việt (VI)" if code == "vi" else "English (EN)",
        horizontal=True,
        key="lr_lang",
    )
    if selected_lang != lang:
        t = REGRESSION_TEXT[selected_lang]
        lang = selected_lang

with st.expander("💡 " + ("Ghi chú tên biến gợi ý & tách biệt Spotify" if lang == "vi" else "Suggested Pairs & Zero-Spotify Policy"), expanded=False):
    st.markdown(t["spotify_note"])

# --- 1. Dataset Selection & Filters ---
st.markdown(f"### {t['sec_dataset']}")
datasets = list_regression_datasets()
ds_keys = [d["key"] for d in datasets]
ds_map = {d["key"]: d for d in datasets}

sel_ds_key = st.selectbox(
    t["dataset_label"],
    options=ds_keys,
    index=0,
    format_func=lambda k: ds_map[k]["label_vi"] if lang == "vi" else ds_map[k]["label_en"],
    key="lr_dataset_key",
)

bundle = load_regression_dataset(sel_ds_key)
prov = bundle["provenance"]
if prov["is_synthetic"]:
    render_synthetic_warning_banner()
elif prov["is_metadata_only"]:
    st.warning(t["metadata_warning"], icon="ℹ️")

st.caption(prov["provenance_note_vi"] if lang == "vi" else prov["provenance_note_en"])

f1, f2, f3 = st.columns(3)
with f1:
    split_choices = [t["all_opt"]] + bundle["split_options"]
    sel_split = st.selectbox(t["split_label"], split_choices, index=0, key="lr_split_filter")
    split_arg = "ALL" if sel_split == t["all_opt"] else sel_split
with f2:
    cat_col = bundle["category_col"]
    if cat_col and bundle["category_options"]:
        cat_choices = [t["all_opt"]] + bundle["category_options"]
        sel_cat = st.selectbox(f"{t['category_label']} (`{cat_col}`)", cat_choices, index=0, key="lr_cat_filter")
        cat_arg = "ALL" if sel_cat == t["all_opt"] else sel_cat
    else:
        sel_cat = t["all_opt"]
        cat_arg = "ALL"
        st.selectbox(t["category_label"], [t["all_opt"]], index=0, disabled=True, key="lr_cat_disabled")
with f3:
    eval_mode = st.radio(
        t["eval_mode_label"],
        options=["exploratory", "train_test"],
        format_func=lambda m: t["eval_exploratory"] if m == "exploratory" else t["eval_train_test"],
        key="lr_eval_mode",
    )

filtered_df = apply_regression_filters(
    bundle["df"],
    split_val=split_arg,
    category_col=cat_col,
    category_val=cat_arg,
)
numeric_cols = bundle["numeric_columns"]

if len(numeric_cols) < 2:
    st.warning(t["insufficient_numeric"], icon="⚠️")
    st.stop()

# Preset & Variable Selectors
suggestions = bundle["suggested_pairs"]
preset_labels = {
    "__custom__": t["preset_custom"],
}
preset_pairs: dict[str, tuple[str, str]] = {}
for idx, s in enumerate(suggestions):
    p_key = f"preset_{idx}_{s['x_col']}_{s['y_col']}"
    preset_labels[p_key] = s["label_vi"] if lang == "vi" else s["label_en"]
    preset_pairs[p_key] = (s["x_col"], s["y_col"])

sel_preset = st.selectbox(
    t["preset_label"],
    options=list(preset_labels.keys()),
    index=1 if len(preset_labels) > 1 else 0,
    format_func=lambda k: preset_labels[k],
    key=f"lr_preset_{sel_ds_key}",
)

default_x, default_y = preset_pairs.get(sel_preset, (numeric_cols[0], numeric_cols[min(1, len(numeric_cols) - 1)]))
sync_state_key = f"lr_last_preset_{sel_ds_key}"
x_widget_key = f"lr_x_{sel_ds_key}"
y_widget_key = f"lr_y_{sel_ds_key}"
if st.session_state.get(sync_state_key) != sel_preset:
    st.session_state[sync_state_key] = sel_preset
    if sel_preset != "__custom__" and sel_preset in preset_pairs:
        st.session_state[x_widget_key] = default_x
        st.session_state[y_widget_key] = default_y

if x_widget_key not in st.session_state or st.session_state[x_widget_key] not in numeric_cols:
    st.session_state[x_widget_key] = default_x

col_x, col_y = st.columns(2)
with col_x:
    x_col = st.selectbox(t["x_label"], options=numeric_cols, key=x_widget_key)
with col_y:
    y_options = [c for c in numeric_cols if c != x_col]
    if y_widget_key not in st.session_state or st.session_state[y_widget_key] not in y_options:
        st.session_state[y_widget_key] = default_y if default_y in y_options else y_options[0]
    y_col = st.selectbox(t["y_label"], options=y_options, key=y_widget_key)

opt1, opt2 = st.columns([2, 1])
with opt1:
    dedup_exact = st.checkbox(t["dedup_label"], value=False, key="lr_dedup_exact")
with opt2:
    test_size = (
        st.slider(t["test_size_label"], min_value=0.10, max_value=0.40, value=0.20, step=0.05, key="lr_test_size")
        if eval_mode == "train_test"
        else 0.20
    )

context_cols = [c for c in ["track_id", "track_title", "primary_label", "split"] if c in filtered_df.columns]

try:
    reg = run_simple_linear_regression(
        filtered_df,
        x_col=x_col,
        y_col=y_col,
        evaluation_mode=eval_mode,
        test_size=test_size,
        random_state=42,
        deduplicate_exact_pairs=dedup_exact,
        context_cols=context_cols,
    )
except ValueError as exc:
    render_user_error(
        t["error_prefix"],
        "Tổ hợp dữ liệu hoặc hai biến X/Y đã chọn hiện chưa thỏa điều kiện khớp mô hình tuyến tính (ví dụ: cỡ mẫu quá nhỏ hoặc biến X có độ biến thiên bằng 0).",
        exc=exc,
        recovery_steps=[
            "Chọn cặp biến khác hoặc nới lỏng bộ lọc Tập chia / Thể loại",
            "Kiểm tra bảng làm sạch dữ liệu nếu vừa bật tùy chọn khử trùng lặp",
        ],
        lang=lang,
        context_tag="linear_regression_15",
        use_alert_box=False,
    )
    st.stop()

# --- 2. Equation & Evaluation Metrics ---
st.markdown(f"### {t['sec_equation']}")
if eval_mode == "train_test":
    st.success(t["mode_badge_tt"], icon="🧪")
else:
    st.info(t["mode_badge_exp"], icon="🔍")

eq_safe = html.escape(reg["equation"])
eq_caption_safe = html.escape(t["eq_caption"])
st.markdown(
    f"""
    <div class="ms-hero" style="margin-top:0.4rem; margin-bottom:0.9rem;">
        <div style="font-size:0.85rem; color:#94A3B8; margin-bottom:0.25rem;">{eq_caption_safe}</div>
        <div style="font-size:1.45rem; font-weight:700; color:#22D3EE; font-family:ui-monospace, monospace;">{eq_safe}</div>
        <div style="font-size:0.82rem; color:#CBD5E1; margin-top:0.35rem;">
            a (Slope) = <code>{format_number_adaptive(reg['slope'])}</code> &nbsp;|&nbsp;
            b (Intercept) = <code>{format_number_adaptive(reg['intercept'])}</code> &nbsp;|&nbsp;
            X = <code>{html.escape(x_col)}</code> &nbsp;→&nbsp; Y = <code>{html.escape(y_col)}</code>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

k1, k2, k3, k4 = st.columns(4)
r_assoc = reg["pearson_r"]
r_str = f"{r_assoc:.4f}" if r_assoc is not None else "N/A"
render_kpi_card(k1, t["kpi_r2_lbl"], f"{reg['r2']:.4f}", t["kpi_r2_sub"])
render_kpi_card(k2, t["kpi_mae_lbl"], format_number_adaptive(reg["mae"]), t["kpi_mae_sub"])
render_kpi_card(
    k3,
    t["kpi_rmse_lbl"],
    format_number_adaptive(reg["rmse"]),
    t["kpi_rmse_sub"].format(mse=format_number_adaptive(reg["mse"])),
)
render_kpi_card(
    k4,
    t["kpi_n_lbl"],
    f"{reg['n_observations']:,}",
    t["kpi_n_sub"].format(fit_n=reg["fit_n"], eval_n=reg["eval_n"], r_str=r_str),
)

if eval_mode == "train_test" and reg["test_metrics"] is not None:
    tr = reg["train_metrics"]
    te = reg["test_metrics"]
    comp_df = pd.DataFrame(
        [
            {
                "Partition": "Train (Fit only)" if lang == "en" else "Tập Train (Chỉ khớp hệ số)",
                "n": tr["n"],
                "R²": round(tr["r2"], 6),
                "MAE": round(tr["mae"], 6),
                "MSE": round(tr["mse"], 6),
                "RMSE": round(tr["rmse"], 6),
            },
            {
                "Partition": "Test (Held-out Evaluation)" if lang == "en" else "Tập Test (Đánh giá độc lập)",
                "n": te["n"],
                "R²": round(te["r2"], 6),
                "MAE": round(te["mae"], 6),
                "MSE": round(te["mse"], 6),
                "RMSE": round(te["rmse"], 6),
            },
        ]
    )
    st.dataframe(comp_df, width="stretch", hide_index=True)

dq = reg["data_quality"]
with st.expander(f"🧹 {t['sec_cleaning']}", expanded=False):
    dq_rows = [
        {
            "Hạng mục" if lang == "vi" else "Check Item": str(k).replace("_", " ").title(),
            "Giá trị" if lang == "vi" else "Value": str(v),
        }
        for k, v in dq.items()
    ]
    render_scientific_metrics("", dq_rows)

# --- 3. Interactive Scatter Plot & Regression Line (reads current prediction input if entered) ---
x_default_pred = float((reg["x_min_fit"] + reg["x_max_fit"]) / 2.0)
pred_widget_key = f"lr_pred_x_{sel_ds_key}_{x_col}"
cur_x_pred = float(st.session_state.get(pred_widget_key, x_default_pred))
pred_overlay = predict_linear_value(
    reg["slope"],
    reg["intercept"],
    cur_x_pred,
    x_min=reg["x_min_fit"],
    x_max=reg["x_max_fit"],
)

st.markdown(f"### {t['sec_scatter']}")
unit_map = bundle["unit_map"]
x_unit = unit_map.get(x_col, "")
y_unit = unit_map.get(y_col, "")
scatter_title = (
    f"Hồi quy Tuyến tính: {x_col} → {y_col}" if lang == "vi" else f"Linear Regression: {x_col} → {y_col}"
)
st_lbl_cap = get_ui_status_meta(str(prov["data_status"]), lang)["label"]
src_caption = f"{prov['source_dataset']} ({st_lbl_cap}) | n={reg['n_observations']:,}"

fig_main = linear_regression_scatter_plot(
    reg["observations_df"],
    x_col=x_col,
    y_col=y_col,
    slope=reg["slope"],
    intercept=reg["intercept"],
    equation=reg["equation"],
    r2=reg["r2"],
    x_unit=x_unit,
    y_unit=y_unit,
    caption=src_caption,
    title=scatter_title,
    predicted_point=(pred_overlay["x_input"], pred_overlay["y_predicted"], pred_overlay["is_extrapolated"]),
    lang=lang,
)
render_plotly_chart(fig_main, key="lr_main_scatter")

# --- 4. Residual Analysis ---
st.markdown(f"### {t['sec_residuals']}")
r1, r2, r3 = st.columns(3)
render_kpi_card(r1, t["res_mean_lbl"], f"{reg['residual_mean']:.4e}", "OLS mean ≈ 0 on fit split")
render_kpi_card(r2, t["res_std_lbl"], format_number_adaptive(reg["residual_std"]), y_col)
render_kpi_card(r3, t["res_max_lbl"], format_number_adaptive(reg["eval_max_abs_residual"]), "Outliers preserved")

fig_res_scat, fig_res_hist = linear_regression_residual_plots(
    reg["observations_df"],
    reg["residual_mean"],
    y_col=y_col,
    caption=src_caption,
    lang=lang,
)
rc1, rc2 = st.columns(2)
with rc1:
    render_plotly_chart(fig_res_scat, key="lr_residual_scatter")
with rc2:
    render_plotly_chart(fig_res_hist, key="lr_residual_hist")
st.info(t["res_note"], icon="📊")

# --- 5. Prediction Panel ---
st.markdown(f"### {t['sec_predict']}")
x_pred_in = st.number_input(
    t["predict_x_label"],
    value=x_default_pred,
    format="%.4f",
    key=pred_widget_key,
)
pred_res = predict_linear_value(
    reg["slope"],
    reg["intercept"],
    x_pred_in,
    x_min=reg["x_min_fit"],
    x_max=reg["x_max_fit"],
)

p1, p2, p3, p4 = st.columns(4)
render_kpi_card(p1, "Input X", format_number_adaptive(pred_res["x_input"]), x_col)
render_kpi_card(p2, t["pred_y_lbl"], format_number_adaptive(pred_res["y_predicted"]), y_col)
render_kpi_card(
    p3,
    t["pred_bounds_lbl"],
    f"[{format_number_adaptive(pred_res['observed_x_min'])}, {format_number_adaptive(pred_res['observed_x_max'])}]",
    f"fit n = {reg['fit_n']:,}",
)
render_kpi_card(
    p4,
    t["pred_status_lbl"],
    t["pred_extrap"] if pred_res["is_extrapolated"] else t["pred_in_range"],
    reg["equation"],
)

if pred_res["is_extrapolated"]:
    st.warning(
        t["pred_extrap_warn"].format(
            x=format_number_adaptive(pred_res["x_input"]),
            lo=format_number_adaptive(pred_res["observed_x_min"]),
            hi=format_number_adaptive(pred_res["observed_x_max"]),
        ),
        icon="⚠️",
    )
st.caption(t["pred_interval_note"])

# --- 6. Methodology, Interpretation & Provenance + Memory-Safe Export ---
st.markdown(f"### {t['sec_method']}")
st.markdown(t["method_body"])
lr_prov = {
    "dataset_key": prov["key"],
    "source_dataset": prov["source_dataset"],
    "data_status": prov["data_status"],
    "is_synthetic": prov["is_synthetic"],
    "is_metadata_only": prov["is_metadata_only"],
    "evaluation_mode": reg["evaluation_mode"],
    "random_state": reg["random_state"],
    "x_col": x_col,
    "y_col": y_col,
    "fit_n": reg["fit_n"],
    "eval_n": reg["eval_n"],
    "pearson_r": reg["pearson_r"],
    "pearson_p": reg["pearson_p"],
}
render_provenance_summary(
    "Hồ sơ Nguồn gốc & Tham số Tái lập" if lang == "vi" else "Provenance & Reproducibility Summary",
    lr_prov,
    lang=lang,
    download_filename=f"linear_regression_{sel_ds_key}_{x_col}_to_{y_col}_provenance.json",
    download_key="lr15_prov_dl",
)

export_prefix = "synthetic_" if prov["is_synthetic"] else ""
csv_bytes, _ = build_csv_export_bytes(
    reg["observations_df"],
    export_stem=f"{export_prefix}linear_regression_{x_col}_to_{y_col}",
    data_status=prov["data_status"],
    source_dataset=prov["source_dataset"],
)
st.download_button(
    t["export_btn"],
    data=csv_bytes,
    file_name=f"{export_prefix}linear_regression_{x_col}_to_{y_col}.csv",
    mime="text/csv",
    key="lr_download_csv",
)
