import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import io
import re
from pathlib import Path
'''
每日总量不需要，按照年龄结构
PLT和RBC按照年龄结构
'''
st.set_page_config(
    page_title="dbCBC | Cell Fraction Analysis",
    page_icon="🧫",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------
# 语言切换
# -----------------------------
with st.sidebar:
    lang_choice = st.radio("Language / 语言 / 言語", ["English", "简体中文", "日本語"], index=0)
lang = {"English": "en", "简体中文": "zh", "日本語": "ja"}[lang_choice]

try:
    _st_ver = tuple(int(x) for x in st.__version__.split(".")[:2])
except Exception:
    _st_ver = (0, 0)
SUPPORTS_ON_SELECT = _st_ver >= (1, 35)
SUPPORTS_CONTAINER_KEY = _st_ver >= (1, 39)

# -----------------------------
# 原始数据
# -----------------------------
DATES = ["2026-11-17", "2026-11-24", "2026-11-25", "2026-11-27",
         "2026-11-28", "2026-11-29", "2026-11-30"]
LAYERS = ["Plasma 1", "Plasma 2", "Buffycoat 1", "Buffycoat 2",
          "Buffycoat 3", "Buffycoat 4", "RBC 1", "RBC 2"]
VOLUMES = {
    "Plasma 1": 500, "Plasma 2": 500,
    "Buffycoat 1": 50, "Buffycoat 2": 50,
    "Buffycoat 3": 50, "Buffycoat 4": 50,
    "RBC 1": 400, "RBC 2": 400
}

DATA = {
    "PLT concentration": [
        [30, 44, 102, 1057, 318, 86, 19, 8],
        [7, 12, 94, 1025, 464, 221, 27, 11],
        [11, 32, 78, 974, 508, 311, 14, 7],
        [5, 18, 82, 876, 532, 269, 28, 13],
        [14, 33, 80, 902, 479, 253, 22, 8],
        [8, 37, 66, 889, 611, 218, 15, 4],
        [20, 35, 85, 857, 361, 168, 37, 4],
    ],
    "PLT fraction (%)": [
        [11.91, 17.47, 4.05, 41.96, 12.62, 3.41, 6.03, 2.54],
        [3.05, 5.22, 4.09, 44.60, 20.19, 9.62, 9.40, 3.83],
        [4.46, 12.96, 3.16, 39.45, 20.58, 12.60, 4.54, 2.27],
        [2.16, 7.77, 3.54, 37.81, 22.96, 11.61, 9.67, 4.49],
        [5.78, 13.61, 3.30, 37.21, 19.76, 10.44, 7.26, 2.64],
        [3.35, 15.51, 2.77, 37.26, 25.61, 9.14, 5.03, 1.34],
        [8.51, 14.90, 3.62, 36.48, 15.37, 7.15, 12.60, 1.36],
    ],
    "RBC concentration": [
        [0.02, 0.04, 0.14, 2.72, 4.74, 6.17, 9.61, 9.86],
        [0.02, 0.02, 0.80, 1.36, 3.18, 7.44, 9.84, 10.39],
        [0.02, 0.01, 0.20, 3.25, 6.53, 8.30, 9.67, 10.12],
        [0.02, 0.04, 0.22, 2.12, 5.66, 7.98, 9.56, 10.09],
        [0.04, 0.02, 0.15, 3.56, 5.95, 6.98, 9.87, 10.13],
        [0.02, 0.02, 0.27, 4.64, 6.95, 8.56, 9.89, 10.07],
        [0.01, 0.01, 0.20, 4.66, 6.58, 8.67, 9.93, 10.25],
    ],
    "RBC fraction (%)": [
        [0.12, 0.24, 0.08, 1.60, 2.79, 3.63, 45.19, 46.36],
        [0.11, 0.11, 0.46, 0.78, 1.82, 4.25, 44.98, 47.49],
        [0.11, 0.06, 0.11, 1.84, 3.69, 4.69, 43.73, 45.77],
        [0.12, 0.23, 0.13, 1.22, 3.26, 4.59, 44.01, 46.45],
        [0.23, 0.11, 0.08, 2.01, 3.36, 3.94, 44.55, 45.72],
        [0.11, 0.11, 0.15, 2.57, 3.85, 4.74, 43.83, 44.63],
        [0.06, 0.06, 0.11, 2.56, 3.62, 4.77, 43.71, 45.12],
    ],
    "WBC concentration": [
        [0, 0, 0, 73.97, 115.90, 45.21, 0.58, 0.02],
        [0, 0, 0.20, 37.88, 107.53, 28.84, 4.36, 0.86],
        [0, 0, 0.24, 40.46, 97.62, 29.74, 5.45, 1.26],
        [0, 0, 0.20, 48.64, 88.59, 32.58, 7.36, 1.25],
        [0, 0, 0.45, 61.12, 79.65, 25.69, 5.38, 1.14],
        [0, 0, 1.90, 88.55, 69.28, 29.28, 1.23, 0.24],
        [0, 0, 0.34, 53.67, 90.15, 26.20, 4.08, 0.25],
    ],
    "WBC fraction (%)": [
        [0, 0, 0, 30.84, 48.32, 18.85, 1.93, 0.07],
        [0, 0, 0.09, 17.52, 49.73, 13.34, 16.13, 3.18],
        [0, 0, 0.11, 18.25, 44.02, 13.41, 19.66, 4.55],
        [0, 0, 0.08, 20.36, 37.08, 13.64, 24.65, 4.19],
        [0, 0, 0.21, 27.90, 36.36, 11.73, 19.65, 4.16],
        [0, 0, 0.95, 44.11, 34.51, 14.58, 4.90, 0.96],
        [0, 0, 0.17, 26.18, 43.98, 12.78, 15.92, 0.98],
    ],
}

DAILY_TOTALS = {
    "PLT": [125950, 114900, 123450, 115850, 121200, 119300, 117450],
    "RBC": [8506.5, 8751, 8845, 8689, 8862, 8751, 9087.5],
    "WBC": [11994, 10810.5, 11087, 11944.5, 10953.5, 10810.5, 10250],
}

UNITS = {
    "PLT concentration": "×10³/μL",
    "PLT fraction (%)": "%",
    "RBC concentration": "×10⁶/μL",
    "RBC fraction (%)": "%",
    "WBC concentration": "×10³/μL",
    "WBC fraction (%)": "%",
}

# -----------------------------
# 样本信息、稀有细胞与其他发现
# -----------------------------
SAMPLE_INFO = {
    "sample_id": "WZQ",
    "age": "63",
    "sex_key": "male",
    "hct": "40%",
    "received_datetime": "2026-11-17 10:10",
}

RARE_CELL_DATA = {
    "PLAs": [
        [0, 0, 0, 1, 0, 0, 0, 0],
        [0, 0, 0, 3, 0, 0, 0, 0],
        [0, 0, 0, 2, 0, 0, 0, 0],
        [0, 0, 0, 0, 2, 0, 0, 0],
        [0, 0, 0, 5, 0, 0, 0, 0],
        [0, 0, 0, 4, 0, 0, 0, 0],
        [0, 0, 0, 3, 0, 0, 0, 0],
    ],
    "Microemboli": [
        [0, 0, 0, 4, 0, 0, 0, 0],
        [0, 0, 0, 0, 4, 0, 0, 0],
        [0, 0, 0, 3, 1, 0, 0, 0],
        [0, 0, 0, 4, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 1, 0, 0, 0, 0],
        [0, 0, 0, 1, 0, 0, 0, 0],
    ],
    "CTC/CTM": [[0] * 8 for _ in DATES],
}

OTHER_DATA = {
    "PLT Aggregates": [
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 1, 0, 0, 0, 0, 0],
        [0, 0, 1, 1, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0],
    ]
}

# -----------------------------
# 实验图像
# -----------------------------
IMAGE_ROOT = Path(__file__).resolve().parent / "images"
_IMG_EXTS = {".jpg", ".jpeg", ".png", ".webp"}

ALL_DATES = "__ALL_DATES__"
ALL_LAYERS = "__ALL_LAYERS__"

RARE_TYPE_TOKEN = {
    "PLAs": "PLAs",
    "Microemboli": "Microemboli",
    "CTC/CTM": "CTC_CTM",
    "PLT Aggregates": "PLT_Aggregates",
}
_TOKEN_TO_RARE = {v: k for k, v in RARE_TYPE_TOKEN.items()}


def _layer_slug(layer: str) -> str:
    return layer.replace(" ", "_")


def _natkey(p):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", p.stem)]


def show_image(path, caption=None):
    try:
        st.image(str(path), caption=caption, use_container_width=True)
    except TypeError:
        st.image(str(path), caption=caption, use_column_width=True)


def vbox(height: int, **kwargs):
    try:
        return st.container(height=height, **kwargs)
    except TypeError:
        return st.container()


def overview_box(key: str):
    """无高度约束的概览容器，通过 CSS min-height 对齐；不会产生滚动条。"""
    if SUPPORTS_CONTAINER_KEY:
        try:
            return st.container(key=key)
        except TypeError:
            pass
    return st.container()


def scan_images():
    tubes, rare_imgs = {}, {}
    if not IMAGE_ROOT.is_dir():
        return tubes, rare_imgs

    for p in sorted(IMAGE_ROOT.rglob("*"), key=_natkey):
        if not p.is_file() or p.suffix.lower() not in _IMG_EXTS:
            continue
        parts = p.stem.split("__")
        head = parts[0]

        if head == "tube" and len(parts) >= 2:
            tubes.setdefault(parts[1], []).append(p)
        elif head == "rare" and len(parts) >= 4:
            type_token, date, layer = parts[1], parts[2], parts[3]
            rare_type = _TOKEN_TO_RARE.get(type_token)
            if rare_type is None:
                continue
            rare_imgs.setdefault((rare_type, date, layer), []).append(p)

    return tubes, rare_imgs


def get_selected_points(sel):
    if not sel:
        return []
    try:
        return list(sel.selection.points)
    except AttributeError:
        pass
    try:
        return list(sel["selection"]["points"])
    except (KeyError, TypeError):
        pass
    return []


def _pt_attr(pt, name):
    if isinstance(pt, dict):
        return pt.get(name)
    return getattr(pt, name, None)


def parse_heat_point(pt):
    x_val = _pt_attr(pt, "x")
    y_val = _pt_attr(pt, "y")
    if not x_val or not y_val:
        return None
    full_date = next((d for d in DATES if d[5:] == y_val), None)
    if full_date and x_val in LAYERS:
        return (full_date, x_val)
    return None


def selectable_plotly(fig, key, **kwargs):
    if SUPPORTS_ON_SELECT:
        try:
            return st.plotly_chart(
                fig, on_select="rerun", selection_mode="points",
                key=key, **kwargs
            )
        except TypeError:
            pass
    st.plotly_chart(fig, key=key, **kwargs)
    return None


def add_click_targets(fig, x_categories, y_categories, size=30):
    xs, ys = [], []
    for y in y_categories:
        for x in x_categories:
            xs.append(x)
            ys.append(y)
    fig.add_trace(go.Scatter(
        x=xs, y=ys,
        mode="markers",
        marker=dict(size=size, color="rgba(0,0,0,0.01)", line=dict(width=0)),
        showlegend=False,
        hoverinfo="skip",
        name="__hit__",
    ))


def _type_img_count(rare_type: str) -> int:
    return sum(len(v) for (tt, _d, _l), v in rare_imgs.items() if tt == rare_type)


def _date_img_count(rare_type: str, date: str) -> int:
    return sum(len(v) for (tt, dd, _l), v in rare_imgs.items() if tt == rare_type and dd == date)


def _layer_img_count(rare_type: str, date: str, layer: str) -> int:
    return len(rare_imgs.get((rare_type, date, _layer_slug(layer)), []))


def _make_date_label(rare_type, data_matrix):
    def _fmt(d):
        if d == ALL_DATES:
            n = sum(_date_img_count(rare_type, dd) for dd in DATES)
            cell = int(np.nansum(data_matrix))
            return (f"全部日期 ✓{n}图 · 细胞{cell}"
                    if n > 0 else f"全部日期 ⚠️无图 · 细胞{cell}")
        di = DATES.index(d)
        n = _date_img_count(rare_type, d)
        cell = int(np.nansum(data_matrix[di]))
        return (f"{d[5:]} ✓{n}图 · 细胞{cell}"
                if n > 0 else f"{d[5:]} ⚠️无图 · 细胞{cell}")
    return _fmt


def _make_layer_label(rare_type, data_matrix, current_date):
    def _fmt(l):
        if l == ALL_LAYERS:
            if current_date == ALL_DATES:
                n = _type_img_count(rare_type)
                cell = int(np.nansum(data_matrix))
            else:
                di = DATES.index(current_date)
                n = _date_img_count(rare_type, current_date)
                cell = int(np.nansum(data_matrix[di]))
            return (f"全部分层 ✓{n}图 · 细胞{cell}"
                    if n > 0 else f"全部分层 ⚠️无图 · 细胞{cell}")
        li = LAYERS.index(l)
        if current_date == ALL_DATES:
            n = sum(len(v) for (tt, _d, ll), v in rare_imgs.items()
                    if tt == rare_type and ll == _layer_slug(l))
            cell = int(sum(data_matrix[di][li] for di in range(len(DATES))))
        else:
            di = DATES.index(current_date)
            n = _layer_img_count(rare_type, current_date, l)
            cell = int(data_matrix[di][li])
        return (f"{l} ✓{n}图 · 细胞{cell}"
                if n > 0 else f"{l} ⚠️无图 · 细胞{cell}")
    return _fmt


def render_filtered_gallery(type_name, data_matrix, date_sel, layer_sel):
    dates_to_show = DATES if date_sel == ALL_DATES else [date_sel]
    layers_to_show = LAYERS if layer_sel == ALL_LAYERS else [layer_sel]

    groups = []
    for d in dates_to_show:
        di = DATES.index(d)
        for l in layers_to_show:
            li = LAYERS.index(l)
            cell = int(data_matrix[di][li])
            imgs = rare_imgs.get((type_name, d, _layer_slug(l)), [])
            if imgs or cell > 0:
                groups.append((d, l, cell, imgs))

    n_total = sum(len(imgs) for _, _, _, imgs in groups)
    st.caption(t["gallery_summary"].format(groups=len(groups), images=n_total))

    if not groups:
        st.info(t["no_options_available"])
        return

    for d, l, cell, imgs in groups:
        st.markdown(
            f"**{d[5:]} · {l}** · {type_name} "
            f"<span style='color:#66758A;font-size:.85rem;'>"
            f"{t['count_short']} {cell}</span>",
            unsafe_allow_html=True,
        )
        if not imgs:
            if cell > 0:
                st.warning(t["no_image_for"].format(
                    type=type_name, date=d[5:], layer=l
                ) + f"（细胞计数 = {cell}，疑似缺图）")
        else:
            if cell > 0 and len(imgs) != cell:
                st.caption(img_t["mismatch"].format(n=len(imgs), c=cell))
            n_cols = min(2, len(imgs))
            for i in range(0, len(imgs), n_cols):
                row_cols = st.columns(n_cols)
                for col, img in zip(row_cols, imgs[i:i + n_cols]):
                    with col:
                        show_image(img, caption=img.stem)
        st.markdown("---")


# -----------------------------
# 界面文字
# -----------------------------
T = {
    "en": {
        "title": "🧫 dbCBC",
        "subtitle": "Seven-day experimental overview · Eight centrifugation fractions · Donor ID: WZQ",
        "intro": "This dashboard presents the complete **dbCBC** dataset first. Use the interactive controls below to compare selected cell parameters, fractions, and dates.",
        "kpi_note": '',
        "kpi_plt": "PLT total · 30 Nov (×10³)",
        "kpi_rbc": "RBC total · 30 Nov (×10⁶)",
        "kpi_wbc": "WBC total · 30 Nov (×10³)",
        "kpi_plt_dyn": "PLT total · {date} (×10³)",
        "kpi_rbc_dyn": "RBC total · {date} (×10⁶)",
        "kpi_wbc_dyn": "WBC total · {date} (×10³)",
        "kpi_day": "Experiment day",
        "kpi_day_val": "7 / 7",
        "kpi_day_help": "Experiment index for the selected date.",
        "sec1": "1. Complete data overview",
        "sec1_cap": "Each heatmap shows all seven dates × eight fractions. Hover over a cell to inspect its value.",
        "routine_title": "Routine cell analysis",
        "heat_plt_conc": "PLT concentration (×10³/μL)",
        "heat_plt_frac": "PLT fraction of total (%)",
        "heat_rbc_conc": "RBC concentration (×10⁶/μL)",
        "heat_rbc_frac": "RBC fraction of total (%)",
        "heat_wbc_conc": "WBC concentration (×10³/μL)",
        "heat_wbc_frac": "WBC fraction of total (%)",
        "daily": "Daily total cell counts",
        "daily_cap": "PLT / RBC / WBC daily totals are transcribed from the source reports.",
        "tot_plt": "PLT daily total (×10³)",
        "tot_rbc": "RBC daily total (×10⁶)",
        "tot_wbc": "WBC daily total (×10³)",
        "sec2": "2. Interactive comparison",
        "sec2_cap": "All data are shown above by default. Change the controls below to focus on the comparison you want.",
        "param": "Cell parameter",
        "measure": "Measurement",
        "dates": "Dates",
        "layers": "Fractions / layers",
        "m_conc": "Concentration",
        "m_frac": "Fraction (%)",
        "m_amt": "Layer amount",
        "m_count": "Count",
        "measure_help": "Concentration = cells per μL of that layer. Fraction (%) = share of the day's total cells found in that layer. Layer amount = absolute cells in that layer = concentration × layer volume.",
        "sel_info": "Select at least one date and one fraction to display the comparison.",
        "sel_vals": "**Values in the current selection**",
        "sec3": "3. Automated insights",
        "sec3_cap": "These bullets are computed automatically from the data above. Treat them as starting points for interpretation, not clinical conclusions.",
        "i_process": "**RBC consistency (descriptive QC indicator)**: RBC daily-total CV is {cv:.1f}%, and RBC concentration in RBC 1/2 stays within {lo:.2f}–{hi:.2f} ×10⁶/μL. This describes the observed consistency of the RBC measurements; by itself, it does not establish that the entire collection, centrifugation or counting workflow was reliable.",
        "i_dist": "**{plain}**: {layer0} carries the largest share ({pct0:.1f}% on average over the 7 days), followed by {layer1} ({pct1:.1f}%).",
        "i_shift": "**PLT distribution shift**: Buffycoat 2's share of platelets fell from {bc2_0:.2f}% to {bc2_1:.2f}% (≈{delta:+.1f} pp), while Buffycoat 3 rose from {bc3_0:.2f}% to {bc3_1:.2f}%. This is the clearest distribution drift over the 7 days. It may reflect a change in platelet density or in aggregation state that moves the platelets downward during centrifugation.",
        "i_var": "**Day-to-day variability (CV of concentration, top 4)**: {items}. Measured on concentration so that differences in layer volume do not distort the comparison.",
        "i_var_item": "{c} in {l} (CV {v:.1f}%, {lo:.2f}–{hi:.2f})",
        "i_trend": "**PLT in Buffycoat 2** fell overall from {first:.0f} to {last:.0f} ×10³/μL (≈{slope:+.0f} per sampling session).{rebound} This kind of trend may reflect handling time or sample age and is worth checking.",
        "i_rebound": " It is not monotonic — it rebounded to {vals}.",
        "i_comp": "**Buffycoat 2 composition**: mean RBC {rbc:.2f} ×10⁶/μL vs WBC {wbc:.1f} ×10³/μL. The much higher RBC level suggests that red cells may be carried over into the buffycoat, so buffycoat purity could be affected by residual red-cell contamination.",
        "plain_plt": "Platelets",
        "plain_rbc": "Red blood cells",
        "plain_wbc": "White blood cells",
        "sec4": "4. Data table and export",
        "exp_all": "Show all seven days × eight fractions",
        "dl_all": "⬇ Download complete layer-level dataset (CSV)",
        "dl_cur": "⬇ Download current comparison (CSV)",
        "notes": "Data notes",
        "notes_body": (
            "- Layer volumes used: Plasma 1/2 = 500 μL each; Buffycoat 1–4 = 50 μL each; RBC 1/2 = 400 μL each.\n"
            "- Explicit `Not detected` entries are represented as zero.\n"
            "- ND / Not detected and all unspecified rare-cell or PLT Aggregate entries are recorded as 0.\n"
            "- **Layer amount** = concentration × layer volume, i.e. the absolute cell count in that layer (scaled ×10³ or ×10⁶ cells).\n"
            "- **Data closure**: daily totals equal the sum of (concentration × layer volume) across the eight layers, and each fraction (%) equals layer amount / daily total. There is no hidden or missing layer.\n"
            "- **Sampling interval**: the seven sampling points span 13 calendar days with unequal spacing (1–7 days). A trend slope computed against the session index therefore overestimates the true per-day rate."
        ),
        "footer": "dbCBC · Built with Python, Streamlit and Plotly",

        "grouping_mode": "Grouping mode",
        "grouping_individual": "Individual layers",
        "grouping_preset": "Preset major fractions",
        "grouping_custom": "Custom groups",
        "chart_type": "Chart type",
        "chart_grouped": "Grouped bars",
        "chart_stacked": "Stacked bars",
        "chart_pct": "100% stacked",
        "custom_group_caption": "Choose the layers included in each custom group. A layer may be included in more than one group.",
        "custom_group_a": "Custom group A",
        "custom_group_b": "Custom group B",
        "custom_group_c": "Custom group C",
        "chart_x_axis": "Experimental date",
        "legend_fraction": "Fraction",
        "legend_group": "Group",
        "chart_pct_warn": "For concentration data, 100% stacked bars show each category's share of the sum of displayed concentrations; this is a visual relative comparison, not a physical composition percentage.",
        "nav_title": "Navigation",

        "stat_report_title": "📋 Statistical summary report",
        "stat_report_cap": "Descriptive statistics are calculated from available observations only. Missing values are excluded, not converted to zero.",
        "stat_desc": "**Descriptive statistics**",
        "stat_mean_dist": "**Mean layer distribution (%)**",
        "stat_highest": "**Highest mean-share layer (descriptive enrichment indicator)**",

        "rare_param": "Rare cells & Others",
        "rare_type_label": "Rare cell / other parameter",
        "legend_rare_series": "Rare type · Fraction",
        "count_unit": "Count",
        "rare_caption": "Each color represents a rare-cell type · fraction combination. Only non-zero counts are shown, so empty fraction/date cells are omitted from the legend.",
        "rare_split_by_fraction": "Split by fraction (show each selected fraction separately)",

        "i_outlier": "**Notable outliers (worth checking against source records)**: Buffycoat 1 RBC concentration on 24 Nov = {bc1_rbc:.2f} ×10⁶/μL (≈{bc1_rbc_ratio:.0f}× the other days); Buffycoat 1 WBC concentration on 29 Nov = {bc1_wbc:.2f} ×10³/μL (≈{bc1_wbc_ratio:.0f}× the other days); Plasma 1 PLT fraction on the first day (17 Nov) = {p1_first:.2f}% (later days {p1_min:.2f}–{p1_max:.2f}%).",
        "i_wbc_trend": "**WBC daily total** trended downward overall from {first:,.0f} to {last:,.0f} ×10³ (≈{pct:+.1f}%), but the decline is not monotonic — it rebounded to {peak:,.0f} on {peak_date}.",
        "i_rare_coloc": "**Rare-cell co-localization**: {in_plt} of {total} PLAs / Microemboli / PLT-Aggregate events ({pct:.0f}%) fall in Buffycoat 2 and Buffycoat 3, the layers with the highest PLT concentration. This supports the view that the platelet-enriched layers are also the main site of aggregates and microemboli. 25 Nov is the only day on which all three event types appeared simultaneously.",
        "i_ctc_negative": "**CTC/CTM**: no circulating tumor cells or tumor microemboli were detected across all 7 dates × 8 fractions (total = 0). For this sample, this is a negative finding.",

        "sex_male": "Male",
        "sex_female": "Female",
        "click_hint": "Click a heatmap cell to jump to that date × fraction; you can also use the controls on the right.",
        "focus_type": "Rare-cell type",
        "focus_date": "Date",
        "focus_layer": "Fraction",
        "no_image_for": "No image for {type} · {date} · {layer}.",
        "click_version_warn": "Heatmap click needs Streamlit ≥ 1.35. Current version: {ver}. Use the controls on the right instead.",
        "count_short": "count",
        "condition_help": "**Image availability**: an option is considered to have an image when the recorded cell count > 0 and at least one image file exists. Options marked ⚠️ have no image on disk.",
        "no_options_available": "No image or cell-count record available for the current selection.",
        "gallery_summary": "{groups} groups · {images} images",
    },
    "ja": {
        "title": "🧫 dbCBC — 細胞分画解析ダッシュボード",
        "subtitle": "7日間の実験概要 · 8つの遠心分画 · ドナー ID: WZQ",
        "intro": "このダッシュボードでは、まず **dbCBC** のデータ全体を表示します。下の操作パネルで、細胞パラメータ・分画・日付を切り替えて比較できます。",
        "kpi_note": '',
        "kpi_plt": "PLT 総量 · 11/30 (×10³)",
        "kpi_rbc": "RBC 総量 · 11/30 (×10⁶)",
        "kpi_wbc": "WBC 総量 · 11/30 (×10³)",
        "kpi_plt_dyn": "PLT 総量 · {date} (×10³)",
        "kpi_rbc_dyn": "RBC 総量 · {date} (×10⁶)",
        "kpi_wbc_dyn": "WBC 総量 · {date} (×10³)",
        "kpi_day": "実験日",
        "kpi_day_val": "7 / 7",
        "kpi_day_help": "選択した日付の実験番号。",
        "sec1": "1. データ全体の概要",
        "sec1_cap": "各ヒートマップは 7 日 × 8 分画のすべてを表示します。セルにカーソルを合わせると値を確認できます。",
        "routine_title": "通常細胞分析",
        "heat_plt_conc": "PLT 濃度 (×10³/μL)",
        "heat_plt_frac": "PLT 割合 (%)",
        "heat_rbc_conc": "RBC 濃度 (×10⁶/μL)",
        "heat_rbc_frac": "RBC 割合 (%)",
        "heat_wbc_conc": "WBC 濃度 (×10³/μL)",
        "heat_wbc_frac": "WBC 割合 (%)",
        "daily": "1日あたりの総細胞数",
        "daily_cap": "PLT / RBC / WBC の日別総量は元レポートから転記しています。",
        "tot_plt": "PLT 1日総量 (×10³)",
        "tot_rbc": "RBC 1日総量 (×10⁶)",
        "tot_wbc": "WBC 1日総量 (×10³)",
        "sec2": "2. インタラクティブ比較",
        "sec2_cap": "初期状態では全データを表示しています。下の操作パネルで、見たい比較に絞り込んでください。",
        "param": "細胞パラメータ",
        "measure": "測定項目",
        "dates": "日付",
        "layers": "分画 / 層",
        "m_conc": "濃度",
        "m_frac": "割合 (%)",
        "m_amt": "層あたりの細胞数",
        "m_count": "カウント",
        "measure_help": "濃度 = その層の 1 μL あたりの細胞数。割合 (%) = その日の総細胞数のうち、その層に含まれる割合。層あたりの細胞数 = その層の絶対細胞数 = 濃度 × 層の体積。",
        "sel_info": "比較を表示するには、少なくとも 1 つの日付と 1 つの分画を選択してください。",
        "sel_vals": "**現在の選択範囲の値**",
        "sec3": "3. 自動分析",
        "sec3_cap": "以下の項目は上記データから自動計算されたものです。解釈の出発点として扱い、臨床的な結論とはしないでください。",
        "i_process": "**RBC の一貫性（記述的な QC 指標）**：RBC の日間総量 CV は {cv:.1f}% で、RBC 1/2 層の RBC 濃度は {lo:.2f}–{hi:.2f} ×10⁶/μL の範囲です。これは観測された RBC 測定値の一貫性を示すものであり、これだけで採血・遠心・計数工程全体の信頼性を証明するものではありません。",
        "i_dist": "**{plain}**：7日間の平均で {layer0} が最も多く（{pct0:.1f}%）、次いで {layer1}（{pct1:.1f}%）です。",
        "i_shift": "**PLT の分布シフト**：Buffycoat 2 の血小板割合は {bc2_0:.2f}% から {bc2_1:.2f}% へ低下（約 {delta:+.1f} ポイント）し、一方 Buffycoat 3 は {bc3_0:.2f}% から {bc3_1:.2f}% へ上昇しました。7日間で最も明確な分布のドリフトです。血小板の密度変化、または凝集状態の変化によって、遠心時に血小板が下の層へ移動した可能性があります。",
        "i_var": "**日間変動（濃度の CV、上位 4 件）**：{items}。層の体積差が比較を歪めないよう、濃度で計算しています。",
        "i_var_item": "{c}（{l}）CV {v:.1f}%、{lo:.2f}–{hi:.2f}",
        "i_trend": "**Buffycoat 2 の PLT** は全体として {first:.0f} から {last:.0f} ×10³/μL へ低下しました（1回の採血あたり約 {slope:+.0f}）。{rebound} このような傾向は、処理時間やサンプルの古さを反映している可能性があり、確認する価値があります。",
        "i_rebound": " 単調ではなく、{vals} で一旦戻っています。",
        "i_comp": "**Buffycoat 2 の組成**：RBC 平均 {rbc:.2f} ×10⁶/μL に対し WBC {wbc:.1f} ×10³/μL。RBC がはるかに高いことから、赤血球が Buffycoat に持ち込まれている可能性があり、Buffycoat の純度は残存する赤血球の混入によって影響を受けている可能性があります。",
        "plain_plt": "血小板",
        "plain_rbc": "赤血球",
        "plain_wbc": "白血球",
        "sec4": "4. データ表とエクスポート",
        "exp_all": "7 日 × 8 分画のすべてを表示",
        "dl_all": "⬇ 層ごとのデータセット全体をダウンロード (CSV)",
        "dl_cur": "⬇ 現在の比較をダウンロード (CSV)",
        "notes": "データの注意点",
        "notes_body": (
            "- 使用した層の体積：Plasma 1/2 = 各 500 μL、Buffycoat 1–4 = 各 50 μL、RBC 1/2 = 各 400 μL。\n"
            "- 明示的な `Not detected` は 0 として扱っています。\n"
            "- ND / Not detected および特に指定のない希少細胞・PLT Aggregates の結果は 0 として記録しています。\n"
            "- **層あたりの細胞数** = 濃度 × 層の体積。つまりその層に入っている細胞の絶対数（×10³ または ×10⁶ cells で表示）。\n"
            "- **データの閉合性**：日別総量は 8 層の（濃度 × 層体積）の合計に等しく、各割合 (%) は層の絶対量 ÷ 日別総量です。隠れた層や欠損層はありません。\n"
            "- **サンプリング間隔**：7 回のサンプリングは 13 日間にわたり、間隔は 1〜7 日で一定ではありません。そのため、session 番号に対するトレンドの傾きは 1 日あたりの真の変化率を過大評価します。"
        ),
        "footer": "dbCBC · 細胞分画解析ダッシュボード · Python・Streamlit・Plotly で構築",

        "grouping_mode": "グループ化モード",
        "grouping_individual": "個別の分画",
        "grouping_preset": "プリセット大分画",
        "grouping_custom": "カスタムグループ",
        "chart_type": "グラフの種類",
        "chart_grouped": "グループ化棒グラフ",
        "chart_stacked": "積み上げ棒グラフ",
        "chart_pct": "100% 積み上げ棒グラフ",
        "custom_group_caption": "各カスタムグループに含める層を選択してください。同じ層を複数のグループに含めても構いません。",
        "custom_group_a": "カスタムグループ A",
        "custom_group_b": "カスタムグループ B",
        "custom_group_c": "カスタムグループ C",
        "chart_x_axis": "実験日",
        "legend_fraction": "分画",
        "legend_group": "グループ",
        "chart_pct_warn": "濃度データの場合、100% 積み上げ棒グラフは表示中の各カテゴリの濃度合計に対する割合を示します。これは視覚的な相対比較であり、物理的な組成比ではありません。",
        "nav_title": "ナビゲーション",

        "stat_report_title": "📋 統計サマリーレポート",
        "stat_report_cap": "記述統計は利用可能な観測値のみから計算しています。欠測値は除外され、0 には変換されません。",
        "stat_desc": "**記述統計**",
        "stat_mean_dist": "**層ごとの平均分布 (%)**",
        "stat_highest": "**平均シェアが最大の層（記述的な濃縮指標）**",

        "rare_param": "希少細胞・その他",
        "rare_type_label": "希少細胞・その他の項目",
        "legend_rare_series": "希少細胞の種類 · 分画",
        "count_unit": "件数",
        "rare_caption": "各色は「希少細胞の種類 · 分画」の組み合わせを表します。0 件のセルは凡例から除外されます。",
        "rare_split_by_fraction": "分画ごとに分割（選択した各層を個別に表示）",

        "i_outlier": "**注目すべき外れ値（元記録との照合を推奨）**：11/24 の Buffycoat 1 RBC 濃度 = {bc1_rbc:.2f} ×10⁶/μL（他日の約 {bc1_rbc_ratio:.0f} 倍）；11/29 の Buffycoat 1 WBC 濃度 = {bc1_wbc:.2f} ×10³/μL（他日の約 {bc1_wbc_ratio:.0f} 倍）；初日（11/17）の Plasma 1 PLT 割合 = {p1_first:.2f}%（以降 {p1_min:.2f}–{p1_max:.2f}%）。",
        "i_wbc_trend": "**WBC の日別総量**は全体として {first:,.0f} から {last:,.0f} ×10³ へ低下（約 {pct:+.1f}%）しましたが、単調ではなく、{peak_date} に {peak:,.0f} まで戻しています。",
        "i_rare_coloc": "**希少細胞の共局在**：PLAs / Microemboli / PLT Aggregates の全 {total} 件中 {in_plt} 件（{pct:.0f}%）が、PLT 濃度が最も高い Buffycoat 2 と Buffycoat 3 に集中しています。血小板が濃縮される層が、凝集体・微小塞栓の主な発生部位でもあることを示しています。11/25 は 3 種類の事象が同時に出現した唯一の日です。",
        "i_ctc_negative": "**CTC/CTM**：7 日 × 8 分画のすべてで循環腫瘍細胞・腫瘍微小塞栓は検出されませんでした（合計 0）。本サンプルでは陰性の結果です。",

        "sex_male": "男性",
        "sex_female": "女性",
        "click_hint": "ヒートマップのセルをクリックすると、その日付 × 分画にジャンプします。右の操作パネルも使えます。",
        "focus_type": "希少細胞の種類",
        "focus_date": "日付",
        "focus_layer": "分画",
        "no_image_for": "{type} · {date} · {layer} の画像はありません。",
        "click_version_warn": "ヒートマップのクリックには Streamlit 1.35 以上が必要です。現在のバージョン：{ver}。右の操作パネルをご利用ください。",
        "count_short": "カウント",
        "condition_help": "**画像有無の判定**：記録された細胞数 > 0 かつ画像ファイルが 1 枚以上存在する場合に「画像あり」と判定します。⚠️ は画像未アップロードを意味します。",
        "no_options_available": "現在の選択に対応する画像または細胞数記録がありません。",
        "gallery_summary": "{groups} グループ · {images} 枚",
    },
    "zh": {
        'title': '🧫 dbCBC｜细胞分层分析仪表板',
        'subtitle': '连续 7 天实验概览 · 8 个离心分层 · 样本编号：WZQ',
        'intro': '本仪表板首先展示完整的 **dbCBC** 数据集。您可以使用下方交互控件，比较不同细胞参数、分层及实验日期。',
        'kpi_note': '',
        'kpi_plt': 'PLT 总量 · 11 月 30 日 (×10³)',
        'kpi_rbc': 'RBC 总量 · 11 月 30 日 (×10⁶)',
        'kpi_wbc': 'WBC 总量 · 11 月 30 日 (×10³)',
        'kpi_plt_dyn': 'PLT 总量 · {date} (×10³)',
        'kpi_rbc_dyn': 'RBC 总量 · {date} (×10⁶)',
        'kpi_wbc_dyn': 'WBC 总量 · {date} (×10³)',
        'kpi_day': '实验进度',
        'kpi_day_val': '7 / 7',
        'kpi_day_help': '该日期对应的实验序号（共 7 次）。',
        'sec1': '1. 完整数据概览',
        'sec1_cap': '每张热图展示全部 7 个日期 × 8 个分层。将鼠标悬停在单元格上可查看具体数值。',
        'routine_title': '常规细胞分析',
        'heat_plt_conc': 'PLT 浓度 (×10³/μL)',
        'heat_plt_frac': 'PLT 总量占比 (%)',
        'heat_rbc_conc': 'RBC 浓度 (×10⁶/μL)',
        'heat_rbc_frac': 'RBC 总量占比 (%)',
        'heat_wbc_conc': 'WBC 浓度 (×10³/μL)',
        'heat_wbc_frac': 'WBC 总量占比 (%)',
        'daily': '每日细胞总量',
        'daily_cap': 'PLT / RBC / WBC 每日总量摘录自原始报告。',
        'tot_plt': 'PLT 每日总量 (×10³)',
        'tot_rbc': 'RBC 每日总量 (×10⁶)',
        'tot_wbc': 'WBC 每日总量 (×10³)',
        'sec2': '2. 交互式比较',
        'sec2_cap': '默认展示全部数据。您可以使用下方控件，聚焦于需要比较的数据。',
        'param': '细胞参数',
        'measure': '测量指标',
        'dates': '实验日期',
        'layers': '分层 / 层级',
        'm_conc': '浓度',
        'm_frac': '占比 (%)',
        'm_amt': '分层细胞总量',
        'm_count': '计数',
        'measure_help': '浓度 = 该分层每 μL 中的细胞数。占比 (%) = 该分层细胞数占当天总细胞数的比例。分层细胞总量 = 浓度 × 分层体积。',
        'sel_info': '请至少选择一个日期和一个分层，以显示比较结果。',
        'sel_vals': '**当前选择的数据**',
        'sec3': '3. 自动分析',
        'sec3_cap': '以下内容由上方数据自动计算，仅作为进一步分析的参考，不应直接视为临床结论。',
        'i_process': '**RBC 一致性（描述性 QC 指标）**：RBC 每日总量的 CV 为 {cv:.1f}%；RBC 1/2 分层中的 RBC 浓度范围为 {lo:.2f}–{hi:.2f} ×10⁶/μL。该结果描述了当前 RBC 测量值的稳定程度，但不能单独证明整个采集、离心或计数流程均可靠。',
        'i_dist': '**{plain}**：在 7 天的平均分布中，{layer0} 占比最高（{pct0:.1f}%），其次为 {layer1}（{pct1:.1f}%）。',
        'i_shift': '**PLT 分布变化**：Buffycoat 2 中的血小板占比从 {bc2_0:.2f}% 降至 {bc2_1:.2f}%（约 {delta:+.1f} 个百分点），而 Buffycoat 3 从 {bc3_0:.2f}% 升至 {bc3_1:.2f}%。这是 7 天内较明显的分布变化。可能与血小板密度或聚集状态变化有关，从而影响其在离心过程中的沉降位置。',
        'i_var': '**日间变异（浓度 CV，前 4 项）**：{items}。采用浓度计算，以避免不同分层体积影响比较。',
        'i_var_item': '{c} · {l}（CV {v:.1f}%，范围 {lo:.2f}–{hi:.2f}）',
        'i_trend': '**Buffycoat 2 中的 PLT** 总体从 {first:.0f} 降至 {last:.0f} ×10³/μL（每次采样平均变化约 {slope:+.0f}）。{rebound} 这一趋势可能与样本处理时间或样本存放时间有关，值得进一步核查。',
        'i_rebound': ' 该变化并非单调下降，期间曾回升：{vals}。',
        'i_comp': '**Buffycoat 2 的组成**：RBC 平均浓度为 {rbc:.2f} ×10⁶/μL，WBC 为 {wbc:.1f} ×10³/μL。RBC 水平明显较高，提示可能存在红细胞带入 Buffycoat 的情况，残留红细胞可能影响 Buffycoat 纯度。',
        'plain_plt': '血小板',
        'plain_rbc': '红细胞',
        'plain_wbc': '白细胞',
        'sec4': '4. 数据表与导出',
        'exp_all': '展开全部 7 天 × 8 个分层的数据',
        'dl_all': '⬇ 下载完整分层数据集 (CSV)',
        'dl_cur': '⬇ 下载当前比较结果 (CSV)',
        'notes': '数据说明',
        'notes_body': (
            "- 使用的分层体积：Plasma 1/2 各 500 μL；Buffycoat 1–4 各 50 μL；RBC 1/2 各 400 μL。\n"
            "- 原始记录中明确标记为 `Not detected` 的数据按 0 处理。\n"
            "- ND / Not detected 及未特别说明的稀有细胞、PLT Aggregates 结果均按 0 记录。\n"
            "- **分层细胞总量** = 浓度 × 分层体积，即该分层中的细胞绝对数量（以 ×10³ 或 ×10⁶ cells 为单位）。\n"
            "- **数据闭合性**：每日总量等于 8 个分层（浓度 × 分层体积）之和，各占比 (%) 等于分层绝对量 ÷ 每日总量；不存在隐藏层或缺失层。\n"
            "- **采样间隔**：7 次采样横跨 13 个日历日，间隔 1–7 天不等；按 session 序号拟合的趋势斜率会高估真实日变化率。"
        ),
        'footer': 'dbCBC · 细胞分层分析 · Powered by Python, Streamlit & Plotly',
        'grouping_mode': '分组模式',
        'grouping_individual': '单独分层',
        'grouping_preset': '预设大类分组',
        'grouping_custom': '自定义分组',
        'chart_type': '图表类型',
        'chart_grouped': '分组柱状图',
        'chart_stacked': '堆叠柱状图',
        'chart_pct': '百分比堆叠柱状图',
        'custom_group_caption': '选择每个自定义组包含的分层。同一分层可以同时加入多个组。',
        'custom_group_a': '自定义组 A',
        'custom_group_b': '自定义组 B',
        'custom_group_c': '自定义组 C',
        'chart_x_axis': '实验日期',
        'legend_fraction': '分层',
        'legend_group': '分组',
        'chart_pct_warn': '对于浓度数据，100% 堆叠柱状图表示当前所选类别的浓度总和中的相对占比，仅用于视觉比较，并不代表真实的物理组成比例。',
        'nav_title': '页面导航',
        'stat_report_title': '📋 统计汇总报告',
        'stat_report_cap': '描述性统计仅基于可用观测值计算。缺失值会被排除，不会按 0 处理。',
        'stat_desc': '**描述性统计**',
        'stat_mean_dist': '**各分层平均分布比例 (%)**',
        'stat_highest': '**平均占比最高的分层（描述性富集指标）**',

        'rare_param': '稀有细胞与其他项目',
        'rare_type_label': '稀有细胞 / 其他项目',
        'legend_rare_series': '稀有细胞类型 · 分层',
        'count_unit': '计数',
        'rare_caption': '每种颜色代表一个“稀有细胞类型 · 分层”组合；仅显示非零计数，为 0 的分层/日期不会出现在图例中。',
        'rare_split_by_fraction': '按分层细分（分别显示所选各层）',

        'i_outlier': '**值得注意的异常值（建议回原始记录核对）**：11-24 Buffycoat 1 的 RBC 浓度 = {bc1_rbc:.2f} ×10⁶/μL（约为其他天的 {bc1_rbc_ratio:.0f} 倍）；11-29 Buffycoat 1 的 WBC 浓度 = {bc1_wbc:.2f} ×10³/μL（约为其他天的 {bc1_wbc_ratio:.0f} 倍）；首日（11-17）Plasma 1 的 PLT 占比 = {p1_first:.2f}%（后续日期 {p1_min:.2f}–{p1_max:.2f}%）。',
        'i_wbc_trend': '**WBC 每日总量**总体从 {first:,.0f} 降至 {last:,.0f} ×10³（约 {pct:+.1f}%），但并非单调下降，{peak_date} 曾回升至 {peak:,.0f}。',
        'i_rare_coloc': '**稀有细胞共定位**：PLAs / Microemboli / PLT Aggregates 共 {total} 件事件中，有 {in_plt} 件（{pct:.0f}%）落在 PLT 浓度最高的 Buffycoat 2 和 Buffycoat 3。这与富集结构完全吻合，提示血小板富集层同时也是聚集体/微栓的高发层。11-25 是三种异常事件同时出现的唯一一天。',
        'i_ctc_negative': '**CTC/CTM**：全部 7 个日期 × 8 个分层均未检出循环肿瘤细胞 / 肿瘤微栓（合计 0），对本样本而言为阴性结果。',

        'sex_male': '男',
        'sex_female': '女',
        'click_hint': '点击热图单元格可跳转到该「日期 × 分层」；也可使用右侧控件。',
        'focus_type': '稀有细胞类型',
        'focus_date': '日期',
        'focus_layer': '分层',
        'no_image_for': '{type} · {date} · {layer} 暂无图像。',
        'click_version_warn': '热图点击需要 Streamlit ≥ 1.35，当前版本：{ver}。请使用右侧控件。',
        'count_short': '计数',
        'condition_help': '**有图像的判断条件**：记录细胞计数 > 0 且对应图像文件已上传。选项后的 ✓ 表示有图，⚠️ 表示无图（细胞计数仍可能 > 0，说明缺图）。',
        'no_options_available': '当前选择下没有图像或细胞计数记录。',
        'gallery_summary': '共 {groups} 组 · {images} 张图像',
    },
}

t = T[lang]

# -----------------------------
# 实验图像记录 多语言文案
# -----------------------------
IMG_T = {
    "en": {
        "tube_title": "Daily overview",
        "tube_cap": "Choose a date to view that day's cell totals, tube photograph and 7-day total trends.",
        "rare_cap": "Choose a date to browse the photographs captured for each fraction.",
        "img_missing": "No image",
        "img_empty": "No images found for {type} on {date}.",
        "img_count": "{n} / {total} fractions have images",
        "count_label": "count",
        "img_label": "images",
        "mismatch": "⚠️ Image count ({n}) differs from recorded count ({c}); please verify.",
        "img_gallery": "Image gallery",
    },
    "zh": {
        "tube_title": "每日概览",
        "tube_cap": "选择日期，查看该日的细胞总量、离心试管照片与 7 日总量柱状图。",
        "rare_cap": "选择日期，浏览该日各分层拍摄的图像。",
        "img_missing": "暂无图像",
        "img_empty": "{date} 的 {type} 暂无图像。",
        "img_count": "{n} / {total} 个分层有图像",
        "count_label": "计数",
        "img_label": "图片",
        "mismatch": "⚠️ 图片数（{n}）与记录计数（{c}）不一致，请核对。",
        "img_gallery": "图像记录",
    },
    "ja": {
        "tube_title": "日別概要",
        "tube_cap": "日付を選んで、その日の細胞総量、遠心チューブ写真と 7 日間の総量グラフを表示します。",
        "rare_cap": "日付を選んで、分画ごとの写真を表示します。",
        "img_missing": "画像なし",
        "img_empty": "{date} の {type} の画像はありません。",
        "img_count": "{n} / {total} 分画に画像あり",
        "count_label": "カウント",
        "img_label": "枚",
        "mismatch": "⚠️ 画像数（{n}）が記録カウント（{c}）と一致しません。確認してください。",
        "img_gallery": "画像ギャラリー",
    },
}
img_t = IMG_T[lang]

# -----------------------------
# 侧边栏：语言 + 自定义 HTML 导航（4 项）
# -----------------------------
nav_labels = [t["sec1"], t["sec2"], t["sec3"], t["sec4"]]
section_anchors = ["section-1", "section-2", "section-3", "section-4"]

with st.sidebar:
    st.markdown("---")
    st.markdown(f"### 🧭 {t['nav_title']}")
    nav_html = '<div class="db-nav">'
    for label, anchor in zip(nav_labels, section_anchors):
        nav_html += f'<a class="db-nav-link" data-target="{anchor}" href="#{anchor}">{label}</a>'
    nav_html += "</div>"
    st.markdown(nav_html, unsafe_allow_html=True)

    components.html(
        """
        <script>
        (function() {
          function setup() {
            var doc = window.parent.document;
            var win = window.parent;
            var links = doc.querySelectorAll('.db-nav-link');
            if (!links.length) return false;

            function findScrollContainer(startEl) {
              var node = startEl ? startEl.parentElement : null;
              while (node && node !== doc.body && node !== doc.documentElement) {
                var style = win.getComputedStyle(node);
                var oy = style.overflowY;
                if ((oy === 'auto' || oy === 'scroll') &&
                    node.scrollHeight > node.clientHeight + 1) return node;
                node = node.parentElement;
              }
              return null;
            }

            function getScrollInfo() {
              var anchor = doc.getElementById('section-1');
              var container = findScrollContainer(anchor);
              if (container) {
                return { scrollTop: container.scrollTop, clientHeight: container.clientHeight,
                         scrollHeight: container.scrollHeight, container: container };
              }
              var se = doc.scrollingElement || doc.documentElement;
              return { scrollTop: win.pageYOffset || se.scrollTop || 0,
                       clientHeight: win.innerHeight || 800,
                       scrollHeight: Math.max(doc.body.scrollHeight, se.scrollHeight || 0),
                       container: null };
            }

            function updateActive() {
              var ls = Array.from(doc.querySelectorAll('.db-nav-link'));
              var items = ls.map(function(l) {
                return { link: l, el: doc.getElementById(l.getAttribute('data-target')) };
              }).filter(function(x) { return x.el; });
              if (!items.length) return;

              var info = getScrollInfo();
              var atBottom = (info.scrollTop + info.clientHeight) >= (info.scrollHeight - 4);
              var best;
              if (atBottom) { best = items[items.length - 1]; }
              else {
                var containerTop = info.container ? info.container.getBoundingClientRect().top : 0;
                var refLineAbs = containerTop + info.clientHeight * 0.25;
                best = items[0];
                for (var i = 0; i < items.length; i++) {
                  var rect = items[i].el.getBoundingClientRect();
                  if (rect.top <= refLineAbs) best = items[i];
                }
              }
              items.forEach(function(x) {
                if (x === best) x.link.classList.add('db-active');
                else x.link.classList.remove('db-active');
              });
            }
            win.__dbNavUpdateActive = updateActive;

            if (!doc.__dbNavClickBound) {
              doc.addEventListener('click', function(e) {
                var link = (e.target && e.target.closest) ? e.target.closest('.db-nav-link') : null;
                if (!link) return;
                e.preventDefault();
                var target = doc.getElementById(link.getAttribute('data-target'));
                if (target) target.scrollIntoView({behavior: 'smooth', block: 'start'});
              });
              doc.__dbNavClickBound = true;
            }

            if (!win.__dbNavScrollBound) {
              doc.addEventListener('scroll', function() {
                if (win.__dbNavUpdateActive) win.__dbNavUpdateActive();
              }, true);
              win.addEventListener('resize', function() {
                if (win.__dbNavUpdateActive) win.__dbNavUpdateActive();
              });
              win.__dbNavScrollBound = true;
            }

            updateActive();
            return true;
          }

          var tries = 0;
          function boot() {
            if (setup() || tries++ > 25) return;
            setTimeout(boot, 200);
          }
          boot();
        })();
        </script>
        """,
        height=0,
    )

# -----------------------------
# 数据大表
# -----------------------------
records = []
for di, date in enumerate(DATES):
    for li, layer in enumerate(LAYERS):
        row = {
            "Date": date,
            "Layer": layer,
            "Sample volume (μL)": VOLUMES[layer],
        }
        for metric, matrix in DATA.items():
            row[metric] = matrix[di][li]
        for metric, matrix in RARE_CELL_DATA.items():
            row[metric] = matrix[di][li]
        for metric, matrix in OTHER_DATA.items():
            row[metric] = matrix[di][li]
        row["PLT amount (×10³ cells)"] = DATA["PLT concentration"][di][li] * VOLUMES[layer]
        row["RBC amount (×10⁶ cells)"] = DATA["RBC concentration"][di][li] * VOLUMES[layer]
        row["WBC amount (×10³ cells)"] = DATA["WBC concentration"][di][li] * VOLUMES[layer]
        records.append(row)

df = pd.DataFrame(records)

# -----------------------------
# 页面样式
# -----------------------------
st.markdown("""
<style>
:root { --ink:#172B4D; --muted:#66758A; --line:#E6EBF1; --surface:#FFFFFF; --canvas:#F6F8FB; --accent:#246B8F; }
.stApp { background:var(--canvas); color:var(--ink); }
.block-container { padding-top:1.35rem; padding-bottom:3rem; max-width:1540px; }
[data-testid="stHeader"] { background:rgba(246,248,251,.88); }
[data-testid="stSidebar"] { background:#FFFFFF; border-right:1px solid var(--line); }
[data-testid="stSidebar"] > div:first-child { padding-top:1.2rem; }
[data-testid="stMetric"] { background:#FFFFFF; border:1px solid var(--line); border-radius:12px; padding:15px 17px; box-shadow:0 2px 8px rgba(20,42,70,.035); }
[data-testid="stMetricLabel"] { color:var(--muted); font-size:.82rem; font-weight:600; }
[data-testid="stMetricValue"] { color:var(--ink); font-weight:700; letter-spacing:-.025em; }
.small-note { color:var(--muted); font-size:.88rem; }
.sample-info-card { background: #FFFFFF; border: 1px solid #E4EAF1; border-radius: 10px; padding: 12px 14px; min-height: 68px; }
.sample-info-label { color: #718096; font-size: 0.78rem; margin-bottom: 5px; }
.sample-info-value { color: #243447; font-size: 1rem; font-weight: 600; overflow-wrap: anywhere; }
.section-banner { display:flex; align-items:center; gap:12px; padding:13px 17px; margin:30px 0 15px; background:#FFFFFF; border:1px solid var(--line); border-left:4px solid var(--section-accent); border-radius:10px; box-shadow:0 2px 8px rgba(20,42,70,.025); }
.section-icon { display:inline-flex; align-items:center; justify-content:center; width:34px; height:34px; border-radius:9px; background:#F1F5F9; font-size:17px; }
.section-heading { color:var(--ink); font-size:1.16rem; font-weight:700; letter-spacing:-.015em; }
h1 { color:var(--ink); letter-spacing:-.035em; font-weight:750; }
h2,h3 { color:var(--ink); letter-spacing:-.02em; }
.stCaption, [data-testid="stCaptionContainer"] { color:var(--muted); }
.stButton > button, .stDownloadButton > button { border-radius:8px; border:1px solid #D7E0E9; font-weight:600; }
[data-testid="stDataFrame"], [data-testid="stTable"] { border:1px solid var(--line); border-radius:9px; overflow:hidden; }
[data-testid="stExpander"] { background:#FFFFFF; border:1px solid var(--line); border-radius:10px; }
[data-testid="stSelectbox"] label, [data-testid="stMultiSelect"] label, [data-testid="stRadio"] label, [data-testid="stCheckbox"] label { color:#34445A; font-weight:600; }
hr { border-color:var(--line); }
[data-testid="stAppDeployButton"] { display:none !important; }
header a[href*="github.com"] { display:none !important; }
.db-nav { display:flex; flex-direction:column; gap:5px; margin-top:5px; }
.db-nav-link { display:block; padding:9px 12px; border-radius:7px; color:#526176 !important; text-decoration:none !important; font-size:.88rem; line-height:1.4; border-left:3px solid transparent; transition:all .15s ease; cursor:pointer; }
.db-nav-link:hover { background:#F3F6F9; color:#1D4660 !important; }
.db-nav-link.db-active { background:#EAF2F7; border-left-color:#246B8F; color:#173F57 !important; font-weight:650; }

/* 概览块三列容器：等高、无滚动、卡片外观 */
.st-key-overview_left,
.st-key-overview_photo,
.st-key-overview_charts {
    min-height: 600px;
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 14px 16px !important;
    box-sizing: border-box;
}
.st-key-overview_photo [data-testid="stImage"] img {
    max-height: 520px !important;
    width: 100% !important;
    object-fit: contain !important;
    border-radius: 8px;
}
.st-key-overview_photo [data-testid="stImage"] {
    display: flex;
    align-items: center;
    justify-content: center;
}

/* 右侧每日总量列：压缩子块间距，避免撑高 */
.st-key-overview_charts [data-testid="stVerticalBlock"] {
    gap: 0.15rem !important;
}
.st-key-overview_charts [data-testid="stPlotlyChart"] {
    margin: 0 !important;
    padding: 0 !important;
    line-height: 0;
}
.st-key-overview_charts [data-testid="stCaptionContainer"] {
    margin-bottom: 0 !important;
}

@media (max-width: 768px) { .block-container { padding-left:1rem; padding-right:1rem; } .section-heading { font-size:1.02rem; } }
</style>
""", unsafe_allow_html=True)

st.title(t["title"])
st.caption(t["subtitle"])

sample_labels = {
    "en": ["Sample ID", "Age", "Sex", "Hct", "Received date & time"],
    "zh": ["样本编号", "年龄", "性别", "Hct", "接收日期和时间"],
    "ja": ["サンプル ID", "年齢", "性別", "Hct", "受領日時"],
}[lang]
sex_display = t["sex_male"] if SAMPLE_INFO["sex_key"] == "male" else t["sex_female"]
si_cols = st.columns([1.0, 0.65, 0.65, 0.65, 1.7])
si_values = [SAMPLE_INFO["sample_id"], SAMPLE_INFO["age"], sex_display, SAMPLE_INFO["hct"], SAMPLE_INFO["received_datetime"]]
for col, label, value in zip(si_cols, sample_labels, si_values):
    with col:
        st.markdown(
            f'<div class="sample-info-card"><div class="sample-info-label">{label}</div>'
            f'<div class="sample-info-value">{value}</div></div>',
            unsafe_allow_html=True,
        )


def section_banner(emoji: str, title: str, c1: str, c2: str) -> str:
    return f"""
    <div class="section-banner" style="--section-accent:{c1};">
        <span class="section-icon">{emoji}</span>
        <span class="section-heading">{title}</span>
    </div>
    """


tubes, rare_imgs = scan_images()

# 初始化右侧控件选择状态（默认全部）
for _k, _v in [("rare_type_sel", "PLAs"),
               ("rare_date_sel", ALL_DATES),
               ("rare_layer_sel", ALL_LAYERS),
               ("other_date_sel", ALL_DATES),
               ("other_layer_sel", ALL_LAYERS),
               ("rare_last_click", None)]:
    if _k not in st.session_state:
        st.session_state[_k] = _v


# =========================================================
# Section 1 · Complete data overview
# =========================================================
st.markdown('<div id="section-1" style="scroll-margin-top: 80px;"></div>', unsafe_allow_html=True)
st.markdown(section_banner("📊", t["sec1"], "#247BA0", "#4A90E2"), unsafe_allow_html=True)

st.markdown(t["intro"])

# ---------- 概览块：左 KPI | 中照片 | 右每日总量图 ----------
st.markdown(f"#### 🧪 {img_t['tube_title']}")
st.caption(img_t["tube_cap"])

overview_left, overview_photo, overview_charts = st.columns([0.95, 1.15, 1.2])

with overview_left:
    with overview_box("overview_left"):
        tube_date = st.selectbox(
            t["focus_date"], DATES,
            index=len(DATES) - 1,
            format_func=lambda x: x[5:],
            key="tube_date_sel",
        )
        di = DATES.index(tube_date)
        date_short = tube_date[5:]

        st.metric(t["kpi_plt_dyn"].format(date=date_short), f"{DAILY_TOTALS['PLT'][di]:,.0f}")
        st.metric(t["kpi_rbc_dyn"].format(date=date_short), f"{DAILY_TOTALS['RBC'][di]:,.1f}")
        st.metric(t["kpi_wbc_dyn"].format(date=date_short), f"{DAILY_TOTALS['WBC'][di]:,.0f}")
        st.metric(t["kpi_day"], f"{di + 1} / {len(DATES)}", help=t["kpi_day_help"])

with overview_photo:
    with overview_box("overview_photo"):
        tube_imgs = tubes.get(tube_date, [])
        if not tube_imgs:
            st.markdown(
                f'<div style="border:1px dashed #D7E0E9;border-radius:8px;'
                f'height:520px;display:flex;align-items:center;justify-content:center;'
                f'color:#8996A8;font-size:.9rem;flex-direction:column;gap:6px;">'
                f'<span>{date_short}</span><span>{img_t["img_missing"]}</span></div>',
                unsafe_allow_html=True,
            )
        else:
            cap = tube_imgs[0].stem if len(tube_imgs) == 1 else f"{tube_imgs[0].stem} (1/{len(tube_imgs)})"
            show_image(tube_imgs[0], caption=cap)

with overview_charts:
    with overview_box("overview_charts"):
        st.caption(t["daily"])
        total_specs = [
            ("PLT", DAILY_TOTALS["PLT"], "#247BA0", t["tot_plt"]),
            ("RBC", DAILY_TOTALS["RBC"], "#C76D54", t["tot_rbc"]),
            ("WBC", DAILY_TOTALS["WBC"], "#329B78", t["tot_wbc"]),
        ]
        for cell, vals, color, title in total_specs:
            fig = px.bar(
                pd.DataFrame({"Date": [d[5:] for d in DATES], "Total": vals}),
                x="Date", y="Total", title=title,
                color_discrete_sequence=[color],
                text_auto=".3s"
            )
            fig.update_traces(marker_line_width=0, textposition="outside", cliponaxis=False,
                              textfont=dict(size=9))
            fig.update_layout(
                template="plotly_white",
                font=dict(family="Inter, Arial, sans-serif", color="#34445A", size=9),
                title=dict(font=dict(size=11), y=0.96),
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#FFFFFF",
                height=170,
                margin=dict(l=6, r=6, t=26, b=8),
            )
            st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})

st.markdown("---")

# ---------- 常规细胞分析 ----------
st.markdown(f"### 🧫 {t['routine_title']}")
st.caption(t["sec1_cap"])

heatmap_specs = [
    ("PLT concentration", t["heat_plt_conc"], "Blues"),
    ("PLT fraction (%)", t["heat_plt_frac"], "Blues"),
    ("RBC concentration", t["heat_rbc_conc"], "Reds"),
    ("RBC fraction (%)", t["heat_rbc_frac"], "Reds"),
    ("WBC concentration", t["heat_wbc_conc"], "Greens"),
    ("WBC fraction (%)", t["heat_wbc_frac"], "Greens"),
]

for start in [0, 2, 4]:
    left, right = st.columns(2)
    for col, spec in zip([left, right], heatmap_specs[start:start + 2]):
        metric, title, colorscale = spec
        matrix = np.array(DATA[metric], dtype=float)
        with col:
            fig = go.Figure(data=go.Heatmap(
                z=matrix,
                x=LAYERS,
                y=[d[5:] for d in DATES],
                colorscale=colorscale,
                colorbar=dict(title=UNITS[metric], thickness=12),
                hovertemplate="Date: %{y}<br>Fraction: %{x}<br>Value: %{z}<extra></extra>",
                zmin=0,
                connectgaps=False,
            ))
            fig.update_layout(
                title=dict(text=title, x=0.01, xanchor="left"),
                height=330,
                margin=dict(l=55, r=20, t=55, b=90),
                xaxis=dict(tickangle=-35, title="Fraction"),
                yaxis=dict(title="Date", autorange="reversed"),
                font=dict(size=11),
            )
            for yi, row in enumerate(matrix):
                for xi, val in enumerate(row):
                    if np.isfinite(val):
                        label = f"{val:.2f}" if metric.startswith("RBC") or metric.startswith("WBC") else f"{val:g}"
                        fig.add_annotation(
                            x=LAYERS[xi], y=DATES[yi][5:], text=label,
                            showarrow=False, font=dict(size=8, color="#17202a")
                        )
            st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})

# ---------- 稀有细胞分析与其他发现 ----------
rare_title = {
    "en": "Rare cell analysis & other findings",
    "zh": "稀有细胞分析与其他发现",
    "ja": "希少細胞分析・その他の所見",
}[lang]
rare_caption = {
    "en": "Counts are shown by date and fraction. ND / Not detected is represented as 0.",
    "zh": "按实验日期和分层展示检出数量。ND / Not detected 统一按 0 处理。",
    "ja": "日付・分画ごとの検出数を表示します。ND / Not detected は 0 として扱います。",
}[lang]
st.markdown(f"### 🧬 {rare_title}")
st.caption(rare_caption)

rare_totals = {
    name: [int(np.nansum(np.asarray(row, dtype=float))) for row in matrix]
    for name, matrix in RARE_CELL_DATA.items()
}
rare_cols = st.columns(len(RARE_CELL_DATA))
for col, (name, daily_values) in zip(rare_cols, rare_totals.items()):
    with col:
        st.metric(name, f"{sum(daily_values):,}", help={
            "en": "Sum of recorded counts across all dates and fractions.",
            "zh": "所有日期、所有分层的累计检出数量。",
            "ja": "全日付・全分画の検出数合計。",
        }[lang])

rare_tab, other_tab = st.tabs({
    "en": ["Rare cells", "Other"],
    "zh": ["稀有细胞", "其他项目"],
    "ja": ["希少細胞", "その他"],
}[lang])

RARE_HEAT_TYPES = ["PLAs", "Microemboli", "CTC/CTM"]

with rare_tab:
    if not SUPPORTS_ON_SELECT:
        st.caption(t["click_version_warn"].format(ver=st.__version__))
    else:
        st.caption(t["click_hint"])

    chart_col, img_col = st.columns([1.35, 1])

    heat_sels = {}

    with chart_col:
        with vbox(740):
            for rare_type in RARE_HEAT_TYPES:
                matrix = np.asarray(RARE_CELL_DATA[rare_type], dtype=float)
                fig = go.Figure(go.Heatmap(
                    z=matrix, x=LAYERS, y=[d[5:] for d in DATES],
                    colorscale="Purples", zmin=0,
                    colorbar=dict(title={"en": "Count", "zh": "数量", "ja": "個数"}[lang], thickness=12),
                    hovertemplate="Date: %{y}<br>Fraction: %{x}<br>Count: %{z}<extra></extra>"
                ))
                fig.update_layout(
                    title=dict(text=rare_type, x=0.01, xanchor="left"),
                    template="plotly_white", height=210,
                    margin=dict(l=35, r=15, t=40, b=60),
                    xaxis=dict(tickangle=-35),
                    yaxis=dict(autorange="reversed"),
                    clickmode="event+select",
                    font=dict(family="Inter, Arial, sans-serif", size=10, color="#34445A")
                )
                add_click_targets(fig, LAYERS, [d[5:] for d in DATES], size=30)

                sel_key = f"rare_heat_{RARE_TYPE_TOKEN[rare_type]}"
                sel = selectable_plotly(
                    fig, key=sel_key,
                    use_container_width=True, config={"displaylogo": False}
                )
                heat_sels[rare_type] = sel

    for rare_type, sel in heat_sels.items():
        pts = get_selected_points(sel)
        if not pts:
            continue
        chosen = None
        for pt in pts:
            if _pt_attr(pt, "curve_number") is not None and _pt_attr(pt, "curve_number") >= 1:
                chosen = pt
                break
        if chosen is None:
            chosen = pts[0]
        point = parse_heat_point(chosen)
        if not point:
            continue
        click_key = (rare_type, point[0], point[1])
        if click_key != st.session_state.rare_last_click:
            st.session_state.rare_last_click = click_key
            st.session_state.rare_type_sel = rare_type
            st.session_state.rare_date_sel = point[0]
            st.session_state.rare_layer_sel = point[1]
            st.rerun()

    with img_col:
        with vbox(740):
            st.markdown(f"#### 🖼️ {img_t['img_gallery']}")
            st.caption(t["condition_help"])

            type_options = RARE_HEAT_TYPES
            type_labels = {}
            for rt in type_options:
                n = _type_img_count(rt)
                type_labels[rt] = f"{rt} ✓{n}" if n > 0 else f"{rt} ⚠️无图"

            type_sel = st.radio(
                t["focus_type"], type_options,
                horizontal=True,
                format_func=lambda x: type_labels[x],
                key="rare_type_sel",
            )

            data_matrix = RARE_CELL_DATA[type_sel]

            c1, c2 = st.columns(2)
            with c1:
                date_sel = st.selectbox(
                    t["focus_date"],
                    [ALL_DATES] + DATES,
                    format_func=_make_date_label(type_sel, data_matrix),
                    key="rare_date_sel",
                )
            with c2:
                layer_sel = st.selectbox(
                    t["focus_layer"],
                    [ALL_LAYERS] + LAYERS,
                    format_func=_make_layer_label(type_sel, data_matrix, date_sel),
                    key="rare_layer_sel",
                )

            render_filtered_gallery(type_sel, data_matrix, date_sel, layer_sel)

    rare_table_rows = []
    for di_, date in enumerate(DATES):
        for li_, layer in enumerate(LAYERS):
            rare_table_rows.append({"Date": date, "Fraction": layer,
                                    **{key: int(value[di_][li_]) for key, value in RARE_CELL_DATA.items()}})
    st.dataframe(pd.DataFrame(rare_table_rows), use_container_width=True, hide_index=True)

with other_tab:
    other_name = "PLT Aggregates"
    other_matrix = np.asarray(OTHER_DATA[other_name], dtype=float)
    other_daily = pd.DataFrame({"Date": [d[5:] for d in DATES], "Count": other_matrix.sum(axis=1)})
    other_layer = pd.DataFrame({"Fraction": LAYERS, "Count": other_matrix.sum(axis=0)})

    chart_col, img_col = st.columns([1.35, 1])

    with chart_col:
        with vbox(700):
            fig_other_day = px.bar(other_daily, x="Date", y="Count", text_auto=True,
                                   title={"en": "PLT Aggregates by date", "zh": "PLT Aggregates 每日检出数量", "ja": "PLT Aggregates 日別検出数"}[lang],
                                   color_discrete_sequence=["#C76D54"])
            fig_other_day.update_layout(template="plotly_white", height=310, margin=dict(l=15, r=15, t=50, b=25))
            st.plotly_chart(fig_other_day, use_container_width=True, config={"displaylogo": False})

            fig_other_layer = px.bar(other_layer, x="Fraction", y="Count", text_auto=True,
                                     title={"en": "PLT Aggregates by fraction", "zh": "PLT Aggregates 各分层检出数量", "ja": "PLT Aggregates 分画別検出数"}[lang],
                                     color_discrete_sequence=["#C76D54"])
            fig_other_layer.update_layout(template="plotly_white", height=310, margin=dict(l=15, r=15, t=50, b=90), xaxis_tickangle=-35)
            st.plotly_chart(fig_other_layer, use_container_width=True, config={"displaylogo": False})

    with img_col:
        with vbox(700):
            st.markdown(f"#### 🖼️ {img_t['img_gallery']} · {other_name}")
            st.caption(t["condition_help"])

            c1, c2 = st.columns(2)
            with c1:
                o_date = st.selectbox(
                    t["focus_date"],
                    [ALL_DATES] + DATES,
                    format_func=_make_date_label(other_name, other_matrix),
                    key="other_date_sel",
                )
            with c2:
                o_layer = st.selectbox(
                    t["focus_layer"],
                    [ALL_LAYERS] + LAYERS,
                    format_func=_make_layer_label(other_name, other_matrix, o_date),
                    key="other_layer_sel",
                )

            render_filtered_gallery(other_name, other_matrix, o_date, o_layer)

    other_rows = [{"Date": date, "Fraction": layer, other_name: int(other_matrix[di][li])}
                  for di, date in enumerate(DATES) for li, layer in enumerate(LAYERS)]
    st.dataframe(pd.DataFrame(other_rows), use_container_width=True, hide_index=True)

# =========================================================
# Section 2 · Interactive comparison
# =========================================================
st.markdown('<div id="section-2" style="scroll-margin-top: 80px;"></div>', unsafe_allow_html=True)
st.markdown(section_banner("🎛️", t["sec2"], "#329B78", "#6BCF9C"), unsafe_allow_html=True)
st.caption(t["sec2_cap"])

c1, c2, c3 = st.columns([1.15, 1.2, 1.5])
with c1:
    parameter = st.selectbox(
        t["param"],
        ["PLT", "RBC", "WBC", t["rare_param"]],
        index=0
    )

is_rare = (parameter == t["rare_param"])
plot_df = pd.DataFrame()
forward_order = []
category_name = ""
x_col = "Date"
x_axis_title = t["chart_x_axis"]

with c2:
    if is_rare:
        measure = "Count"
        st.markdown(f"**{t['measure']}**")
        st.caption(t["count_unit"])
    else:
        measure_label = st.selectbox(
            t["measure"],
            [t["m_conc"], t["m_frac"], t["m_amt"]],
            index=0,
            key=f"measure_{parameter}",
            help=t["measure_help"]
        )
        measure = {
            t["m_conc"]: "Concentration",
            t["m_frac"]: "Fraction (%)",
            t["m_amt"]: "Layer amount",
        }[measure_label]

with c3:
    selected_dates = st.multiselect(t["dates"], DATES, default=DATES, format_func=lambda x: x[5:])


def get_rare_matrix(name):
    return RARE_CELL_DATA[name] if name in RARE_CELL_DATA else OTHER_DATA[name]


if is_rare:
    RARE_OPTIONS = ["PLAs", "Microemboli", "CTC/CTM", "PLT Aggregates"]
    rc1, rc2 = st.columns([1.5, 1.5])
    with rc1:
        selected_rare = st.multiselect(
            t["rare_type_label"], RARE_OPTIONS, default=RARE_OPTIONS,
            key="rare_cell_selection"
        )
    with rc2:
        selected_rare_layers = st.multiselect(
            t["layers"], LAYERS, default=LAYERS, key="rare_layers"
        )
    split_by_fraction = st.checkbox(
        t["rare_split_by_fraction"], value=True, key="rare_split_by_fraction_toggle"
    )
    st.caption(t["rare_caption"])

    selected_rare_layers_sorted = [l for l in LAYERS if l in selected_rare_layers]
    rare_layer_indices = [LAYERS.index(l) for l in selected_rare_layers_sorted]

    category_name = "Series"
    y_unit = t["count_unit"]

    if split_by_fraction:
        forward_order = [f"{r} · {l}" for r in selected_rare for l in selected_rare_layers_sorted]
    else:
        forward_order = list(selected_rare)

    plot_rows = []
    for date in selected_dates:
        di = DATES.index(date)
        for rare_name in selected_rare:
            matrix = get_rare_matrix(rare_name)
            if split_by_fraction:
                for li in rare_layer_indices:
                    value = float(matrix[di][li])
                    if value > 0:
                        plot_rows.append({
                            "Date": date[5:],
                            "Series": f"{rare_name} · {LAYERS[li]}",
                            "Value": value,
                        })
            else:
                value = float(sum(matrix[di][i] for i in rare_layer_indices))
                if value > 0:
                    plot_rows.append({
                        "Date": date[5:],
                        "Series": rare_name,
                        "Value": value,
                    })
    plot_df = pd.DataFrame(plot_rows, columns=["Date", "Series", "Value"])

else:
    grouping_mode = st.radio(
        t["grouping_mode"],
        [t["grouping_individual"], t["grouping_preset"], t["grouping_custom"]],
        horizontal=True,
        index=0,
        key="comparison_grouping_mode",
    )

    if grouping_mode == t["grouping_individual"]:
        selected_categories = st.multiselect(
            t["layers"], LAYERS, default=LAYERS, key="comparison_layers"
        )
        category_name = "Layer"
        category_groups = {layer: [layer] for layer in selected_categories}
        forward_order = [l for l in LAYERS if l in selected_categories]
    else:
        if grouping_mode == t["grouping_preset"]:
            category_groups = {
                "Plasma": ["Plasma 1", "Plasma 2"],
                "Buffycoat": ["Buffycoat 1", "Buffycoat 2", "Buffycoat 3", "Buffycoat 4"],
                "RBC": ["RBC 1", "RBC 2"],
            }
            forward_order = ["Plasma", "Buffycoat", "RBC"]
        else:
            st.caption(t["custom_group_caption"])
            cg1, cg2, cg3 = st.columns(3)
            with cg1:
                custom_a = st.multiselect(t["custom_group_a"], LAYERS,
                    default=["Plasma 1", "Plasma 2"], key="comparison_custom_a")
            with cg2:
                custom_b = st.multiselect(t["custom_group_b"], LAYERS,
                    default=["Buffycoat 1", "Buffycoat 2", "Buffycoat 3", "Buffycoat 4"],
                    key="comparison_custom_b")
            with cg3:
                custom_c = st.multiselect(t["custom_group_c"], LAYERS,
                    default=["RBC 1", "RBC 2"], key="comparison_custom_c")
            category_groups = {
                name: members for name, members in {
                    "Group A": custom_a, "Group B": custom_b, "Group C": custom_c
                }.items() if members
            }
            forward_order = [g for g in ["Group A", "Group B", "Group C"] if g in category_groups]
        category_name = "Group"

    plot_rows = []
    for date in selected_dates:
        di = DATES.index(date)
        for category, members in category_groups.items():
            indices = [LAYERS.index(layer) for layer in members]

            if grouping_mode == t["grouping_individual"]:
                li = indices[0]
                if measure == "Concentration":
                    value = DATA[f"{parameter} concentration"][di][li]
                elif measure == "Fraction (%)":
                    value = DATA[f"{parameter} fraction (%)"][di][li]
                else:
                    concentration = DATA[f"{parameter} concentration"][di][li]
                    value = concentration * VOLUMES[members[0]] if concentration is not None else np.nan
            elif measure == "Concentration":
                vals = np.array([DATA[f"{parameter} concentration"][di][i] for i in indices], dtype=float)
                volumes = np.array([VOLUMES[members[j]] for j in range(len(members))], dtype=float)
                valid = np.isfinite(vals)
                value = float(np.sum(vals[valid] * volumes[valid]) / np.sum(volumes[valid])) if valid.any() else np.nan
            elif measure == "Fraction (%)":
                vals = np.array([DATA[f"{parameter} fraction (%)"][di][i] for i in indices], dtype=float)
                value = float(np.nansum(vals)) if np.isfinite(vals).any() else np.nan
            else:
                vals = np.array([DATA[f"{parameter} concentration"][di][i] for i in indices], dtype=float)
                volumes = np.array([VOLUMES[members[j]] for j in range(len(members))], dtype=float)
                valid = np.isfinite(vals)
                value = float(np.sum(vals[valid] * volumes[valid])) if valid.any() else np.nan

            plot_rows.append({
                "Date": date[5:],
                category_name: category,
                "Value": value
            })

    plot_df = pd.DataFrame(plot_rows)

    if measure == "Concentration":
        y_unit = UNITS[f"{parameter} concentration"]
    elif measure == "Fraction (%)":
        y_unit = "%"
    else:
        y_unit = "×10⁶ cells" if parameter == "RBC" else "×10³ cells"

group_df = plot_df.copy()
st.session_state["comparison_export_df"] = plot_df.copy()

chart_style = st.radio(
    t["chart_type"],
    [t["chart_grouped"], t["chart_stacked"], t["chart_pct"]],
    horizontal=True,
    index=0,
    key="main_chart_style",
)

if plot_df.empty:
    st.info(t["sel_info"])
else:
    chart_title = f"{parameter} · {measure}"
    chart_df = plot_df.copy()
    if chart_style == t["chart_pct"]:
        totals = chart_df.groupby(x_col)["Value"].transform("sum")
        chart_df["Value"] = np.where(totals > 0, chart_df["Value"] / totals * 100, 0)
        chart_y_unit = "% of selected categories"
        chart_mode = "stack"
        if measure == "Concentration" and not is_rare:
            st.warning(t["chart_pct_warn"])
    else:
        chart_y_unit = y_unit
        chart_mode = "group" if chart_style == t["chart_grouped"] else "stack"

    if chart_style in [t["chart_stacked"], t["chart_pct"]]:
        plot_category_orders = {
            "Date": [d[5:] for d in DATES],
            category_name: list(reversed(forward_order)),
        }
        legend_traceorder = "reversed"
    else:
        plot_category_orders = {
            "Date": [d[5:] for d in DATES],
            category_name: list(forward_order),
        }
        legend_traceorder = "normal"

    fig = px.bar(
        chart_df, x=x_col, y="Value", color=category_name,
        barmode=chart_mode,
        category_orders=plot_category_orders,
        title=chart_title,
    )
    fig.update_layout(
        template="plotly_white",
        font=dict(family="Inter, Arial, sans-serif", color="#34445A", size=12),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#FFFFFF",
        height=540,
        xaxis_title=x_axis_title,
        yaxis_title=chart_y_unit,
        hovermode="x unified",
        legend_title=(
            t["legend_fraction"] if category_name == "Layer"
            else (t["legend_rare_series"] if category_name == "Series" else t["legend_group"])
        ),
        legend_traceorder=legend_traceorder,
        bargap=0.18,
        margin=dict(l=20, r=20, t=65, b=30),
    )
    fig.update_traces(marker_line_width=0)
    if chart_style == t["chart_pct"]:
        fig.update_layout(yaxis=dict(range=[0, 100], ticksuffix="%"))
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})

    st.markdown(t["sel_vals"])
    pivot = plot_df.pivot_table(index=x_col, columns=category_name, values="Value", aggfunc="sum")
    if x_col == "Date":
        pivot = pivot.reindex([d[5:] for d in selected_dates])
    order_cols = [c for c in forward_order if c in pivot.columns]
    pivot = pivot.reindex(columns=order_cols)
    st.dataframe(pivot, use_container_width=True)

# =========================================================
# Section 3 · Automated insights
# =========================================================
st.markdown('<div id="section-3" style="scroll-margin-top: 80px;"></div>', unsafe_allow_html=True)
st.markdown(section_banner("🔬", t["sec3"], "#7B5EA7", "#B39DDB"), unsafe_allow_html=True)
st.caption(t["sec3_cap"])

insights = []

rbc_daily_cv = np.std(DAILY_TOTALS["RBC"], ddof=1) / np.mean(DAILY_TOTALS["RBC"]) * 100
rbc1 = np.array([row[6] for row in DATA["RBC concentration"]], dtype=float)
rbc2 = np.array([row[7] for row in DATA["RBC concentration"]], dtype=float)
rbc_all = np.concatenate([rbc1, rbc2])
insights.append(t["i_process"].format(cv=rbc_daily_cv, lo=rbc_all.min(), hi=rbc_all.max()))

plain_names = [("PLT", t["plain_plt"]), ("RBC", t["plain_rbc"]), ("WBC", t["plain_wbc"])]
for cell, plain in plain_names:
    m = np.array(DATA[f"{cell} fraction (%)"], dtype=float)
    mean_by_layer = np.nanmean(m, axis=0)
    order = np.argsort(mean_by_layer)[::-1]
    insights.append(t["i_dist"].format(
        plain=plain,
        layer0=LAYERS[order[0]], pct0=mean_by_layer[order[0]],
        layer1=LAYERS[order[1]], pct1=mean_by_layer[order[1]],
    ))

plt_frac = np.array(DATA["PLT fraction (%)"], dtype=float)
bc2 = plt_frac[:, 3]
bc3 = plt_frac[:, 4]
insights.append(t["i_shift"].format(
    bc2_0=bc2[0], bc2_1=bc2[-1], delta=bc2[-1] - bc2[0],
    bc3_0=bc3[0], bc3_1=bc3[-1],
))

cv_records = []
for cell in ["PLT", "RBC", "WBC"]:
    matrix = np.array(DATA[f"{cell} concentration"], dtype=float)
    for li, layer in enumerate(LAYERS):
        vals = matrix[:, li]
        vals = vals[np.isfinite(vals)]
        if len(vals) > 1:
            mean_v = float(np.mean(vals))
            if mean_v != 0:
                cv_records.append({
                    "c": f"{cell} concentration",
                    "l": layer,
                    "v": float(np.std(vals, ddof=1) / mean_v * 100),
                    "lo": float(vals.min()),
                    "hi": float(vals.max()),
                })
cv_records.sort(key=lambda r: r["v"], reverse=True)
var_items = "; ".join(
    t["i_var_item"].format(c=r["c"], l=r["l"], v=r["v"], lo=r["lo"], hi=r["hi"])
    for r in cv_records[:4]
)
insights.append(t["i_var"].format(items=var_items))

plt_bc2 = np.array([row[3] for row in DATA["PLT concentration"]], dtype=float)
slope = np.polyfit(np.arange(len(DATES)), plt_bc2, 1)[0]
rebounds = [(DATES[i][5:], plt_bc2[i])
            for i in range(1, len(plt_bc2)) if plt_bc2[i] > plt_bc2[i - 1]]
rebound_txt = ""
if rebounds:
    rebound_txt = t["i_rebound"].format(
        vals=", ".join(f"{v:.0f} on {d}" for d, v in rebounds)
    )
insights.append(t["i_trend"].format(
    first=plt_bc2[0], last=plt_bc2[-1], slope=slope, rebound=rebound_txt,
))

rbc_bc2 = np.array([row[3] for row in DATA["RBC concentration"]], dtype=float)
wbc_bc2 = np.array([row[3] for row in DATA["WBC concentration"]], dtype=float)
insights.append(t["i_comp"].format(rbc=rbc_bc2.mean(), wbc=wbc_bc2.mean()))

bc1_idx = LAYERS.index("Buffycoat 1")
bc1_rbc_vals = [DATA["RBC concentration"][di][bc1_idx] for di in range(len(DATES))]
bc1_rbc_outlier = float(bc1_rbc_vals[1])
bc1_rbc_others = [v for i, v in enumerate(bc1_rbc_vals) if i != 1]
bc1_rbc_ratio = bc1_rbc_outlier / float(np.mean(bc1_rbc_others)) if np.mean(bc1_rbc_others) > 0 else np.nan

bc1_wbc_vals = [DATA["WBC concentration"][di][bc1_idx] for di in range(len(DATES))]
bc1_wbc_outlier = float(bc1_wbc_vals[5])
bc1_wbc_others = [v for i, v in enumerate(bc1_wbc_vals) if i != 5]
bc1_wbc_ratio = bc1_wbc_outlier / float(np.mean(bc1_wbc_others)) if np.mean(bc1_wbc_others) > 0 else np.nan

p1_plt_first = float(DATA["PLT fraction (%)"][0][0])
p1_plt_later = [DATA["PLT fraction (%)"][di][0] for di in range(1, len(DATES))]
p1_plt_min = float(min(p1_plt_later))
p1_plt_max = float(max(p1_plt_later))

insights.append(t["i_outlier"].format(
    bc1_rbc=bc1_rbc_outlier, bc1_rbc_ratio=bc1_rbc_ratio,
    bc1_wbc=bc1_wbc_outlier, bc1_wbc_ratio=bc1_wbc_ratio,
    p1_first=p1_plt_first, p1_min=p1_plt_min, p1_max=p1_plt_max,
))

wbc_series = DAILY_TOTALS["WBC"]
wbc_first = wbc_series[0]
wbc_last = wbc_series[-1]
wbc_pct = (wbc_last - wbc_first) / wbc_first * 100
wbc_peak_idx = int(np.argmax(wbc_series))
wbc_peak = wbc_series[wbc_peak_idx]
wbc_peak_date = DATES[wbc_peak_idx][5:]

insights.append(t["i_wbc_trend"].format(
    first=wbc_first, last=wbc_last, pct=wbc_pct,
    peak=wbc_peak, peak_date=wbc_peak_date,
))

bc2_idx = LAYERS.index("Buffycoat 2")
bc3_idx = LAYERS.index("Buffycoat 3")
plt_layers = {bc2_idx, bc3_idx}

rare_total = 0
rare_in_plt = 0
for name in ["PLAs", "Microemboli"]:
    m = RARE_CELL_DATA[name]
    for di in range(len(DATES)):
        for li in range(len(LAYERS)):
            rare_total += m[di][li]
            if li in plt_layers:
                rare_in_plt += m[di][li]
for name in ["PLT Aggregates"]:
    m = OTHER_DATA[name]
    for di in range(len(DATES)):
        for li in range(len(LAYERS)):
            rare_total += m[di][li]
            if li in plt_layers:
                rare_in_plt += m[di][li]

rare_pct = (rare_in_plt / rare_total * 100) if rare_total > 0 else 0

insights.append(t["i_rare_coloc"].format(
    in_plt=rare_in_plt, total=rare_total, pct=rare_pct,
))

ctc_total = int(np.nansum(np.asarray(RARE_CELL_DATA["CTC/CTM"], dtype=float)))
if ctc_total == 0:
    insights.append(t["i_ctc_negative"])

st.markdown("\n".join(f"- {s}" for s in insights))

summary_rows = []
for cell in ["PLT", "RBC", "WBC"]:
    for metric_suffix, metric_label in [("concentration", "Concentration"), ("fraction (%)", "Fraction (%)")]:
        matrix = np.array(DATA[f"{cell} {metric_suffix}"], dtype=float)
        for li, layer in enumerate(LAYERS):
            values = matrix[:, li]
            values = values[np.isfinite(values)]
            if len(values) == 0:
                continue
            mean_v = float(np.mean(values))
            sd_v = float(np.std(values, ddof=1)) if len(values) > 1 else np.nan
            cv_v = float(sd_v / mean_v * 100) if len(values) > 1 and mean_v != 0 else np.nan
            summary_rows.append({
                "Parameter": cell, "Measurement": metric_label, "Layer": layer,
                "N available": len(values), "Mean": mean_v,
                "Minimum": float(np.min(values)), "Maximum": float(np.max(values)),
                "SD": sd_v, "CV (%)": cv_v,
            })
summary_df = pd.DataFrame(summary_rows)

proportion_rows = []
for cell in ["PLT", "RBC", "WBC"]:
    matrix = np.array(DATA[f"{cell} fraction (%)"], dtype=float)
    means = np.nanmean(matrix, axis=0)
    for li, layer in enumerate(LAYERS):
        proportion_rows.append({"Parameter": cell, "Layer": layer,
                                "Mean fraction (%)": float(means[li])})
proportion_df = pd.DataFrame(proportion_rows)
enrichment_rows = []
for cell in ["PLT", "RBC", "WBC"]:
    subset = proportion_df[proportion_df["Parameter"] == cell]
    best = subset.loc[subset["Mean fraction (%)"].idxmax()]
    enrichment_rows.append({"Parameter": cell, "Highest mean-share layer": best["Layer"],
                            "Mean fraction (%)": best["Mean fraction (%)"]})
enrichment_df = pd.DataFrame(enrichment_rows)


with st.expander(t["stat_report_title"], expanded=False):
    st.caption(t["stat_report_cap"])
    st.markdown(t["stat_desc"])
    st.dataframe(summary_df, use_container_width=True, hide_index=True)
    st.markdown(t["stat_mean_dist"])
    st.dataframe(proportion_df.pivot(index="Layer", columns="Parameter", values="Mean fraction (%)"), use_container_width=True)
    st.markdown(t["stat_highest"])
    st.dataframe(enrichment_df, use_container_width=True, hide_index=True)

# =========================================================
# Section 4 · Data table and export
# =========================================================
st.markdown('<div id="section-4" style="scroll-margin-top: 80px;"></div>', unsafe_allow_html=True)
st.markdown(section_banner("💾", t["sec4"], "#C76D54", "#F2A788"), unsafe_allow_html=True)

with st.expander(t["exp_all"], expanded=False):
    st.dataframe(df, use_container_width=True, hide_index=True)

csv_all = df.to_csv(index=False).encode("utf-8-sig")
st.download_button(
    t["dl_all"],
    data=csv_all,
    file_name="dbCBC_seven_day_cell_fraction_data.csv",
    mime="text/csv"
)

plot_df_export = st.session_state.get("comparison_export_df", pd.DataFrame(columns=["Date", "Series", "Value"]))
group_df = plot_df_export.copy()

if not plot_df_export.empty:
    csv_filtered = plot_df_export.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        t["dl_cur"],
        data=csv_filtered,
        file_name="dbCBC_selected_comparison.csv",
        mime="text/csv"
    )

try:
    excel_buffer = io.BytesIO()
    with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Layer-level data", index=False)
        pd.DataFrame([{k: v for k, v in SAMPLE_INFO.items() if k != "sex_key"}]) \
            .to_excel(writer, sheet_name="Sample information", index=False)
        summary_df.to_excel(writer, sheet_name="Statistics", index=False)
        proportion_df.to_excel(writer, sheet_name="Mean proportions", index=False)
        enrichment_df.to_excel(writer, sheet_name="Highest mean share", index=False)
        group_df.to_excel(writer, sheet_name="Grouped comparison", index=False)
        pd.DataFrame({"Date": DATES, **DAILY_TOTALS}).to_excel(
            writer, sheet_name="Daily totals", index=False
        )
    excel_buffer.seek(0)
    st.download_button(
        {"en": "⬇ Download complete dbCBC report (Excel)",
         "ja": "⬇ dbCBC 完全分析レポートをダウンロード (Excel)",
         "zh": "⬇ 下载完整 dbCBC 分析报告 (Excel)"}[lang],
        data=excel_buffer.getvalue(),
        file_name="dbCBC_analysis_report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
except (ImportError, ModuleNotFoundError):
    st.warning(
        {"en": "Excel export is temporarily unavailable because openpyxl is not installed. Add openpyxl>=3.1.5 to requirements.txt, then redeploy.",
         "ja": "openpyxl がインストールされていないため、Excel 出力は一時的に利用できません。requirements.txt に openpyxl>=3.1.5 を追加して再デプロイしてください。",
         "zh": "由于尚未安装 openpyxl，Excel 导出暂不可用。请在 requirements.txt 中添加 openpyxl>=3.1.5 后重新部署。"}[lang]
    )

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.cidfonts import UnicodeCIDFont
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

    pdf_buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        pdf_buffer, pagesize=landscape(A4),
        rightMargin=28, leftMargin=28, topMargin=28, bottomMargin=28
    )
    styles = getSampleStyleSheet()

    if lang == "zh":
        pdf_font = "STSong-Light"
    elif lang == "ja":
        pdf_font = "HeiseiMin-W3"
    else:
        pdf_font = "Helvetica"

    if lang in ("zh", "ja"):
        pdfmetrics.registerFont(UnicodeCIDFont(pdf_font))
    for style_name in ("Title", "Normal", "Heading2"):
        styles[style_name].fontName = pdf_font

    sex_text = t["sex_male"] if SAMPLE_INFO["sex_key"] == "male" else t["sex_female"]

    story = [
        Paragraph({"en": "dbCBC Analysis Report", "ja": "dbCBC 分析レポート", "zh": "dbCBC 分析报告"}[lang], styles["Title"]),
        Paragraph({"en": "Seven experimental dates · Eight centrifugation fractions · Donor ID: WZQ",
                   "ja": "7 日間の実験 · 8 つの遠心分画 · ドナー ID: WZQ",
                   "zh": "7 个实验日期 · 8 个离心分层 · 样本编号：WZQ"}[lang], styles["Normal"]),
        Paragraph({
            "en": f"Age: {SAMPLE_INFO['age']} · Sex: {sex_text} · Hct: {SAMPLE_INFO['hct']} · Received: {SAMPLE_INFO['received_datetime']}",
            "ja": f"年齢：{SAMPLE_INFO['age']} · 性別：{sex_text} · Hct：{SAMPLE_INFO['hct']} · 受領：{SAMPLE_INFO['received_datetime']}",
            "zh": f"年龄：{SAMPLE_INFO['age']} · 性别：{sex_text} · Hct：{SAMPLE_INFO['hct']} · 接收时间：{SAMPLE_INFO['received_datetime']}"
        }[lang], styles["Normal"]),
        Spacer(1, 12),
        Paragraph({"en": "Daily total counts", "ja": "日別総カウント", "zh": "每日总量"}[lang], styles["Heading2"]),
    ]

    daily_table_data = [["Date", "PLT (×10³)", "RBC (×10⁶)", "WBC (×10³)"]]
    for i, date in enumerate(DATES):
        daily_table_data.append([
            date,
            f"{DAILY_TOTALS['PLT'][i]:,.0f}",
            f"{DAILY_TOTALS['RBC'][i]:,.1f}",
            f"{DAILY_TOTALS['WBC'][i]:,.1f}",
        ])
    daily_table = Table(daily_table_data, repeatRows=1)
    daily_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF4")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 6),
        ("FONTNAME", (0, 0), (-1, -1), pdf_font),
    ]))
    story += [daily_table, Spacer(1, 14),
              Paragraph({"en": "Descriptive statistics", "ja": "記述統計", "zh": "描述性统计"}[lang], styles["Heading2"])]

    pdf_table_data = [["Parameter", "Measurement", "Layer", "N", "Mean", "Min", "Max", "SD", "CV (%)"]]
    for _, row in summary_df.iterrows():
        pdf_table_data.append([
            row["Parameter"], row["Measurement"], row["Layer"], str(row["N available"]),
            f"{row['Mean']:.3g}", f"{row['Minimum']:.3g}", f"{row['Maximum']:.3g}",
            "NA" if pd.isna(row["SD"]) else f"{row['SD']:.3g}",
            "NA" if pd.isna(row["CV (%)"]) else f"{row['CV (%)']:.1f}",
        ])
    stats_table = Table(pdf_table_data, repeatRows=1)
    stats_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF4")),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("PADDING", (0, 0), (-1, -1), 4),
        ("FONTNAME", (0, 0), (-1, -1), pdf_font),
    ]))
    story.append(stats_table)

    story += [Spacer(1, 12),
              Paragraph({"en": "Mean layer distribution (%)", "ja": "分画ごとの平均分布 (%)",
                         "zh": "各分层平均分布比例 (%)"}[lang], styles["Heading2"])]
    prop_pivot = proportion_df.pivot(index="Layer", columns="Parameter", values="Mean fraction (%)").reset_index()
    prop_data = [list(prop_pivot.columns)] + [
        [row[c] if c == "Layer" else f"{row[c]:.2f}" for c in prop_pivot.columns]
        for _, row in prop_pivot.iterrows()
    ]
    prop_table = Table(prop_data, repeatRows=1)
    prop_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF4")),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 5),
        ("FONTNAME", (0, 0), (-1, -1), pdf_font),
    ]))
    story.append(prop_table)

    story += [Spacer(1, 10),
              Paragraph({"en": "Highest mean-share layer", "ja": "平均シェアが最大の分画",
                         "zh": "平均占比最高的分层"}[lang], styles["Heading2"])]
    enrich_data = [list(enrichment_df.columns)] + [
        [row[c] if c != "Mean fraction (%)" else f"{row[c]:.2f}" for c in enrichment_df.columns]
        for _, row in enrichment_df.iterrows()
    ]
    enrich_table = Table(enrich_data, repeatRows=1)
    enrich_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF4")),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 5),
        ("FONTNAME", (0, 0), (-1, -1), pdf_font),
    ]))
    story.append(enrich_table)

    story += [Spacer(1, 12),
              Paragraph({"en": "Rare cell and other findings", "ja": "希少細胞・その他の所見",
                         "zh": "稀有细胞与其他发现"}[lang], styles["Heading2"])]
    rare_pdf_data = [["Date", "Fraction", "PLAs", "Microemboli", "CTC/CTM", "PLT Aggregates"]]
    for di, date in enumerate(DATES):
        for li, layer in enumerate(LAYERS):
            rare_pdf_data.append([
                date, layer,
                str(RARE_CELL_DATA["PLAs"][di][li]),
                str(RARE_CELL_DATA["Microemboli"][di][li]),
                str(RARE_CELL_DATA["CTC/CTM"][di][li]),
                str(OTHER_DATA["PLT Aggregates"][di][li]),
            ])
    rare_pdf_table = Table(rare_pdf_data, repeatRows=1)
    rare_pdf_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF4")),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("PADDING", (0, 0), (-1, -1), 4),
        ("FONTNAME", (0, 0), (-1, -1), pdf_font),
    ]))
    story.append(rare_pdf_table)

    doc.build(story)
    pdf_buffer.seek(0)
    st.download_button(
        {"en": "⬇ Download dbCBC summary (PDF)",
         "ja": "⬇ dbCBC サマリーをダウンロード (PDF)",
         "zh": "⬇ 下载 dbCBC 汇总报告 (PDF)"}[lang],
        data=pdf_buffer.getvalue(),
        file_name="dbCBC_analysis_summary.pdf",
        mime="application/pdf"
    )

except ImportError:
    st.info(
        {"en": "PDF export requires reportlab. Add reportlab to requirements.txt and redeploy to enable PDF downloads.",
         "ja": "PDF 出力には reportlab が必要です。requirements.txt に reportlab を追加して再デプロイしてください。",
         "zh": "PDF 导出需要 reportlab。请在 requirements.txt 中添加 reportlab 并重新部署。"}[lang]
    )

# =========================================================
# Data notes
# =========================================================
with st.expander(t["notes"]):
    st.markdown(t["notes_body"])