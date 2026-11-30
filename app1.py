import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(
    page_title="dbCBC · Cell Fraction Analysis Dashboard",
    page_icon="🧫",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------
# 1. Data transcribed from the seven supplied report images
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
    # 11/17 dashes are kept as missing values (None); explicit "Not detected" is 0.
    "PLA / Cluster count": [
        [0, 0, None, 5, None, None, 0, 0],
        [0, 0, 1, 3, 4, 0, 0, 0],
        [0, 0, 1, 6, 1, 0, 0, 0],
        [0, 0, 0, 4, 2, 0, 0, 0],
        [0, 0, 0, 5, 0, 0, 0, 0],
        [0, 0, 0, 5, 0, 0, 0, 0],
        [0, 0, 0, 3, 0, 0, 0, 0],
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
    "PLA / Cluster count": "count",
}

# -----------------------------
# 2. Build tidy data table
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
        row["PLT amount (×10³ cells)"] = DATA["PLT concentration"][di][li] * VOLUMES[layer]
        row["RBC amount (×10⁶ cells)"] = DATA["RBC concentration"][di][li] * VOLUMES[layer]
        row["WBC amount (×10³ cells)"] = DATA["WBC concentration"][di][li] * VOLUMES[layer]
        records.append(row)

df = pd.DataFrame(records)

# -----------------------------
# 3. Styling and reusable charts
# -----------------------------
st.markdown("""
<style>
.block-container {padding-top: 1.7rem; padding-bottom: 2.5rem; max-width: 1600px;}
[data-testid="stMetric"] {background: #f5f8fa; padding: 12px 14px; border-radius: 10px;}
.small-note {color: #667085; font-size: 0.88rem;}
</style>
""", unsafe_allow_html=True)

st.title("🧫 dbCBC — Cell Fraction Analysis Dashboard")
st.caption(
    "Seven-day experimental overview · Eight centrifugation fractions · Donor ID: WZQ"
)
st.markdown(
    "This dashboard presents the complete **dbCBC** dataset first. Use the interactive controls below "
    "to compare selected cell parameters, fractions, and dates."
)

# KPI cards use the latest date, matching the latest report.
st.markdown(
    '<p class="small-note">KPI cards below show the most recent experiment day (<b>30 Nov</b>), '
    'matching the latest source report. Use the comparison section to explore other dates.</p>',
    unsafe_allow_html=True,
)
k1, k2, k3, k4 = st.columns(4)
k1.metric("PLT total · 30 Nov (×10³)", f"{DAILY_TOTALS['PLT'][-1]:,.0f}")
k2.metric("RBC total · 30 Nov (×10⁶)", f"{DAILY_TOTALS['RBC'][-1]:,.1f}")
k3.metric("WBC total · 30 Nov (×10³)", f"{DAILY_TOTALS['WBC'][-1]:,.0f}")
k4.metric(
    "Experiment day", "7 / 7",
    help="These KPI cards show data from day 7 of 7 (30 Nov), the latest experiment day."
)

st.divider()
st.header("1. Complete data overview")
st.caption("Each heatmap shows all seven dates × eight fractions. Hover over a cell to inspect its value.")

heatmap_specs = [
    ("PLT concentration", "PLT concentration (×10³/μL)", "Blues"),
    ("PLT fraction (%)", "PLT fraction of total (%)", "Blues"),
    ("RBC concentration", "RBC concentration (×10⁶/μL)", "Reds"),
    ("RBC fraction (%)", "RBC fraction of total (%)", "Reds"),
    ("WBC concentration", "WBC concentration (×10³/μL)", "Greens"),
    ("WBC fraction (%)", "WBC fraction of total (%)", "Greens"),
    ("PLA / Cluster count", "PLA / Cluster count", "Purples"),
]

for start in [0, 2, 4]:
    left, right = st.columns(2)
    for col, spec in zip([left, right], heatmap_specs[start:start+2]):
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
            # Add numeric labels; missing values remain blank.
            for yi, row in enumerate(matrix):
                for xi, val in enumerate(row):
                    if np.isfinite(val):
                        label = f"{val:.2f}" if metric.startswith("RBC") or metric.startswith("WBC") else f"{val:g}"
                        fig.add_annotation(
                            x=LAYERS[xi], y=DATES[yi][5:], text=label,
                            showarrow=False, font=dict(size=8, color="#17202a")
                        )
            st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})

# Last heatmap full width
metric, title, colorscale = heatmap_specs[-1]
matrix = np.array(DATA[metric], dtype=float)
fig = go.Figure(data=go.Heatmap(
    z=matrix, x=LAYERS, y=[d[5:] for d in DATES], colorscale=colorscale,
    colorbar=dict(title="count", thickness=12),
    hovertemplate="Date: %{y}<br>Fraction: %{x}<br>Count: %{z}<extra></extra>",
    zmin=0
))
fig.update_layout(title=title, height=300, margin=dict(l=55, r=20, t=50, b=85),
                  xaxis=dict(tickangle=-35, title="Fraction"),
                  yaxis=dict(title="Date", autorange="reversed"))
for yi, row in enumerate(matrix):
    for xi, val in enumerate(row):
        if np.isfinite(val):
            fig.add_annotation(x=LAYERS[xi], y=DATES[yi][5:], text=f"{val:g}",
                               showarrow=False, font=dict(size=9, color="#17202a"))
st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})

# -----------------------------
# Daily total cell counts (now with PLA / Cluster)
# -----------------------------
st.subheader("Daily total cell counts")
st.caption(
    "PLT / RBC / WBC / PLA totals are transcribed from the total rows of the source reports."
)
# PLA / Cluster daily total = sum of the eight fractions, NaN-safe.
# Convert each row to a float array first so None becomes np.nan,
# because np.nansum does NOT skip None on object arrays.
pla_daily_total = [
    float(np.nansum(np.array(row, dtype=float)))
    for row in DATA["PLA / Cluster count"]
]

total_specs = [
    ("PLT", DAILY_TOTALS["PLT"], "#247BA0", "PLT daily total (×10³)"),
    ("RBC", DAILY_TOTALS["RBC"], "#C76D54", "RBC daily total (×10⁶)"),
    ("WBC", DAILY_TOTALS["WBC"], "#329B78", "WBC daily total (×10³)"),
    ("PLA / Cluster", pla_daily_total, "#7B5EA7", "PLA / Cluster daily total (count)"),
]
total_cols = st.columns(4)
for col, (cell, vals, color, title) in zip(total_cols, total_specs):
    fig = px.line(
        pd.DataFrame({"Date": [d[5:] for d in DATES], "Total": vals}),
        x="Date", y="Total", markers=True, title=title
    )
    fig.update_traces(line=dict(color=color, width=3), marker=dict(size=8))
    fig.update_layout(height=280, margin=dict(l=15, r=15, t=55, b=25))
    col.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})

st.divider()
st.header("2. Interactive comparison")
st.caption("All data are shown above by default. Change the controls below to focus on the comparison you want.")

c1, c2, c3 = st.columns([1.15, 1.2, 1.5])
with c1:
    parameter = st.selectbox(
        "Cell parameter",
        ["PLT", "RBC", "WBC", "PLA / Cluster"],
        index=0
    )
with c2:
    if parameter == "PLA / Cluster":
        measure = "Count"
        st.selectbox(
            "Measurement", ["Count"], disabled=True,
            help="PLA / Cluster is reported as a raw count only, so no unit conversion is applied."
        )
    else:
        measure = st.selectbox(
            "Measurement",
            ["Concentration", "Fraction (%)", "Layer amount"],
            index=0,
            key=f"measure_{parameter}",
            help=(
                "Concentration = cells per μL of that layer. "
                "Fraction (%) = share of the day's total cells found in that layer. "
                "Layer amount = absolute cells in that layer = concentration × layer volume."
            )
        )
with c3:
    selected_dates = st.multiselect("Dates", DATES, default=DATES, format_func=lambda x: x[5:])

layer_options = st.multiselect("Fractions / layers", LAYERS, default=LAYERS)

if parameter == "PLA / Cluster":
    selected_metric = "PLA / Cluster count"
    y_unit = "count"
    amount_mode = False
elif measure == "Concentration":
    selected_metric = f"{parameter} concentration"
    y_unit = UNITS[selected_metric]
    amount_mode = False
elif measure == "Fraction (%)":
    selected_metric = f"{parameter} fraction (%)"
    y_unit = "%"
    amount_mode = False
else:
    selected_metric = f"{parameter} amount (×10³ cells)" if parameter in ["PLT", "WBC"] else "RBC amount (×10⁶ cells)"
    y_unit = "×10⁶ cells" if parameter == "RBC" else "×10³ cells"
    amount_mode = True

plot_rows = []
for date in selected_dates:
    di = DATES.index(date)
    for layer in layer_options:
        li = LAYERS.index(layer)
        if amount_mode:
            val = df[(df["Date"] == date) & (df["Layer"] == layer)][selected_metric].iloc[0]
        else:
            val = DATA[selected_metric][di][li]
        plot_rows.append({"Date": date[5:], "Layer": layer, "Value": val})
plot_df = pd.DataFrame(plot_rows)

if plot_df.empty:
    st.info("Select at least one date and one fraction to display the comparison.")
else:
    fig = px.line(
        plot_df, x="Date", y="Value", color="Layer", markers=True,
        category_orders={"Date": [d[5:] for d in DATES]},
        title=f"{parameter} · {measure if parameter != 'PLA / Cluster' else 'Count'}"
    )
    fig.update_layout(
        height=540,
        xaxis_title="Experimental date",
        yaxis_title=y_unit,
        hovermode="x unified",
        legend_title="Fraction",
        margin=dict(l=20, r=20, t=65, b=30),
    )
    fig.update_traces(line=dict(width=2.5), marker=dict(size=9))
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False})

    st.markdown("**Values in the current selection**")
    pivot = plot_df.pivot(index="Date", columns="Layer", values="Value").reindex([d[5:] for d in selected_dates])
    st.dataframe(pivot, use_container_width=True)

# -----------------------------
# 3. Automated insights
# -----------------------------
st.divider()
st.header("3. Automated insights")
st.caption(
    "These bullets are computed automatically from the data above. Treat them as starting points "
    "for interpretation, not clinical conclusions. Sampling note: the interval between 11-17 and 11-24 "
    "is 7 days while the others are 1–2 days. 11-17 serves as a baseline point and 11-24 to 11-30 as a "
    "denser monitoring segment; fitting a single line across all 7 points would be flattened by the gap, "
    "and if medication started during that gap, the window most likely to show an effect has no data."
)

insights = []

# 0) Process control — RBC stability supports workflow reliability
rbc_daily_cv = np.std(DAILY_TOTALS["RBC"], ddof=1) / np.mean(DAILY_TOTALS["RBC"]) * 100
rbc1 = np.array([row[6] for row in DATA["RBC concentration"]], dtype=float)
rbc2 = np.array([row[7] for row in DATA["RBC concentration"]], dtype=float)
rbc_all = np.concatenate([rbc1, rbc2])
insights.append(
    f"**Process control (RBC stability)**: RBC daily-total CV is {rbc_daily_cv:.1f}%, and RBC concentration "
    f"in RBC 1/2 stays within {rbc_all.min():.2f}–{rbc_all.max():.2f} ×10⁶/μL. Red cells are little affected "
    "by short-term medication, so this stability supports that the collection, centrifugation and counting "
    "workflow itself was reliable — the changes seen in PLT/WBC are therefore less likely to be workflow noise."
)

# 1) Layer distribution — one sentence per cell type
for cell, plain in [("PLT", "Platelets"), ("RBC", "Red blood cells"), ("WBC", "White blood cells")]:
    m = np.array(DATA[f"{cell} fraction (%)"], dtype=float)
    mean_by_layer = np.nanmean(m, axis=0)
    order = np.argsort(mean_by_layer)[::-1]
    insights.append(
        f"**{plain}**: {LAYERS[order[0]]} carries the largest share "
        f"({mean_by_layer[order[0]]:.1f}% on average over the 7 days), followed by "
        f"{LAYERS[order[1]]} ({mean_by_layer[order[1]]:.1f}%)."
    )

# PLA share (count-based, missing values skipped, not counted as zero)
pla = np.array(DATA["PLA / Cluster count"], dtype=float)
pla_by_layer = np.nansum(pla, axis=0)
pla_total = pla_by_layer.sum()
if pla_total > 0:
    pla_share = pla_by_layer / pla_total * 100
    order = np.argsort(pla_share)[::-1]
    insights.append(
        f"**PLA / clusters**: {LAYERS[order[0]]} accounts for the largest share of total counts "
        f"({pla_share[order[0]]:.1f}%), followed by {LAYERS[order[1]]} ({pla_share[order[1]]:.1f}%)."
    )

# 2) PLT distribution shift: Buffycoat 2 -> Buffycoat 3
plt_frac = np.array(DATA["PLT fraction (%)"], dtype=float)
bc2 = plt_frac[:, 3]
bc3 = plt_frac[:, 4]
insights.append(
    f"**PLT distribution shift**: Buffycoat 2's share of platelets fell from {bc2[0]:.2f}% to {bc2[-1]:.2f}% "
    f"(≈{bc2[-1] - bc2[0]:+.1f} pp), while Buffycoat 3 rose from {bc3[0]:.2f}% to {bc3[-1]:.2f}%. "
    "This is the clearest distribution drift over the 7 days. It may reflect a change in platelet density or "
    "in aggregation state that moves the platelets downward during centrifugation — a hypothesis to verify, "
    "since the current data cannot distinguish the two causes."
)

# 3) PLT vs PLA decoupling in Buffycoat 2
plt_bc2 = np.array([row[3] for row in DATA["PLT concentration"]], dtype=float)
pla_bc2 = [row[3] for row in DATA["PLA / Cluster count"]]
pla_bc2_txt = ", ".join("NA" if v is None else str(v) for v in pla_bc2)
insights.append(
    f"**PLT vs PLA decoupling in Buffycoat 2**: PLT concentration fell from {plt_bc2[0]:.0f} to "
    f"{plt_bc2[-1]:.0f} ×10³/μL, but the PLA / cluster counts were {pla_bc2_txt} — no corresponding decline. "
    "Put another way: fewer platelets, but not fewer aggregates. This tentatively suggests that the aggregation "
    "tendency per platelet may be increasing, but with n = 7, small integer counts (3–6) and no replicate "
    "measurement, this is hypothesis-generating only."
)

# 4) Day-to-day variability — concentration only (so layer-volume differences do not distort it)
cv_rows = []
for cell in ["PLT", "RBC", "WBC"]:
    m = np.array(DATA[f"{cell} concentration"], dtype=float)
    for li, layer in enumerate(LAYERS):
        col = m[:, li]
        mean = np.nanmean(col)
        if mean == 0 or not np.isfinite(mean):
            continue
        cv = np.nanstd(col, ddof=1) / mean * 100
        cv_rows.append((cell, layer, cv, np.nanmin(col), np.nanmax(col)))
cv_rows.sort(key=lambda r: r[2], reverse=True)
top = cv_rows[:4]
insights.append(
    "**Day-to-day variability (CV of concentration, top 4)**: "
    + "; ".join(
        f"{c} in {l} (CV {v:.1f}%, {lo:.2f}–{hi:.2f})"
        for c, l, v, lo, hi in top
    )
    + ". Measured on concentration so that differences in layer volume do not distort the comparison."
)

# 5) PLT trend in Buffycoat 2 — per sampling session, with explicit rebound note
slope = np.polyfit(np.arange(len(DATES)), plt_bc2, 1)[0]
rebounds = [
    (DATES[i][5:], plt_bc2[i])
    for i in range(1, len(plt_bc2)) if plt_bc2[i] > plt_bc2[i - 1]
]
rebound_txt = ""
if rebounds:
    rebound_txt = " It is not monotonic — it rebounded to " + ", ".join(
        f"{v:.0f} on {d}" for d, v in rebounds
    ) + "."
insights.append(
    f"**PLT in Buffycoat 2** fell overall from {plt_bc2[0]:.0f} to {plt_bc2[-1]:.0f} ×10³/μL "
    f"(≈{slope:+.0f} per sampling session).{rebound_txt} "
    "This kind of trend may reflect handling time or sample age and is worth checking."
)

# 6) Buffycoat 2 composition — tentative wording
rbc_bc2 = np.array([row[3] for row in DATA["RBC concentration"]], dtype=float)
wbc_bc2 = np.array([row[3] for row in DATA["WBC concentration"]], dtype=float)
insights.append(
    f"**Buffycoat 2 composition**: mean RBC {rbc_bc2.mean():.2f} ×10⁶/μL vs WBC {wbc_bc2.mean():.1f} ×10³/μL. "
    "The much higher RBC level suggests that red cells may be carried over into the buffycoat, "
    "so buffycoat purity could be affected by residual red-cell contamination."
)

st.markdown("\n".join(f"- {s}" for s in insights))

# -----------------------------
# 4. Data table and export
# -----------------------------
st.divider()
st.header("4. Data table and export")
with st.expander("Show all seven days × eight fractions", expanded=False):
    st.dataframe(df, use_container_width=True, hide_index=True)

csv_all = df.to_csv(index=False).encode("utf-8-sig")
st.download_button(
    "⬇ Download complete layer-level dataset (CSV)",
    data=csv_all,
    file_name="dbCBC_seven_day_cell_fraction_data.csv",
    mime="text/csv"
)

if not plot_df.empty:
    csv_filtered = plot_df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "⬇ Download current comparison (CSV)",
        data=csv_filtered,
        file_name="dbCBC_selected_comparison.csv",
        mime="text/csv"
    )

with st.expander("Data notes and interpretation"):
    st.markdown("""
    - Layer volumes used: Plasma 1/2 = 500 μL each; Buffycoat 1–4 = 50 μL each; RBC 1/2 = 400 μL each.
    - Explicit `Not detected` entries are represented as zero.
    - **Layer amount** = concentration × layer volume, i.e. the absolute cell count in that layer (scaled ×10³ or ×10⁶ cells).
    """)

st.caption("dbCBC · Cell Fraction Analysis Dashboard · Built with Python, Streamlit and Plotly")