import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Dashboard Pelabuhan Indonesia",
    page_icon="🚢",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Color Palette: "2 Dekat, 1 Kontras" (Royal Ocean Blue, Marine Teal, Coral)
# ---------------------------------------------------------------------------
NAVY = "#0F2D5C"
BLUE = "#1D4ED8"
CYAN = "#0284C7"
TEAL = "#0D9488"
TEAL_LIGHT = "#14B8A6"
BLUE_LIGHT = "#3B82F6"
CORAL = "#F97316"
CORAL_LIGHT = "#FB923C"
AMBER = "#F59E0B"
RED = "#DC2626"
TEXT = "#0F172A"
MUTED = "#64748B"
BORDER = "#CBD5E1"
BG = "#F1F5F9"
CARD_BG = "#FFFFFF"

CARGO_ORDER = ["Dry Bulk", "Tanker", "Container", "General Cargo", "Ro-Ro"]
CARGO_COLORS = {
    "Dry Bulk": CORAL,
    "Tanker": CYAN,
    "Container": BLUE,
    "General Cargo": TEAL,
    "Ro-Ro": AMBER,
}
ISLAND_COLORS = {
    "Kalimantan": BLUE,
    "Jawa": CORAL,
    "Sumatera": TEAL,
    "Sulawesi": AMBER,
    "Offshore": CYAN,
    "Papua": TEAL_LIGHT,
    "Maluku": BLUE_LIGHT,
    "Bali & Nusa Tenggara": CORAL_LIGHT,
}

# ---------------------------------------------------------------------------
# Custom CSS (matches Power BI layout cleanly & hides default Streamlit chrome)
# ---------------------------------------------------------------------------
st.markdown(
    f"""
    <style>
        .stApp {{
            background-color: {BG};
            color: {TEXT};
        }}
        .block-container {{
            padding-top: 1rem;
            padding-bottom: 1.5rem;
            padding-left: 1.4rem;
            padding-right: 1.4rem;
            max-width: 100%;
        }}
        header[data-testid="stHeader"] {{
            background: transparent;
            height: 0.5rem;
        }}
        #MainMenu, footer {{
            visibility: hidden;
        }}
        .hero-banner {{
            background-color: {NAVY};
            border: 2px solid {TEAL};
            border-radius: 12px;
            padding: 16px 24px;
            margin-bottom: 12px;
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
        }}
        .hero-title {{
            color: #FFFFFF;
            font-size: 1.32rem;
            font-weight: 700;
            letter-spacing: 0.01em;
            margin: 0;
            line-height: 1.25;
        }}
        .hero-sub {{
            color: #CBD5E1;
            font-size: 0.85rem;
            margin: 4px 0 0 0;
        }}
        .kpi-card {{
            background: {CARD_BG};
            border: 1px solid {BORDER};
            border-radius: 10px;
            padding: 12px 16px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
            margin-bottom: 10px;
            min-height: 86px;
            display: flex;
            flex-direction: column;
            justify-content: center;
        }}
        .kpi-label {{
            font-size: 0.78rem;
            color: #475569;
            font-weight: 500;
            margin-bottom: 4px;
        }}
        .kpi-value {{
            font-size: 1.55rem;
            font-weight: 700;
            line-height: 1.15;
        }}
        .kpi-row-pair {{
            display: flex;
            align-items: flex-end;
            justify-content: space-between;
            gap: 12px;
        }}
        .kpi-sub-val {{
            font-size: 1.15rem;
            font-weight: 700;
            line-height: 1.15;
        }}
        .chart-title {{
            font-size: 0.98rem;
            font-weight: 700;
            color: {TEXT};
            margin: 0 0 2px 0;
        }}
        .chart-sub {{
            font-size: 0.78rem;
            color: {MUTED};
            margin: 0 0 8px 0;
        }}
        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background: {CARD_BG};
            border: 1px solid {BORDER};
            border-radius: 10px;
            padding: 12px 16px 8px 16px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
        }}
        div[data-testid="stRadio"] > div {{
            flex-direction: row;
            gap: 8px;
            flex-wrap: wrap;
        }}
        div[data-testid="stRadio"] label {{
            background: {CARD_BG};
            border: 1px solid {BORDER};
            border-radius: 8px;
            padding: 6px 14px;
            font-weight: 600;
            font-size: 0.85rem;
            cursor: pointer;
            transition: all 0.15s ease;
        }}
        div[data-testid="stRadio"] label:has(input:checked) {{
            background: {TEAL};
            border-color: {TEAL};
            color: #FFFFFF;
        }}
        div[data-testid="stRadio"] label:has(input:checked) p {{
            color: #FFFFFF !important;
        }}
        div[data-testid="stRadio"] input {{
            display: none;
        }}
        .stMultiSelect label p {{
            font-size: 0.82rem;
            font-weight: 700;
            color: {NAVY};
        }}
        div[data-testid="stMultiSelect"] > div {{
            background-color: {CARD_BG};
            border-radius: 8px;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Data Loading (Cached in memory from Zstd-compressed Parquet)
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_data():
    base = os.path.dirname(os.path.abspath(__file__))
    fact = pd.read_parquet(os.path.join(base, "data", "fact_port_activity.parquet"))
    dim_port = pd.read_csv(os.path.join(base, "data", "dim_port.csv"))

    fact["Date"] = pd.to_datetime(fact["Date"])
    fact["Year"] = fact["Date"].dt.year
    fact["Status_Tahun"] = fact["Year"].apply(
        lambda y: "2026 (YTD s.d. 20 Nov)" if y == 2026 else str(y)
    )
    fact["Quarter"] = fact["Year"].astype(str) + " Q" + fact["Date"].dt.quarter.astype(str)
    fact["Year_Month"] = fact["Date"].dt.strftime("%Y-%m")
    fact["Total_Ton"] = fact["Export_Ton"] + fact["Import_Ton"]

    # Join small dimension columns once (101 rows -> instant merge!)
    df = fact.merge(
        dim_port[["portid", "portname", "Provinsi", "Pulau", "Tipe_Lokasi"]],
        on="portid",
        how="left",
    )

    # Full calendar months per Status_Tahun (95 months total: 12*7 + 11 in 2026)
    all_dates = pd.date_range("2019-01-01", "2026-11-20", freq="D")
    dim_date = pd.DataFrame({"Date": all_dates})
    dim_date["Year"] = dim_date["Date"].dt.year
    dim_date["Status_Tahun"] = dim_date["Year"].apply(
        lambda y: "2026 (YTD s.d. 20 Nov)" if y == 2026 else str(y)
    )
    dim_date["Year_Month"] = dim_date["Date"].dt.strftime("%Y-%m")
    months_per_status = dim_date.groupby("Status_Tahun")["Year_Month"].nunique().to_dict()
    status_order = sorted(months_per_status.keys())
    return df, dim_port, months_per_status, status_order


df_all, dim_port, months_per_status, status_order = load_data()


# ---------------------------------------------------------------------------
# Formatting Helpers
# ---------------------------------------------------------------------------
def fmt_short(val: float, dec: int = 2) -> str:
    sign = "-" if val < 0 else ""
    av = abs(val)
    if av >= 1e9:
        return f"{sign}{av / 1e9:.{dec}f}bn"
    if av >= 1e6:
        return f"{sign}{av / 1e6:.{dec}f}M"
    if av >= 1e3:
        return f"{sign}{av / 1e3:.1f}K"
    return f"{sign}{av:,.0f}"


def fmt_millions(val: float) -> str:
    return f"{val / 1e6:.1f}M"


def fmt_int(val: float) -> str:
    return f"{int(round(val)):,}"


def render_kpi(label: str, value: str, accent: str):
    st.markdown(
        f"""
        <div class="kpi-card" style="border-left: 5px solid {accent};">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value" style="color: {accent};">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_cargo_kpi(name: str, vol_str: str, share_str: str, accent: str):
    st.markdown(
        f"""
        <div class="kpi-card" style="border-left: 5px solid {accent};">
            <div class="kpi-row-pair">
                <div>
                    <div class="kpi-label">{name} (Ton)</div>
                    <div class="kpi-sub-val" style="color: {accent};">{vol_str}</div>
                </div>
                <div style="text-align: right;">
                    <div class="kpi-label">Porsi</div>
                    <div class="kpi-sub-val" style="color: {accent};">{share_str}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_balance_col(val):
    if pd.isna(val):
        return ""
    if val < 0:
        return f"color: {RED}; font-weight: 600;"
    if val > 0:
        return f"color: {TEAL}; font-weight: 600;"
    return ""


def base_layout(height: int = 330, margin=None, show_legend: bool = True):
    return dict(
        height=height,
        margin=margin or dict(l=12, r=12, t=28, b=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Segoe UI, sans-serif", color=TEXT, size=11),
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            title_text="",
            font=dict(size=11),
        ),
        hoverlabel=dict(bgcolor="#FFFFFF", font_size=12, bordercolor=BORDER),
    )


# ---------------------------------------------------------------------------
# Synchronized Global State (Page + 4 Filters)
# ---------------------------------------------------------------------------
PAGE_SUBTITLES = {
    "Hal. 1: Ringkasan": "Ringkasan Eksekutif & Tren  |  IMF PortWatch (101 Pelabuhan, 1 Jan 2019 – 20 Nov 2026)",
    "Hal. 2: Muatan": "Perbandingan 5 Jenis Muatan  |  IMF PortWatch (101 Pelabuhan, 1 Jan 2019 – 20 Nov 2026)",
    "Hal. 3: Wilayah": "Persebaran Provinsi, Pelabuhan & Offshore  |  IMF PortWatch (101 Pelabuhan, 1 Jan 2019 – 20 Nov 2026)",
}

if "page" not in st.session_state:
    st.session_state["page"] = "Hal. 1: Ringkasan"

st.markdown(
    f"""
    <div class="hero-banner">
        <div>
            <p class="hero-title">DASHBOARD AKTIVITAS EKSPOR-IMPOR PELABUHAN INDONESIA</p>
            <p class="hero-sub">{PAGE_SUBTITLES[st.session_state['page']]}</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

nav_col, reset_col = st.columns([5, 1])
with nav_col:
    page = st.radio(
        "Navigasi Halaman",
        options=list(PAGE_SUBTITLES.keys()),
        key="page",
        horizontal=True,
        label_visibility="collapsed",
    )

# Initialize filter keys once so switching pages preserves selections
for fk in ("f_tahun", "f_muatan", "f_lokasi", "f_provinsi"):
    if fk not in st.session_state:
        st.session_state[fk] = []

with reset_col:
    has_filter = any(st.session_state[k] for k in ("f_tahun", "f_muatan", "f_lokasi", "f_provinsi"))
    if has_filter:
        if st.button("Reset Filter", width="stretch"):
            for fk in ("f_tahun", "f_muatan", "f_lokasi", "f_provinsi"):
                st.session_state[fk] = []
            st.rerun()

# 4 Synchronized Horizontal Filters
fc1, fc2, fc3, fc4 = st.columns(4)
with fc1:
    sel_tahun = st.multiselect("Periode Tahun", status_order, key="f_tahun", placeholder="Semua Tahun")
with fc2:
    sel_muatan = st.multiselect("Jenis Muatan", CARGO_ORDER, key="f_muatan", placeholder="Semua Muatan")
with fc3:
    sel_lokasi = st.multiselect(
        "Tipe Lokasi", sorted(dim_port["Tipe_Lokasi"].unique()), key="f_lokasi", placeholder="Darat & Offshore"
    )
with fc4:
    sel_prov = st.multiselect(
        "Provinsi / Wilayah", sorted(dim_port["Provinsi"].unique()), key="f_provinsi", placeholder="Semua Provinsi"
    )

# Apply filters
df = df_all
dim_f = dim_port
if sel_tahun:
    df = df[df["Status_Tahun"].isin(sel_tahun)]
    active_months = sum(months_per_status[t] for t in sel_tahun)
else:
    active_months = sum(months_per_status.values())  # 95 months

if sel_muatan:
    df = df[df["Jenis_Muatan"].isin(sel_muatan)]
if sel_lokasi:
    df = df[df["Tipe_Lokasi"].isin(sel_lokasi)]
    dim_f = dim_f[dim_f["Tipe_Lokasi"].isin(sel_lokasi)]
if sel_prov:
    df = df[df["Provinsi"].isin(sel_prov)]
    dim_f = dim_f[dim_f["Provinsi"].isin(sel_prov)]

if df.empty:
    st.warning("Tidak ada data yang cocok dengan kombinasi filter saat ini.")
    st.stop()


# ===========================================================================
# HALAMAN 1: RINGKASAN
# ===========================================================================
if page == "Hal. 1: Ringkasan":
    total_calls = df["Port_Calls"].sum()
    total_exp = df["Export_Ton"].sum()
    total_imp = df["Import_Ton"].sum()
    total_vol = total_exp + total_imp
    neraca = total_exp - total_imp
    avg_monthly = total_vol / max(active_months, 1)

    k1, k2, k3, k4, k5, k6 = st.columns(6)
    with k1:
        render_kpi("Total Port Calls", fmt_int(total_calls), NAVY)
    with k2:
        render_kpi("Total Export (Ton)", fmt_short(total_exp), BLUE)
    with k3:
        render_kpi("Total Import (Ton)", fmt_short(total_imp), CORAL)
    with k4:
        render_kpi("Total Volume (Ton)", fmt_short(total_vol), TEAL)
    with k5:
        render_kpi("Neraca Volume (Ton)", fmt_short(neraca), TEAL if neraca >= 0 else RED)
    with k6:
        render_kpi("Rata-rata Volume Bulanan (Ton)", fmt_short(avg_monthly), CYAN)

    r1c1, r1c2 = st.columns([2, 1])
    with r1c1:
        with st.container(border=True):
            hc1, hc2 = st.columns([3, 1.3])
            with hc1:
                st.markdown('<p class="chart-title">Tren Ekspor vs Impor</p>', unsafe_allow_html=True)
                st.markdown('<p class="chart-sub">Catatan: data 2026 YTD s.d. 20 Nov</p>', unsafe_allow_html=True)
            with hc2:
                grain = st.selectbox(
                    "Tingkat Waktu",
                    ["Tahun", "Kuartal", "Bulan"],
                    label_visibility="collapsed",
                    key="p1_grain",
                )
            gcol = {"Tahun": "Status_Tahun", "Kuartal": "Quarter", "Bulan": "Year_Month"}[grain]
            trend = (
                df.groupby(gcol, observed=True)[["Export_Ton", "Import_Ton", "Port_Calls"]]
                .sum()
                .reset_index()
                .sort_values(gcol)
            )
            fig_line = go.Figure()
            fig_line.add_trace(
                go.Scatter(
                    x=trend[gcol],
                    y=trend["Export_Ton"],
                    name="Total Export (Ton)",
                    mode="lines+markers+text" if grain == "Tahun" else "lines+markers",
                    text=[fmt_short(v) for v in trend["Export_Ton"]] if grain == "Tahun" else None,
                    textposition="top center",
                    textfont=dict(size=10, color=TEXT),
                    line=dict(color=BLUE, width=3),
                    marker=dict(size=7 if grain == "Tahun" else 4, color=BLUE),
                    hovertemplate="%{x}<br>Ekspor: %{y:,.0f} ton<extra></extra>",
                )
            )
            fig_line.add_trace(
                go.Scatter(
                    x=trend[gcol],
                    y=trend["Import_Ton"],
                    name="Total Import (Ton)",
                    mode="lines+markers+text" if grain == "Tahun" else "lines+markers",
                    text=[fmt_short(v) for v in trend["Import_Ton"]] if grain == "Tahun" else None,
                    textposition="bottom center",
                    textfont=dict(size=10, color=TEXT),
                    line=dict(color=CORAL, width=3),
                    marker=dict(size=7 if grain == "Tahun" else 4, color=CORAL),
                    hovertemplate="%{x}<br>Impor: %{y:,.0f} ton<extra></extra>",
                )
            )
            fig_line.update_layout(**base_layout(height=305))
            fig_line.update_yaxes(tickformat=".2s", gridcolor="#E2E8F0", title="")
            fig_line.update_xaxes(title="", tickangle=-30 if grain != "Tahun" else 0)
            st.plotly_chart(fig_line, width="stretch", config={"displayModeBar": False})

    with r1c2:
        with st.container(border=True):
            st.markdown('<p class="chart-title">Proporsi Ekspor vs Impor</p>', unsafe_allow_html=True)
            st.markdown('<p class="chart-sub">&nbsp;</p>', unsafe_allow_html=True)
            fig_pie = go.Figure(
                go.Pie(
                    labels=["Ekspor (Ton)", "Impor (Ton)"],
                    values=[total_exp, total_imp],
                    marker=dict(colors=[BLUE, CORAL], line=dict(color="#FFFFFF", width=2)),
                    textinfo="text+percent",
                    text=[fmt_short(total_exp), fmt_short(total_imp)],
                    textposition="outside",
                    hovertemplate="%{label}<br>%{value:,.0f} ton (%{percent})<extra></extra>",
                )
            )
            fig_pie.update_layout(
                **base_layout(height=320, margin=dict(l=16, r=16, t=24, b=36)),
            )
            fig_pie.update_layout(
                legend=dict(orientation="h", yanchor="top", y=-0.05, xanchor="center", x=0.5)
            )
            st.plotly_chart(fig_pie, width="stretch", config={"displayModeBar": False})

    r2c1, r2c2 = st.columns([1, 1.08])
    with r2c1:
        with st.container(border=True):
            st.markdown('<p class="chart-title">Top 5 Provinsi Berdasarkan Total Volume</p>', unsafe_allow_html=True)
            top5 = (
                df.groupby("Provinsi", observed=True)["Total_Ton"]
                .sum()
                .nlargest(5)
                .sort_values(ascending=True)
                .reset_index()
            )
            fig_top5 = go.Figure(
                go.Bar(
                    x=top5["Total_Ton"],
                    y=top5["Provinsi"],
                    orientation="h",
                    marker_color=TEAL,
                    text=[fmt_short(v) for v in top5["Total_Ton"]],
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate="%{y}<br>Total Volume: %{x:,.0f} ton<extra></extra>",
                )
            )
            fig_top5.update_layout(**base_layout(height=300, show_legend=False, margin=dict(l=8, r=52, t=12, b=12)))
            fig_top5.update_xaxes(visible=False)
            fig_top5.update_yaxes(title="")
            st.plotly_chart(fig_top5, width="stretch", config={"displayModeBar": False})

    with r2c2:
        with st.container(border=True):
            st.markdown(
                '<p class="chart-title">Tren Port Calls & Rata-rata Volume Bulanan</p>',
                unsafe_allow_html=True,
            )
            combo = (
                df.groupby("Status_Tahun", observed=True)
                .agg(Port_Calls=("Port_Calls", "sum"), Total_Ton=("Total_Ton", "sum"))
                .reset_index()
                .sort_values("Status_Tahun")
            )
            combo["Avg_Monthly"] = combo.apply(
                lambda r: r["Total_Ton"] / max(months_per_status[r["Status_Tahun"]], 1), axis=1
            )
            fig_cb = go.Figure()
            fig_cb.add_trace(
                go.Bar(
                    x=combo["Status_Tahun"],
                    y=combo["Port_Calls"],
                    name="Total Port Calls",
                    marker_color=BLUE,
                    text=[fmt_short(v) for v in combo["Port_Calls"]],
                    textposition="inside",
                    insidetextanchor="start",
                    textfont=dict(color="#FFFFFF", size=10),
                    yaxis="y",
                    hovertemplate="%{x}<br>Port Calls: %{y:,.0f}<extra></extra>",
                )
            )
            fig_cb.add_trace(
                go.Scatter(
                    x=combo["Status_Tahun"],
                    y=combo["Avg_Monthly"],
                    name="Rata-rata Volume Bulanan (Ton)",
                    mode="lines+markers+text",
                    text=[fmt_short(v, 0) for v in combo["Avg_Monthly"]],
                    textposition="top center",
                    textfont=dict(color=TEXT, size=10),
                    line=dict(color=CORAL, width=3),
                    marker=dict(size=7, color=CORAL),
                    yaxis="y2",
                    hovertemplate="%{x}<br>Rata-rata/Bln: %{y:,.0f} ton<extra></extra>",
                )
            )
            fig_cb.update_layout(
                **base_layout(height=300, margin=dict(l=12, r=12, t=28, b=16)),
                yaxis=dict(tickformat=".2s", gridcolor="#E2E8F0", title=""),
                yaxis2=dict(
                    overlaying="y",
                    side="right",
                    tickformat=".2s",
                    showgrid=False,
                    title="",
                    range=[combo["Avg_Monthly"].min() * 0.85, combo["Avg_Monthly"].max() * 1.15],
                ),
            )
            st.plotly_chart(fig_cb, width="stretch", config={"displayModeBar": False})


# ===========================================================================
# HALAMAN 2: MUATAN
# ===========================================================================
elif page == "Hal. 2: Muatan":
    cg_agg = (
        df.groupby("Jenis_Muatan", observed=True)
        .agg(
            Export_Ton=("Export_Ton", "sum"),
            Import_Ton=("Import_Ton", "sum"),
            Total_Ton=("Total_Ton", "sum"),
            Port_Calls=("Port_Calls", "sum"),
        )
        .reindex(CARGO_ORDER)
        .fillna(0)
        .reset_index()
    )
    grand_vol = cg_agg["Total_Ton"].sum()
    cg_agg["Neraca_Ton"] = cg_agg["Export_Ton"] - cg_agg["Import_Ton"]
    cg_agg["Share"] = cg_agg["Total_Ton"] / grand_vol * 100 if grand_vol > 0 else 0.0

    kcols = st.columns(5)
    for col_box, (_, row) in zip(kcols, cg_agg.iterrows()):
        cname = row["Jenis_Muatan"]
        with col_box:
            render_cargo_kpi(
                cname,
                fmt_short(row["Total_Ton"]),
                f"{row['Share']:.2f}%",
                CARGO_COLORS[cname],
            )

    r1c1, r1c2 = st.columns(2)
    with r1c1:
        with st.container(border=True):
            st.markdown('<p class="chart-title">Ekspor vs Impor per Jenis Muatan</p>', unsafe_allow_html=True)
            st.markdown(
                '<p class="chart-sub">Dry Bulk menopang surplus, Container satu-satunya defisit</p>',
                unsafe_allow_html=True,
            )
            fig_cc = go.Figure()
            fig_cc.add_trace(
                go.Bar(
                    x=cg_agg["Jenis_Muatan"],
                    y=cg_agg["Export_Ton"],
                    name="Total Export (Ton)",
                    marker_color=BLUE,
                    text=[fmt_millions(v) for v in cg_agg["Export_Ton"]],
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate="%{x}<br>Ekspor: %{y:,.0f} ton<extra></extra>",
                )
            )
            fig_cc.add_trace(
                go.Bar(
                    x=cg_agg["Jenis_Muatan"],
                    y=cg_agg["Import_Ton"],
                    name="Total Import (Ton)",
                    marker_color=CORAL,
                    text=[fmt_millions(v) for v in cg_agg["Import_Ton"]],
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate="%{x}<br>Impor: %{y:,.0f} ton<extra></extra>",
                )
            )
            fig_cc.update_layout(barmode="group", **base_layout(height=305))
            fig_cc.update_yaxes(tickformat=".2s", gridcolor="#E2E8F0", title="")
            st.plotly_chart(fig_cc, width="stretch", config={"displayModeBar": False})

    with r1c2:
        with st.container(border=True):
            st.markdown('<p class="chart-title">Total Volume vs Frekuensi Kunjungan</p>', unsafe_allow_html=True)
            st.markdown(
                '<p class="chart-sub">Kapasitas tinggi Dry Bulk vs frekuensi tinggi Tanker</p>',
                unsafe_allow_html=True,
            )
            sc = cg_agg[cg_agg["Total_Ton"] > 0].copy()
            text_pos = {
                "Dry Bulk": "bottom center",
                "Tanker": "bottom center",
                "General Cargo": "top center",
                "Container": "bottom center",
                "Ro-Ro": "top center",
            }
            fig_sc = go.Figure()
            for _, r in sc.iterrows():
                cn = r["Jenis_Muatan"]
                fig_sc.add_trace(
                    go.Scatter(
                        x=[r["Port_Calls"]],
                        y=[r["Total_Ton"]],
                        name=cn,
                        mode="markers+text",
                        text=[cn],
                        textposition=text_pos.get(cn, "top center"),
                        textfont=dict(size=10, color=TEXT),
                        marker=dict(
                            size=max(10, (r["Total_Ton"] / max(sc["Total_Ton"].max(), 1)) * 46),
                            color=CARGO_COLORS[cn],
                            line=dict(color="#FFFFFF", width=1.5),
                        ),
                        hovertemplate=(
                            f"<b>{cn}</b><br>"
                            f"Port Calls: {int(r['Port_Calls']):,}<br>"
                            f"Total Volume: {int(r['Total_Ton']):,} ton<br>"
                            f"Porsi: {r['Share']:.2f}%<extra></extra>"
                        ),
                    )
                )
            fig_sc.update_layout(**base_layout(height=305))
            fig_sc.update_xaxes(title="Total Port Calls", tickformat=".2s", gridcolor="#E2E8F0")
            fig_sc.update_yaxes(title="Total Volume (Ton)", tickformat=".2s", gridcolor="#E2E8F0")
            st.plotly_chart(fig_sc, width="stretch", config={"displayModeBar": False})

    r2c1, r2c2 = st.columns(2)
    with r2c1:
        with st.container(border=True):
            st.markdown('<p class="chart-title">Tren Proporsi 5 Jenis Muatan</p>', unsafe_allow_html=True)
            st.markdown(
                '<p class="chart-sub">Dominasi stabil Dry Bulk & kenaikan bertahap Tanker</p>',
                unsafe_allow_html=True,
            )
            st_yr = (
                df.groupby(["Status_Tahun", "Jenis_Muatan"], observed=True)["Total_Ton"]
                .sum()
                .reset_index()
            )
            yr_tot = st_yr.groupby("Status_Tahun")["Total_Ton"].transform("sum")
            st_yr["Pct"] = st_yr["Total_Ton"] / yr_tot * 100
            fig_100 = go.Figure()
            for cn in CARGO_ORDER:
                sub = st_yr[st_yr["Jenis_Muatan"] == cn].sort_values("Status_Tahun")
                if sub.empty:
                    continue
                fig_100.add_trace(
                    go.Bar(
                        x=sub["Status_Tahun"],
                        y=sub["Pct"],
                        name=cn,
                        marker_color=CARGO_COLORS[cn],
                        text=[f"{v:.1f}%" if v >= 6.5 else "" for v in sub["Pct"]],
                        textposition="inside",
                        textfont=dict(color="#FFFFFF", size=9),
                        hovertemplate=f"{cn}<br>%{{x}}: %{{y:.2f}}%<extra></extra>",
                    )
                )
            fig_100.update_layout(barmode="stack", **base_layout(height=305))
            fig_100.update_yaxes(range=[0, 100], ticksuffix="%", gridcolor="#E2E8F0", title="")
            st.plotly_chart(fig_100, width="stretch", config={"displayModeBar": False})

    with r2c2:
        with st.container(border=True):
            st.markdown('<p class="chart-title">Ringkasan 5 Jenis Muatan</p>', unsafe_allow_html=True)
            tbl_cg = cg_agg[["Jenis_Muatan", "Export_Ton", "Import_Ton", "Neraca_Ton", "Port_Calls", "Share"]].copy()
            tbl_cg.columns = ["Jenis Muatan", "Export (Ton)", "Import (Ton)", "Neraca (Ton)", "Port Calls", "Kontribusi"]
            total_row = pd.DataFrame(
                [
                    {
                        "Jenis Muatan": "Total",
                        "Export (Ton)": tbl_cg["Export (Ton)"].sum(),
                        "Import (Ton)": tbl_cg["Import (Ton)"].sum(),
                        "Neraca (Ton)": tbl_cg["Neraca (Ton)"].sum(),
                        "Port Calls": tbl_cg["Port Calls"].sum(),
                        "Kontribusi": tbl_cg["Kontribusi"].sum(),
                    }
                ]
            )
            tbl_show = pd.concat([tbl_cg, total_row], ignore_index=True)
            styled = (
                tbl_show.style.format(
                    {
                        "Export (Ton)": "{:,.0f}",
                        "Import (Ton)": "{:,.0f}",
                        "Neraca (Ton)": "{:,.0f}",
                        "Port Calls": "{:,.0f}",
                        "Kontribusi": "{:.2f}%",
                    }
                )
                .map(style_balance_col, subset=["Neraca (Ton)"])
            )
            st.dataframe(styled, width="stretch", hide_index=True, height=265)


# ===========================================================================
# HALAMAN 3: WILAYAH
# ===========================================================================
else:
    n_total = dim_f["portid"].nunique()
    n_darat = dim_f[dim_f["Tipe_Lokasi"] == "Darat"]["portid"].nunique()
    n_off = dim_f[dim_f["Tipe_Lokasi"] == "Offshore"]["portid"].nunique()
    vol_off = df[df["Tipe_Lokasi"] == "Offshore"]["Total_Ton"].sum()

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi("Total Lokasi Pelabuhan", fmt_int(n_total), NAVY)
    with k2:
        render_kpi("Pelabuhan Darat", fmt_int(n_darat), TEAL)
    with k3:
        render_kpi("Terminal Offshore", fmt_int(n_off), CORAL)
    with k4:
        render_kpi("Volume Terminal Offshore", fmt_short(vol_off), BLUE)

    r1c1, r1c2 = st.columns([1.22, 1])
    with r1c1:
        with st.container(border=True):
            st.markdown(
                '<p class="chart-title">Persebaran Volume per Pulau & Provinsi</p>',
                unsafe_allow_html=True,
            )
            st.markdown(
                '<p class="chart-sub">Mencakup 34 provinsi darat dan kategori Offshore</p>',
                unsafe_allow_html=True,
            )
            tm = (
                df.groupby(["Pulau", "Provinsi"], observed=True)
                .agg(
                    Total_Ton=("Total_Ton", "sum"),
                    Export_Ton=("Export_Ton", "sum"),
                    Import_Ton=("Import_Ton", "sum"),
                    Port_Calls=("Port_Calls", "sum"),
                )
                .reset_index()
            )
            tm["Neraca_Ton"] = tm["Export_Ton"] - tm["Import_Ton"]
            tm = tm[tm["Total_Ton"] > 0]
            fig_tm = px.treemap(
                tm,
                path=["Pulau", "Provinsi"],
                values="Total_Ton",
                color="Pulau",
                color_discrete_map=ISLAND_COLORS,
                custom_data=["Export_Ton", "Import_Ton", "Neraca_Ton", "Port_Calls"],
            )
            fig_tm.update_traces(
                texttemplate="<b>%{label}</b><br>%{value:.3s}",
                hovertemplate=(
                    "<b>%{label}</b><br>"
                    "Total Volume: %{value:,.0f} ton<br>"
                    "Ekspor: %{customdata[0]:,.0f} ton<br>"
                    "Impor: %{customdata[1]:,.0f} ton<br>"
                    "Neraca: %{customdata[2]:,.0f} ton<br>"
                    "Port Calls: %{customdata[3]:,.0f}<extra></extra>"
                ),
            )
            fig_tm.update_layout(**base_layout(height=320, show_legend=False, margin=dict(l=4, r=4, t=4, b=4)))
            st.plotly_chart(fig_tm, width="stretch", config={"displayModeBar": False})

    with r1c2:
        with st.container(border=True):
            st.markdown(
                '<p class="chart-title">Top 10 Pelabuhan Berdasarkan Total Volume</p>',
                unsafe_allow_html=True,
            )
            top10 = (
                df.groupby("portname", observed=True)["Total_Ton"]
                .sum()
                .nlargest(10)
                .sort_values(ascending=True)
                .reset_index()
            )
            share_top10 = (top10["Total_Ton"].sum() / max(df["Total_Ton"].sum(), 1)) * 100
            st.markdown(
                f'<p class="chart-sub">Menyumbang {share_top10:.2f}% dari total volume pada filter aktif</p>',
                unsafe_allow_html=True,
            )
            fig_top10 = go.Figure(
                go.Bar(
                    x=top10["Total_Ton"],
                    y=top10["portname"],
                    orientation="h",
                    marker_color=TEAL,
                    text=[fmt_short(v) for v in top10["Total_Ton"]],
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate="%{y}<br>Total Volume: %{x:,.0f} ton<extra></extra>",
                )
            )
            fig_top10.update_layout(
                **base_layout(height=320, show_legend=False, margin=dict(l=8, r=52, t=6, b=6))
            )
            fig_top10.update_xaxes(visible=False)
            fig_top10.update_yaxes(title="")
            st.plotly_chart(fig_top10, width="stretch", config={"displayModeBar": False})

    r2c1, r2c2 = st.columns([0.85, 1.35])
    with r2c1:
        with st.container(border=True):
            st.markdown(
                '<p class="chart-title">Ekspor vs Impor per Pulau & Offshore</p>',
                unsafe_allow_html=True,
            )
            st.markdown(
                '<p class="chart-sub">Kalimantan memimpin surplus, Jawa memimpin impor</p>',
                unsafe_allow_html=True,
            )
            pl = (
                df.groupby("Pulau", observed=True)[["Export_Ton", "Import_Ton"]]
                .sum()
                .reset_index()
                .sort_values("Export_Ton", ascending=True)
            )
            fig_pl = go.Figure()
            fig_pl.add_trace(
                go.Bar(
                    y=pl["Pulau"],
                    x=pl["Export_Ton"],
                    name="Total Export (Ton)",
                    orientation="h",
                    marker_color=BLUE,
                    hovertemplate="%{y}<br>Ekspor: %{x:,.0f} ton<extra></extra>",
                )
            )
            fig_pl.add_trace(
                go.Bar(
                    y=pl["Pulau"],
                    x=pl["Import_Ton"],
                    name="Total Import (Ton)",
                    orientation="h",
                    marker_color=CORAL,
                    hovertemplate="%{y}<br>Impor: %{x:,.0f} ton<extra></extra>",
                )
            )
            fig_pl.update_layout(barmode="stack", **base_layout(height=330, margin=dict(l=8, r=12, t=28, b=12)))
            fig_pl.update_xaxes(tickformat=".2s", gridcolor="#E2E8F0", title="")
            fig_pl.update_yaxes(title="")
            st.plotly_chart(fig_pl, width="stretch", config={"displayModeBar": False})

    with r2c2:
        with st.container(border=True):
            tc1, tc2, tc3 = st.columns([1.8, 1.4, 0.85])
            with tc1:
                st.markdown('<p class="chart-title">Rincian 101 Pelabuhan Indonesia</p>', unsafe_allow_html=True)
            with tc2:
                q = st.text_input(
                    "Cari pelabuhan",
                    placeholder="Cari nama, kode, atau provinsi...",
                    label_visibility="collapsed",
                    key="p3_search",
                )
            ports_agg = (
                df.groupby(["portid", "portname", "Provinsi", "Tipe_Lokasi"], observed=True)
                .agg(
                    Export_Ton=("Export_Ton", "sum"),
                    Import_Ton=("Import_Ton", "sum"),
                    Total_Ton=("Total_Ton", "sum"),
                    Port_Calls=("Port_Calls", "sum"),
                )
                .reset_index()
            )
            ports_agg["Neraca_Ton"] = ports_agg["Export_Ton"] - ports_agg["Import_Ton"]
            # Include inactive ports like fso91 when no cargo/year filter excludes them
            if not sel_tahun and not sel_muatan:
                missing = dim_f[~dim_f["portid"].isin(ports_agg["portid"])][
                    ["portid", "portname", "Provinsi", "Tipe_Lokasi"]
                ].copy()
                if not missing.empty:
                    for c in ("Export_Ton", "Import_Ton", "Total_Ton", "Neraca_Ton", "Port_Calls"):
                        missing[c] = 0
                    ports_agg = pd.concat([ports_agg, missing], ignore_index=True)

            ports_agg = ports_agg.sort_values("Total_Ton", ascending=False)
            if q:
                ql = q.strip().lower()
                mask = (
                    ports_agg["portname"].str.lower().str.contains(ql, na=False)
                    | ports_agg["portid"].str.lower().str.contains(ql, na=False)
                    | ports_agg["Provinsi"].str.lower().str.contains(ql, na=False)
                )
                ports_agg = ports_agg[mask]

            tbl_p = ports_agg[
                ["portid", "portname", "Provinsi", "Tipe_Lokasi", "Export_Ton", "Import_Ton", "Total_Ton", "Neraca_Ton", "Port_Calls"]
            ].copy()
            tbl_p.columns = [
                "Port ID", "Pelabuhan", "Provinsi", "Tipe",
                "Export (Ton)", "Import (Ton)", "Total Volume (Ton)", "Neraca (Ton)", "Port Calls",
            ]
            with tc3:
                st.download_button(
                    "Unduh CSV",
                    data=tbl_p.to_csv(index=False).encode("utf-8"),
                    file_name="ringkasan_pelabuhan_indonesia.csv",
                    mime="text/csv",
                    width="stretch",
                )

            styled_p = (
                tbl_p.style.format(
                    {
                        "Export (Ton)": "{:,.0f}",
                        "Import (Ton)": "{:,.0f}",
                        "Total Volume (Ton)": "{:,.0f}",
                        "Neraca (Ton)": "{:,.0f}",
                        "Port Calls": "{:,.0f}",
                    }
                )
                .map(style_balance_col, subset=["Neraca (Ton)"])
            )
            st.dataframe(styled_p, width="stretch", hide_index=True, height=300)
