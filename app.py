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
# Color Palette: "2 Dekat, 1 Kontras" (exact match to Power BI)
# ---------------------------------------------------------------------------
NAVY = "#0F2D5C"
NAVY_BTN = "#1E3A6E"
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
# Custom CSS — closely mirrors Power BI Desktop canvas styling
# ---------------------------------------------------------------------------
st.markdown(
    f"""
    <style>
        .stApp {{
            background-color: {BG};
            color: {TEXT};
            font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
        }}
        .block-container {{
            padding-top: 2.8rem;
            padding-bottom: 1.5rem;
            padding-left: 1.2rem;
            padding-right: 1.2rem;
            max-width: 100%;
        }}
        header[data-testid="stHeader"] {{
            background: rgba(241, 245, 249, 0.9);
        }}
        #MainMenu, footer {{
            visibility: hidden;
        }}
        /* Hero banner container holding title (left) + Page Navigator (right) */
        div.st-key-hero_banner {{
            background-color: {NAVY} !important;
            border: 2px solid {TEAL} !important;
            border-radius: 10px !important;
            padding: 20px 24px !important;
            margin-bottom: 14px !important;
            box-shadow: 0 2px 6px rgba(15, 45, 92, 0.14) !important;
        }}
        div.st-key-hero_banner > div[data-testid="stHorizontalBlock"] {{
            align-items: center !important;
            gap: 16px !important;
        }}
        div.st-key-hero_banner [data-testid="stColumn"] {{
            display: flex !important;
            flex-direction: column !important;
            justify-content: center !important;
        }}
        div.st-key-hero_banner [data-testid="stVerticalBlock"],
        div.st-key-hero_banner [data-testid="stElementContainer"],
        div.st-key-hero_banner [data-testid="stMarkdownContainer"] {{
            gap: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
        }}
        div.st-key-hero_banner [data-testid="stMarkdownContainer"] p:last-child {{
            margin-bottom: 0 !important;
        }}
        .hero-title {{
            color: #FFFFFF !important;
            font-size: clamp(0.95rem, 1.3vw, 1.32rem) !important;
            font-weight: 700 !important;
            letter-spacing: 0.01em !important;
            margin: 0 0 6px 0 !important;
            line-height: 1.28 !important;
            padding: 0 !important;
            word-break: break-word;
            overflow-wrap: break-word;
        }}
        .hero-sub {{
            color: #CBD5E1 !important;
            font-size: clamp(0.76rem, 0.85vw, 0.85rem) !important;
            margin: 0 !important;
            line-height: 1.38 !important;
            padding: 0 !important;
            word-break: break-word;
            overflow-wrap: break-word;
        }}
        /* Page Navigator buttons inside dark navy banner (zero bullet dots!) */
        div.st-key-hero_banner button {{
            border-radius: 7px !important;
            padding: 8px 8px !important;
            font-size: clamp(0.68rem, 0.78vw, 0.79rem) !important;
            line-height: 1.22 !important;
            min-height: 40px !important;
            height: 100% !important;
            white-space: normal !important;
            transition: all 0.15s ease !important;
        }}
        div.st-key-hero_banner button[kind="secondary"] {{
            background-color: {NAVY_BTN} !important;
            border: 1px solid #3B5998 !important;
            color: #E2E8F0 !important;
            font-weight: 500 !important;
        }}
        div.st-key-hero_banner button[kind="secondary"]:hover {{
            background-color: #2563EB !important;
            border-color: #60A5FA !important;
            color: #FFFFFF !important;
        }}
        div.st-key-hero_banner button[kind="primary"] {{
            background-color: {TEAL} !important;
            border: 1.5px solid #2DD4BF !important;
            color: #FFFFFF !important;
            font-weight: 700 !important;
        }}
        div.st-key-hero_banner button p {{
            font-size: clamp(0.68rem, 0.78vw, 0.79rem) !important;
            margin: 0 !important;
            line-height: 1.22 !important;
            color: inherit !important;
        }}
        /* Responsive Tablet & Mobile: clear breathing room between description & 3 nav buttons */
        @media (max-width: 1024px) {{
            div.st-key-hero_banner {{
                padding: 18px 18px !important;
            }}
            div.st-key-hero_banner > div[data-testid="stHorizontalBlock"] {{
                flex-wrap: wrap !important;
                gap: 14px !important;
            }}
            div.st-key-hero_banner > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {{
                flex: 1 1 100% !important;
                width: 100% !important;
                min-width: 100% !important;
            }}
            div.st-key-hero_banner > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:last-child {{
                margin-top: 8px !important;
            }}
            div.st-key-hero_banner div[data-testid="stColumn"] div[data-testid="stHorizontalBlock"] {{
                flex-direction: row !important;
                flex-wrap: nowrap !important;
                gap: 8px !important;
            }}
            div.st-key-hero_banner div[data-testid="stColumn"] div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {{
                flex: 1 1 0 !important;
                min-width: 0 !important;
                width: auto !important;
            }}
        }}
        @media (max-width: 640px) {{
            .block-container {{
                padding-left: 0.75rem !important;
                padding-right: 0.75rem !important;
            }}
            div.st-key-hero_banner {{
                padding: 16px 16px !important;
            }}
            div.st-key-hero_banner > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:last-child {{
                margin-top: 12px !important;
            }}
            .hero-title {{
                font-size: 0.98rem !important;
                margin-bottom: 6px !important;
            }}
            .hero-sub {{
                font-size: 0.78rem !important;
                line-height: 1.42 !important;
            }}
        }}
        /* Filter slicer white cards (matching Power BI!) */
        div[class*="st-key-slicer_"] {{
            background-color: {CARD_BG} !important;
            border: 1px solid {BORDER} !important;
            border-radius: 8px !important;
            padding: 10px 14px 12px 14px !important;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05) !important;
            margin-bottom: 12px !important;
        }}
        div[class*="st-key-slicer_"] [data-testid="stVerticalBlock"] {{
            gap: 4px !important;
        }}
        div[class*="st-key-slicer_"] .stMultiSelect label p {{
            font-size: 0.78rem !important;
            font-weight: 700 !important;
            color: {NAVY} !important;
            margin-bottom: 2px !important;
        }}
        /* Chart & table white cards (st.container(key="card_...")) — guaranteed solid #FFFFFF! */
        div[class*="st-key-card_"] {{
            background-color: {CARD_BG} !important;
            border: 1px solid {BORDER} !important;
            border-radius: 10px !important;
            padding: 16px 18px 12px 18px !important;
            box-shadow: 0 1px 4px rgba(15, 23, 42, 0.06) !important;
            margin-bottom: 14px !important;
        }}
        div[class*="st-key-card_"] [data-testid="stVerticalBlock"] {{
            gap: 8px !important;
        }}
        /* KPI cards — strict equal height, crisp white box, generous padding */
        .kpi-card {{
            background: {CARD_BG};
            border: 1px solid {BORDER};
            border-radius: 10px;
            padding: 14px 16px;
            box-shadow: 0 1px 4px rgba(15, 23, 42, 0.06);
            margin-bottom: 14px;
            height: 96px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            overflow: hidden;
            box-sizing: border-box;
        }}
        .kpi-label {{
            font-size: clamp(0.68rem, 0.76vw, 0.78rem);
            color: #475569;
            font-weight: 500;
            margin-bottom: 5px;
            line-height: 1.18;
            white-space: normal;
        }}
        .kpi-value {{
            font-size: clamp(1.05rem, 1.5vw, 1.6rem);
            font-weight: 700;
            line-height: 1.15;
            white-space: nowrap;
        }}
        .kpi-row-pair {{
            display: flex;
            align-items: flex-end;
            justify-content: space-between;
            gap: 6px;
            min-width: 0;
        }}
        .kpi-pair-col {{
            min-width: 0;
            flex: 1 1 auto;
        }}
        .kpi-sub-val {{
            font-size: clamp(0.88rem, 1.18vw, 1.25rem);
            font-weight: 700;
            line-height: 1.15;
            white-space: nowrap;
        }}
        /* Chart titles */
        .chart-title {{
            display: block !important;
            font-size: clamp(0.88rem, 0.98vw, 1.02rem) !important;
            font-weight: 700 !important;
            color: {TEXT} !important;
            margin: 0 0 4px 0 !important;
            padding: 0 !important;
            line-height: 1.35 !important;
        }}
        .chart-sub {{
            display: block !important;
            font-size: 0.77rem !important;
            color: {MUTED} !important;
            margin: 0 0 8px 0 !important;
            padding: 0 !important;
            line-height: 1.35 !important;
        }}
        /* Power BI style navy-header table (Page 2 Summary Matrix) */
        table.pbi-table {{
            width: 100%;
            border-collapse: collapse;
            font-size: clamp(0.74rem, 0.84vw, 0.88rem);
            margin-top: 8px;
        }}
        table.pbi-table th {{
            background-color: {NAVY};
            color: #FFFFFF;
            font-weight: 700;
            padding: 9px 10px;
            text-align: right;
            white-space: nowrap;
        }}
        table.pbi-table th:first-child {{
            text-align: left;
        }}
        table.pbi-table td {{
            padding: 9px 10px;
            border-bottom: 1px solid #E2E8F0;
            text-align: right;
            white-space: nowrap;
            color: {TEXT};
        }}
        table.pbi-table td:first-child {{
            text-align: left;
            font-weight: 500;
        }}
        table.pbi-table tr.total-row td {{
            background-color: #E2E8F0;
            font-weight: 700;
            border-top: 2px solid {NAVY};
            border-bottom: none;
        }}
        table.pbi-table td.neg {{
            color: {RED};
            font-weight: 600;
        }}
        table.pbi-table td.pos {{
            color: {TEAL};
            font-weight: 600;
        }}
        .pbi-table-wrap {{
            width: 100%;
            overflow-x: auto;
            min-height: 292px;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Data Loading (Cached from Zstd-compressed Parquet)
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
    fact["Status_Label"] = fact["Year"].apply(
        lambda y: "2026<br>(YTD s.d. 20 Nov)" if y == 2026 else str(y)
    )
    fact["Quarter"] = fact["Year"].astype(str) + " Q" + fact["Date"].dt.quarter.astype(str)
    fact["Year_Month"] = fact["Date"].dt.strftime("%Y-%m")
    fact["Total_Ton"] = fact["Export_Ton"] + fact["Import_Ton"]

    df = fact.merge(
        dim_port[["portid", "portname", "Provinsi", "Pulau", "Tipe_Lokasi"]],
        on="portid",
        how="left",
    )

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
# Formatting Helpers (always bn / M / K — NEVER SI "G"!)
# ---------------------------------------------------------------------------
def fmt_pbi(val: float, dec: int = 2) -> str:
    sign = "-" if val < 0 else ""
    av = abs(val)
    if av >= 1e9:
        return f"{sign}{av / 1e9:.{dec}f}bn"
    if av >= 1e6:
        return f"{sign}{av / 1e6:.{dec}f}M"
    if av >= 1e3:
        return f"{sign}{av / 1e3:.0f}K"
    return f"{sign}{av:,.0f}"


def fmt_bn_axis(val: float, dec: int = 2) -> str:
    return f"{val / 1e9:.{dec}f}bn"


def fmt_millions(val: float) -> str:
    return f"{val / 1e6:.1f}M"


def fmt_int(val: float) -> str:
    return f"{int(round(val)):,}"


def fmt_axis_ticks_bn(max_val: float, step: float):
    """Return explicit tickvals & ticktext in Power BI 'bn' format (never 'G')."""
    if max_val <= 0:
        return [0], ["0.0bn"]
    vals = []
    v = 0.0
    while v <= max_val + step * 0.6:
        vals.append(v)
        v += step
    if step >= 1e9:
        txt = [f"{x / 1e9:.0f}bn" for x in vals]
    else:
        txt = [f"{x / 1e9:.1f}bn" for x in vals]
    return vals, txt


def render_kpi(label: str, value: str, accent: str):
    st.markdown(
        f"""
        <div class="kpi-card" style="border-left: 5px solid {accent};">
            <div class="kpi-label" title="{label}">{label}</div>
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
                <div class="kpi-pair-col">
                    <div class="kpi-label">{name} (Ton)</div>
                    <div class="kpi-sub-val" style="color: {accent};">{vol_str}</div>
                </div>
                <div class="kpi-pair-col" style="text-align: right;">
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


def base_layout(height: int = 315, margin=None, show_legend: bool = True):
    return dict(
        height=height,
        margin=margin or dict(l=10, r=10, t=26, b=16),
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
            font=dict(size=10.5),
        ),
        hoverlabel=dict(bgcolor="#FFFFFF", font_size=12, bordercolor=BORDER),
    )


# ---------------------------------------------------------------------------
# Synchronized Header Banner + Page Navigator + 4 Global Filters
# ---------------------------------------------------------------------------
PAGE_SUBTITLES = {
    "Hal. 1: Ringkasan": "Ringkasan Eksekutif & Tren  |  IMF PortWatch (101 Pelabuhan, 1 Jan 2019 – 20 Nov 2026)",
    "Hal. 2: Muatan": "Perbandingan 5 Jenis Muatan  |  IMF PortWatch (101 Pelabuhan, 1 Jan 2019 – 20 Nov 2026)",
    "Hal. 3: Wilayah": "Persebaran Provinsi, Pelabuhan & Offshore  |  IMF PortWatch (101 Pelabuhan, 1 Jan 2019 – 20 Nov 2026)",
}

PAGE_LIST = list(PAGE_SUBTITLES.keys())
if "page" not in st.session_state:
    st.session_state["page"] = PAGE_LIST[0]

with st.container(key="hero_banner"):
    hc_left, hc_right = st.columns([1.9, 1.1])
    with hc_left:
        st.markdown(
            f"""
            <p class="hero-title">DASHBOARD AKTIVITAS EKSPOR-IMPOR PELABUHAN INDONESIA</p>
            <p class="hero-sub">{PAGE_SUBTITLES[st.session_state['page']]}</p>
            """,
            unsafe_allow_html=True,
        )
    with hc_right:
        nb1, nb2, nb3 = st.columns(3)
        for col_b, p_name, p_key in zip((nb1, nb2, nb3), PAGE_LIST, ("nav_p1", "nav_p2", "nav_p3")):
            with col_b:
                btn_type = "primary" if st.session_state["page"] == p_name else "secondary"
                if st.button(p_name, key=p_key, type=btn_type, width="stretch"):
                    st.session_state["page"] = p_name
                    st.rerun()

page = st.session_state["page"]

# Persist filter keys across pages
for fk in ("f_tahun", "f_muatan", "f_lokasi", "f_provinsi"):
    if fk not in st.session_state:
        st.session_state[fk] = []

fc1, fc2, fc3, fc4 = st.columns(4)
with fc1:
    with st.container(key="slicer_tahun"):
        sel_tahun = st.multiselect("Periode Tahun", status_order, key="f_tahun", placeholder="All")
with fc2:
    with st.container(key="slicer_muatan"):
        sel_muatan = st.multiselect("Jenis Muatan", CARGO_ORDER, key="f_muatan", placeholder="All")
with fc3:
    with st.container(key="slicer_lokasi"):
        sel_lokasi = st.multiselect(
            "Tipe Lokasi", sorted(dim_port["Tipe_Lokasi"].unique()), key="f_lokasi", placeholder="All"
        )
with fc4:
    with st.container(key="slicer_provinsi"):
        sel_prov = st.multiselect(
            "Provinsi / Wilayah", sorted(dim_port["Provinsi"].unique()), key="f_provinsi", placeholder="All"
        )

# Apply synchronized filters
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
        render_kpi("Total Export (Ton)", fmt_pbi(total_exp), BLUE)
    with k3:
        render_kpi("Total Import (Ton)", fmt_pbi(total_imp), CORAL)
    with k4:
        render_kpi("Total Volume (Ton)", fmt_pbi(total_vol), TEAL)
    with k5:
        render_kpi("Neraca Volume (Ton)", fmt_pbi(neraca), TEAL if neraca >= 0 else RED)
    with k6:
        render_kpi("Rata-rata Volume Bulanan (Ton)", fmt_pbi(avg_monthly), CYAN)

    r1c1, r1c2 = st.columns([1.95, 1])
    with r1c1:
        with st.container(key="card_p1_line"):
            hc1, hc2 = st.columns([3.2, 1.0])
            with hc1:
                st.markdown(
                    '<p class="chart-title">Tren Ekspor vs Impor</p>'
                    '<p class="chart-sub">Catatan: data 2026 YTD s.d. 20 Nov</p>',
                    unsafe_allow_html=True,
                )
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
            if grain == "Tahun":
                trend["XLabel"] = trend["Status_Tahun"].str.replace(" (YTD s.d. 20 Nov)", "<br>(YTD s.d. 20 Nov)", regex=False)
                # Use Power BI's exact bn format for full years (0.36bn, 0.52bn, 0.38bn)
                exp_txt = [fmt_bn_axis(v) if v >= 1e8 else fmt_pbi(v) for v in trend["Export_Ton"]]
                imp_txt = [fmt_bn_axis(v) if v >= 1e8 else fmt_pbi(v) for v in trend["Import_Ton"]]
            else:
                trend["XLabel"] = trend[gcol]
                exp_txt = None
                imp_txt = None

            x_cats = trend["XLabel"].tolist()
            fig_line = go.Figure()
            fig_line.add_trace(
                go.Scatter(
                    x=x_cats,
                    y=trend["Export_Ton"],
                    name="Total Export (Ton)",
                    mode="lines+markers+text" if grain == "Tahun" else "lines+markers",
                    text=exp_txt,
                    textposition="top center",
                    textfont=dict(size=10, color=TEXT),
                    line=dict(color=BLUE, width=3, shape="spline" if grain == "Tahun" else "linear"),
                    marker=dict(size=7 if grain == "Tahun" else 4, color=BLUE),
                    hovertemplate="%{x}<br>Ekspor: %{y:,.0f} ton<extra></extra>",
                )
            )
            fig_line.add_trace(
                go.Scatter(
                    x=x_cats,
                    y=trend["Import_Ton"],
                    name="Total Import (Ton)",
                    mode="lines+markers+text" if grain == "Tahun" else "lines+markers",
                    text=imp_txt,
                    textposition="bottom center",
                    textfont=dict(size=10, color=TEXT),
                    line=dict(color=CORAL, width=3, shape="spline" if grain == "Tahun" else "linear"),
                    marker=dict(size=7 if grain == "Tahun" else 4, color=CORAL),
                    hovertemplate="%{x}<br>Impor: %{y:,.0f} ton<extra></extra>",
                )
            )
            ymax = max(trend["Export_Ton"].max(), trend["Import_Ton"].max()) * 1.22
            ymin = max(0, trend["Import_Ton"].min() * 0.55)
            tv, tt = fmt_axis_ticks_bn(ymax, 0.2e9 if ymax >= 0.35e9 else 0.1e9)
            fig_line.update_layout(**base_layout(height=305, margin=dict(l=12, r=16, t=28, b=20)))
            fig_line.update_xaxes(
                type="category",
                categoryorder="array",
                categoryarray=x_cats,
                title="",
                tickangle=-25 if grain != "Tahun" else 0,
            )
            fig_line.update_yaxes(
                tickvals=tv,
                ticktext=tt,
                range=[ymin, ymax],
                gridcolor="#E2E8F0",
                title="",
            )
            st.plotly_chart(fig_line, width="stretch", config={"displayModeBar": False})

    with r1c2:
        with st.container(key="card_p1_pie"):
            st.markdown('<p class="chart-title">Proporsi Ekspor vs Impor</p>', unsafe_allow_html=True)
            st.markdown('<p class="chart-sub">&nbsp;</p>', unsafe_allow_html=True)
            exp_lbl = fmt_pbi(total_exp)
            imp_lbl = fmt_pbi(total_imp)
            fig_pie = go.Figure(
                go.Pie(
                    labels=["Ekspor (Ton)", "Impor (Ton)"],
                    values=[total_exp, total_imp],
                    sort=False,
                    rotation=0,
                    marker=dict(colors=[BLUE, CORAL], line=dict(color="#FFFFFF", width=2)),
                    text=[exp_lbl, imp_lbl],
                    texttemplate="<b>%{text}</b><br>(%{percent:.2%})",
                    textposition="inside",
                    insidetextorientation="horizontal",
                    textfont=dict(color="#FFFFFF", size=11.5),
                    hovertemplate="%{label}<br>%{value:,.0f} ton (%{percent:.2%})<extra></extra>",
                )
            )
            fig_pie.update_layout(
                **base_layout(height=305, margin=dict(l=16, r=16, t=12, b=34)),
            )
            fig_pie.update_layout(
                legend=dict(orientation="h", yanchor="top", y=-0.02, xanchor="center", x=0.5)
            )
            st.plotly_chart(fig_pie, width="stretch", config={"displayModeBar": False})

    r2c1, r2c2 = st.columns([0.96, 1.04])
    with r2c1:
        with st.container(key="card_p1_top5"):
            st.markdown('<p class="chart-title">Top 5 Provinsi Berdasarkan Total Volume</p>', unsafe_allow_html=True)
            top5 = (
                df.groupby("Provinsi", observed=True)["Total_Ton"]
                .sum()
                .nlargest(5)
                .sort_values(ascending=True)
                .reset_index()
            )
            # Use bn for Top 5 if >= 100M (matching Power BI: 1.16bn, 0.99bn, 0.45bn, 0.41bn, 0.30bn)
            top5_labels = [fmt_bn_axis(v) if v >= 1e8 else fmt_pbi(v) for v in top5["Total_Ton"]]
            fig_top5 = go.Figure(
                go.Bar(
                    x=top5["Total_Ton"],
                    y=top5["Provinsi"],
                    orientation="h",
                    marker_color=TEAL,
                    width=0.55,
                    text=top5_labels,
                    textposition="outside",
                    textfont=dict(size=10.5, color=TEXT),
                    cliponaxis=False,
                    hovertemplate="%{y}<br>Total Volume: %{x:,.0f} ton<extra></extra>",
                )
            )
            fig_top5.update_layout(**base_layout(height=305, show_legend=False, margin=dict(l=6, r=58, t=16, b=12)))
            fig_top5.update_xaxes(visible=False, range=[0, top5["Total_Ton"].max() * 1.18])
            fig_top5.update_yaxes(title="", automargin=True)
            st.plotly_chart(fig_top5, width="stretch", config={"displayModeBar": False})

    with r2c2:
        with st.container(key="card_p1_combo"):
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
            combo["XLabel"] = combo["Status_Tahun"].str.replace(" (YTD s.d. 20 Nov)", "<br>(YTD s.d. 20 Nov)", regex=False)
            combo["Avg_Monthly"] = combo.apply(
                lambda r: r["Total_Ton"] / max(months_per_status[r["Status_Tahun"]], 1), axis=1
            )
            xc = combo["XLabel"].tolist()
            xi = list(range(len(xc)))
            fig_cb = go.Figure()
            fig_cb.add_trace(
                go.Bar(
                    x=xi,
                    y=combo["Port_Calls"],
                    name="Total Port Calls",
                    marker_color=BLUE,
                    width=0.58,
                    text=[f"{v / 1000:.0f}K" for v in combo["Port_Calls"]],
                    textposition="inside",
                    insidetextanchor="start",
                    textfont=dict(color="#FFFFFF", size=9.5),
                    customdata=xc,
                    yaxis="y",
                    hovertemplate="%{customdata}<br>Port Calls: %{y:,.0f}<extra></extra>",
                )
            )
            fig_cb.add_trace(
                go.Scatter(
                    x=xi,
                    y=combo["Avg_Monthly"],
                    name="Rata-rata Volume Bulanan (Ton)",
                    mode="lines+markers",
                    line=dict(color=CORAL, width=3, shape="spline"),
                    marker=dict(size=7, color=CORAL, line=dict(color="#FFFFFF", width=1.5)),
                    customdata=xc,
                    yaxis="y2",
                    hovertemplate="%{customdata}<br>Rata-rata/Bln: %{y:,.0f} ton<extra></extra>",
                )
            )
            # Crisp white pill badges using exact numeric x-index (impossible for Plotly.js to misparse!)
            avg_annotations = [
                dict(
                    x=i,
                    xref="x",
                    y=row["Avg_Monthly"],
                    yref="y2",
                    text=f"<b>{row['Avg_Monthly'] / 1e6:.0f}M</b>",
                    showarrow=False,
                    yshift=16,
                    font=dict(color=NAVY, size=9.5, family="Segoe UI, sans-serif"),
                    bgcolor="rgba(255, 255, 255, 0.94)",
                    bordercolor=CORAL,
                    borderwidth=1,
                    borderpad=2,
                )
                for i, (_, row) in enumerate(combo.iterrows())
            ]
            fig_cb.update_layout(
                **base_layout(height=305, margin=dict(l=12, r=12, t=30, b=20)),
                annotations=avg_annotations,
                xaxis=dict(
                    tickmode="array",
                    tickvals=xi,
                    ticktext=xc,
                    range=[-0.55, max(len(xc) - 0.45, 0.55)],
                    title="",
                    showgrid=False,
                ),
                yaxis=dict(
                    tickvals=[0, 20000, 40000, 60000, 80000],
                    ticktext=["0K", "20K", "40K", "60K", "80K"],
                    range=[0, max(combo["Port_Calls"].max() * 1.15, 85000)],
                    gridcolor="#E2E8F0",
                    title="",
                ),
                yaxis2=dict(
                    overlaying="y",
                    side="right",
                    tickvals=[40e6, 50e6, 60e6, 70e6],
                    ticktext=["40M", "50M", "60M", "70M"],
                    range=[36e6, max(combo["Avg_Monthly"].max() * 1.24, 72e6)],
                    showgrid=False,
                    title="",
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
                fmt_pbi(row["Total_Ton"]),
                f"{row['Share']:.2f}%",
                CARGO_COLORS[cname],
            )

    r1c1, r1c2 = st.columns(2)
    with r1c1:
        with st.container(key="card_p2_cc"):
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
                    textfont=dict(size=9, color=TEXT),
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
                    textfont=dict(size=9, color=TEXT),
                    cliponaxis=False,
                    hovertemplate="%{x}<br>Impor: %{y:,.0f} ton<extra></extra>",
                )
            )
            max_cc = max(cg_agg["Export_Ton"].max(), cg_agg["Import_Ton"].max())
            tv_cc, tt_cc = fmt_axis_ticks_bn(max_cc * 1.15, 1e9 if max_cc >= 1.5e9 else 0.5e9)
            fig_cc.update_layout(
                barmode="group",
                bargap=0.26,
                bargroupgap=0.14,
                **base_layout(height=305, margin=dict(l=12, r=12, t=28, b=16)),
            )
            fig_cc.update_yaxes(tickvals=tv_cc, ticktext=tt_cc, range=[0, max_cc * 1.2], gridcolor="#E2E8F0", title="")
            st.plotly_chart(fig_cc, width="stretch", config={"displayModeBar": False})

    with r1c2:
        with st.container(key="card_p2_sc"):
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
                        textfont=dict(size=9.5, color=TEXT),
                        marker=dict(
                            size=max(10, (r["Total_Ton"] / max(sc["Total_Ton"].max(), 1)) * 44),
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
            max_sy = sc["Total_Ton"].max()
            tv_sy, tt_sy = fmt_axis_ticks_bn(max_sy * 1.12, 1e9 if max_sy >= 1.5e9 else 0.5e9)
            fig_sc.update_layout(**base_layout(height=305, margin=dict(l=12, r=16, t=28, b=16)))
            fig_sc.update_xaxes(
                title="Total Port Calls",
                tickvals=[0, 50000, 100000, 150000, 200000],
                ticktext=["0K", "50K", "100K", "150K", "200K"],
                range=[0, max(sc["Port_Calls"].max() * 1.14, 215000)],
                gridcolor="#E2E8F0",
            )
            fig_sc.update_yaxes(
                title="Total Volume (Ton)",
                tickvals=tv_sy,
                ticktext=tt_sy,
                range=[-max_sy * 0.12, max_sy * 1.2],
                gridcolor="#E2E8F0",
            )
            st.plotly_chart(fig_sc, width="stretch", config={"displayModeBar": False})

    r2c1, r2c2 = st.columns(2)
    with r2c1:
        with st.container(key="card_p2_100"):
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
            st_yr["XLabel"] = st_yr["Status_Tahun"].str.replace(" (YTD s.d. 20 Nov)", "<br>(YTD s.d. 20 Nov)", regex=False)
            x_yr_order = [s.replace(" (YTD s.d. 20 Nov)", "<br>(YTD s.d. 20 Nov)") for s in sorted(st_yr["Status_Tahun"].unique())]
            # Stack order matching Power BI bottom-to-top: Container, Dry Bulk, General Cargo, Ro-Ro, Tanker
            stack_order = ["Container", "Dry Bulk", "General Cargo", "Ro-Ro", "Tanker"]
            fig_100 = go.Figure()
            for cn in stack_order:
                sub = st_yr[st_yr["Jenis_Muatan"] == cn].sort_values("Status_Tahun")
                if sub.empty:
                    continue
                fig_100.add_trace(
                    go.Bar(
                        x=sub["XLabel"],
                        y=sub["Pct"],
                        name=cn,
                        marker_color=CARGO_COLORS[cn],
                        marker_line=dict(color="#FFFFFF", width=0.8),
                        text=[f"{v:.2f}%" if v >= 6.8 else "" for v in sub["Pct"]],
                        textposition="inside",
                        insidetextanchor="middle",
                        textfont=dict(color="#FFFFFF", size=8.5),
                        hovertemplate=f"{cn}<br>%{{x}}: %{{y:.2f}}%<extra></extra>",
                    )
                )
            fig_100.update_layout(barmode="stack", bargap=0.32, **base_layout(height=305, margin=dict(l=12, r=12, t=28, b=20)))
            fig_100.update_xaxes(type="category", categoryorder="array", categoryarray=x_yr_order, title="")
            fig_100.update_yaxes(
                tickvals=[0, 50, 100],
                ticktext=["0%", "50%", "100%"],
                range=[0, 101],
                gridcolor="#E2E8F0",
                title="",
            )
            st.plotly_chart(fig_100, width="stretch", config={"displayModeBar": False})

    with r2c2:
        with st.container(key="card_p2_tbl"):
            st.markdown('<p class="chart-title">Ringkasan 5 Jenis Muatan</p>', unsafe_allow_html=True)
            rows_html = ""
            for _, r in cg_agg.iterrows():
                bal = r["Neraca_Ton"]
                cls = "neg" if bal < 0 else ("pos" if bal > 0 else "")
                rows_html += (
                    f"<tr>"
                    f"<td>{r['Jenis_Muatan']}</td>"
                    f"<td>{int(r['Export_Ton']):,}</td>"
                    f"<td>{int(r['Import_Ton']):,}</td>"
                    f'<td class="{cls}">{int(bal):,}</td>'
                    f"<td>{int(r['Port_Calls']):,}</td>"
                    f"<td>{r['Share']:.2f}%</td>"
                    f"</tr>"
                )
            tot_exp = int(cg_agg["Export_Ton"].sum())
            tot_imp = int(cg_agg["Import_Ton"].sum())
            tot_bal = int(cg_agg["Neraca_Ton"].sum())
            tot_calls = int(cg_agg["Port_Calls"].sum())
            tot_sh = cg_agg["Share"].sum()
            rows_html += (
                f'<tr class="total-row">'
                f"<td>Total</td>"
                f"<td>{tot_exp:,}</td>"
                f"<td>{tot_imp:,}</td>"
                f"<td>{tot_bal:,}</td>"
                f"<td>{tot_calls:,}</td>"
                f"<td>{tot_sh:.2f}%</td>"
                f"</tr>"
            )
            st.markdown(
                f"""
                <div class="pbi-table-wrap">
                    <table class="pbi-table">
                        <thead>
                            <tr>
                                <th>Jenis Muatan</th>
                                <th>Export (Ton)</th>
                                <th>Import (Ton)</th>
                                <th>Neraca (Ton)</th>
                                <th>Port Calls</th>
                                <th>Kontribusi</th>
                            </tr>
                        </thead>
                        <tbody>{rows_html}</tbody>
                    </table>
                </div>
                """,
                unsafe_allow_html=True,
            )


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
        render_kpi("Volume Terminal Offshore", fmt_pbi(vol_off), BLUE)

    r1c1, r1c2 = st.columns([1.18, 1])
    with r1c1:
        with st.container(key="card_p3_tm"):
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
            tm = tm[tm["Total_Ton"] > 0].copy()
            tm["LabelVal"] = tm["Total_Ton"].apply(lambda v: f"{v / 1e6:.0f}M" if v >= 1e6 else fmt_pbi(v))
            fig_tm = px.treemap(
                tm,
                path=["Pulau", "Provinsi"],
                values="Total_Ton",
                color="Pulau",
                color_discrete_map=ISLAND_COLORS,
                custom_data=["Export_Ton", "Import_Ton", "Neraca_Ton", "Port_Calls", "LabelVal"],
            )
            # Show clean "M" format matching Power BI (1158M, 994M, 447M, 406M) — never "G"!
            fig_tm.update_traces(
                texttemplate="<b>%{label}</b><br>%{customdata[4]}",
                marker=dict(
                    line=dict(color="#FFFFFF", width=2.5),
                    pad=dict(t=24, l=4, r=4, b=4),
                ),
                root_color="#E2E8F0",
                tiling=dict(pad=4),
                pathbar=dict(visible=True, thickness=20, textfont=dict(size=10.5)),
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
        with st.container(key="card_p3_top10"):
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
                f'<p class="chart-sub">Menyumbang {share_top10:.2f}% dari total volume nasional</p>',
                unsafe_allow_html=True,
            )
            # Truncate only axis label nicely if extremely long (full name stays in hover!)
            top10["ShortName"] = top10["portname"].apply(lambda s: s if len(s) <= 24 else s[:22] + "...")
            fig_top10 = go.Figure(
                go.Bar(
                    x=top10["Total_Ton"],
                    y=top10["ShortName"],
                    orientation="h",
                    marker_color=TEAL,
                    width=0.6,
                    text=[fmt_bn_axis(v) if v >= 1e8 else fmt_pbi(v) for v in top10["Total_Ton"]],
                    textposition="outside",
                    textfont=dict(size=9.5, color=TEXT),
                    customdata=top10["portname"],
                    cliponaxis=False,
                    hovertemplate="%{customdata}<br>Total Volume: %{x:,.0f} ton<extra></extra>",
                )
            )
            fig_top10.update_layout(
                **base_layout(height=320, show_legend=False, margin=dict(l=6, r=52, t=6, b=6))
            )
            fig_top10.update_xaxes(visible=False, range=[0, top10["Total_Ton"].max() * 1.2])
            fig_top10.update_yaxes(title="", automargin=True, tickfont=dict(size=9.5))
            st.plotly_chart(fig_top10, width="stretch", config={"displayModeBar": False})

    r2c1, r2c2 = st.columns([0.82, 1.38])
    with r2c1:
        with st.container(key="card_p3_pl"):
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
            max_pl = (pl["Export_Ton"] + pl["Import_Ton"]).max()
            tv_pl, tt_pl = fmt_axis_ticks_bn(max_pl, 1e9 if max_pl >= 1.2e9 else 0.5e9)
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
            fig_pl.update_layout(barmode="stack", **base_layout(height=330, margin=dict(l=6, r=12, t=28, b=12)))
            fig_pl.update_xaxes(tickvals=tv_pl, ticktext=tt_pl, tickangle=0, gridcolor="#E2E8F0", title="")
            fig_pl.update_yaxes(title="", automargin=True)
            st.plotly_chart(fig_pl, width="stretch", config={"displayModeBar": False})

    with r2c2:
        with st.container(key="card_p3_tbl"):
            tc1, tc2, tc3 = st.columns([1.8, 1.35, 0.65])
            with tc1:
                st.markdown('<p class="chart-title">Rincian 101 Pelabuhan Indonesia</p>', unsafe_allow_html=True)
            with tc2:
                q = st.text_input(
                    "Cari pelabuhan",
                    placeholder="Cari pelabuhan...",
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
                    "CSV",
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
            st.dataframe(
                styled_p,
                width="stretch",
                hide_index=True,
                height=300,
                column_config={
                    "Port ID": st.column_config.TextColumn(width="small"),
                    "Tipe": st.column_config.TextColumn(width="small"),
                },
            )
