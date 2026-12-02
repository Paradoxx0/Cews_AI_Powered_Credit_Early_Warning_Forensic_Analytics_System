import math
import json
import urllib.request
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf

# ==============================================================================
# PAGE CONFIG (NO SIDEBAR — FULL-WIDTH EXECUTIVE DASHBOARD)
# ==============================================================================
st.set_page_config(
    page_title="CEWS | Credit & Forensic AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ==============================================================================
# CUSTOM CSS — EXACT MATCH TO CEWS EXECUTIVE LIGHT DASHBOARD
# ==============================================================================
st.markdown(
    """
    <style>
    /* Hide default Streamlit chrome, sidebar & top padding */
    #MainMenu, footer { visibility: hidden; }
    [data-testid="stSidebar"], [data-testid="collapsedControl"] { display: none !important; }
    header[data-testid="stHeader"] {
        background: #0f172a !important;
        height: 2.2rem !important;
    }
    .stApp, [data-testid="stAppViewContainer"] {
        background-color: #f8fafc !important;
        color: #0f172a !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }
    .block-container {
        padding-top: 0rem !important;
        padding-left: 0rem !important;
        padding-right: 0rem !important;
        padding-bottom: 3rem !important;
        max-width: 100% !important;
    }

    /* TOP DARK NAVY NAVBAR */
    .st-key-top_navbar {
        background: linear-gradient(90deg, #0f172a 0%, #131c31 100%) !important;
        padding: 16px 36px 14px 36px !important;
        border-bottom: 1px solid #1e293b;
        margin-top: -12px;
    }
    .st-key-top_navbar [data-testid="stTextInput"] input {
        background-color: #1e293b !important;
        color: #f8fafc !important;
        border: 1px solid #334155 !important;
        border-radius: 8px !important;
        padding: 8px 14px !important;
        font-size: 0.9rem !important;
    }
    .st-key-top_navbar [data-testid="stTextInput"] input::placeholder {
        color: #94a3b8 !important;
    }
    .st-key-top_navbar [data-testid="stFormSubmitButton"] button {
        background-color: #2563eb !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        padding: 0.45rem 1rem !important;
        width: 100% !important;
    }
    .st-key-top_navbar [data-testid="stFormSubmitButton"] button:hover {
        background-color: #1d4ed8 !important;
    }

    .brand-wrap {
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .brand-shield {
        width: 40px;
        height: 40px;
        border-radius: 10px;
        background: #2563eb;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        box-shadow: 0 2px 8px rgba(37, 99, 235, 0.35);
    }
    .brand-title-row {
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .brand-title {
        color: #ffffff !important;
        font-size: 1.25rem;
        font-weight: 800;
        letter-spacing: 0.02em;
        line-height: 1.1;
    }
    .brand-pill {
        background: rgba(37, 99, 235, 0.22);
        color: #93c5fd !important;
        border: 1px solid rgba(59, 130, 246, 0.35);
        font-size: 0.68rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        padding: 2px 8px;
        border-radius: 6px;
        text-transform: uppercase;
    }
    .brand-sub {
        color: #94a3b8 !important;
        font-size: 0.78rem;
        margin-top: 2px;
    }

    /* MAIN CONTENT PADDING */
    .st-key-main_body {
        padding: 0px 36px !important;
    }

    /* WHITE SUB-NAVIGATION TABS */
    div[data-testid="stTabs"] > div:first-child {
        background-color: #ffffff !important;
        border-bottom: 1px solid #e2e8f0 !important;
        padding: 0px 36px !important;
        margin-left: -36px !important;
        margin-right: -36px !important;
        margin-bottom: 20px !important;
    }
    button[data-baseweb="tab"] {
        background-color: transparent !important;
        color: #475569 !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        padding: 14px 18px !important;
        border-bottom: 2.5px solid transparent !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #2563eb !important;
        border-bottom: 2.5px solid #2563eb !important;
    }
    div[data-baseweb="tab-highlight"] {
        background-color: #2563eb !important;
    }

    /* COMPANY HEADER BAR */
    .comp-header {
        display: flex;
        justify-content: space-between;
        align-items: flex-end;
        margin-bottom: 18px;
        flex-wrap: wrap;
        gap: 10px;
    }
    .comp-name {
        font-size: 1.45rem;
        font-weight: 800;
        color: #0f172a;
        display: inline-flex;
        align-items: center;
        gap: 10px;
    }
    .comp-tag {
        background: #e2e8f0;
        color: #334155;
        font-size: 0.75rem;
        font-weight: 600;
        padding: 3px 10px;
        border-radius: 999px;
    }
    .comp-sub {
        font-size: 0.84rem;
        color: #64748b;
        margin-top: 3px;
    }
    .fy-meta {
        font-size: 0.82rem;
        color: #64748b;
        font-weight: 500;
    }

    /* 4 UNIFORM KPI CARDS */
    .dash-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 20px 22px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        height: 100%;
        min-height: 158px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .card-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 10px;
    }
    .card-kicker {
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        color: #64748b;
        text-transform: uppercase;
    }
    .donut-row {
        display: flex;
        align-items: center;
        gap: 16px;
        margin-top: 4px;
    }
    .verdict-pill-green {
        display: inline-block;
        background: #dcfce7;
        color: #15803d;
        font-size: 0.76rem;
        font-weight: 800;
        padding: 4px 12px;
        border-radius: 6px;
        letter-spacing: 0.04em;
        margin-bottom: 8px;
    }
    .verdict-pill-amber {
        display: inline-block;
        background: #fef3c7;
        color: #b45309;
        font-size: 0.76rem;
        font-weight: 800;
        padding: 4px 12px;
        border-radius: 6px;
        letter-spacing: 0.04em;
        margin-bottom: 8px;
    }
    .verdict-pill-red {
        display: inline-block;
        background: #fee2e2;
        color: #b91c1c;
        font-size: 0.76rem;
        font-weight: 800;
        padding: 4px 12px;
        border-radius: 6px;
        letter-spacing: 0.04em;
        margin-bottom: 8px;
    }
    .card-desc {
        font-size: 0.81rem;
        color: #475569;
        line-height: 1.45;
    }
    .alert-counts {
        display: flex;
        align-items: baseline;
        gap: 20px;
        margin: 8px 0 12px 0;
    }
    .cnt-red { font-size: 1.6rem; font-weight: 800; color: #dc2626; }
    .cnt-amber { font-size: 1.6rem; font-weight: 800; color: #d97706; }
    .cnt-lbl { font-size: 0.82rem; font-weight: 600; color: #475569; margin-left: 4px; }
    .safe-foot { font-size: 0.8rem; font-weight: 600; color: #059669; }

    .snap-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 0.85rem;
        padding: 4px 0;
    }
    .snap-k { color: #475569; }
    .snap-v { font-weight: 700; color: #0f172a; }
    .snap-v-green { font-weight: 700; color: #059669; }
    .snap-v-red { font-weight: 700; color: #dc2626; }

    /* CHART WRAPPER CARDS */
    .chart-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 20px 22px 10px 22px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        margin-top: 16px;
    }
    .chart-title {
        font-size: 0.98rem;
        font-weight: 700;
        color: #0f172a;
        margin: 0;
    }
    .chart-sub {
        font-size: 0.8rem;
        color: #64748b;
        margin-top: 2px;
        margin-bottom: 6px;
    }

    /* ALERT BARS */
    .alert-flag {
        background: #fef2f2;
        border: 1px solid #fecaca;
        border-left: 4px solid #ef4444;
        color: #7f1d1d;
        padding: 12px 16px;
        border-radius: 10px;
        margin-bottom: 10px;
    }
    .alert-watch {
        background: #fffbeb;
        border: 1px solid #fde68a;
        border-left: 4px solid #f59e0b;
        color: #78350f;
        padding: 12px 16px;
        border-radius: 10px;
        margin-bottom: 10px;
    }
    .alert-safe {
        background: #ecfdf5;
        border: 1px solid #a7f3d0;
        border-left: 4px solid #10b981;
        color: #064e3b;
        padding: 12px 16px;
        border-radius: 10px;
        margin-bottom: 10px;
    }

    /* CLEAN HTML MATRIX TABLE */
    .matrix-table {
        width: 100%;
        border-collapse: collapse;
        background: #ffffff;
        border-radius: 12px;
        overflow: hidden;
        font-size: 0.86rem;
        border: 1px solid #e2e8f0;
    }
    .matrix-table th {
        background: #f8fafc;
        color: #475569;
        font-weight: 700;
        text-transform: uppercase;
        font-size: 0.72rem;
        letter-spacing: 0.05em;
        padding: 12px 14px;
        text-align: left;
        border-bottom: 1px solid #e2e8f0;
    }
    .matrix-table td {
        padding: 12px 14px;
        border-bottom: 1px solid #f1f5f9;
        color: #0f172a;
        vertical-align: middle;
    }
    .matrix-table tr:hover td { background: #f8fafc; }
    .badge-safe { background: #dcfce7; color: #15803d; padding: 3px 10px; border-radius: 999px; font-weight: 700; font-size: 0.74rem; }
    .badge-watch { background: #fef3c7; color: #b45309; padding: 3px 10px; border-radius: 999px; font-weight: 700; font-size: 0.74rem; }
    .badge-flag { background: #fee2e2; color: #b91c1c; padding: 3px 10px; border-radius: 999px; font-weight: 700; font-size: 0.74rem; }

    .memo-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 26px 30px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==============================================================================
# DATA FETCHING (LIVE YAHOO FINANCE WITH AUTO .NS -> .BO FALLBACK)
# ==============================================================================
def _get_row_series(df: pd.DataFrame, candidates: list[str]) -> pd.Series | None:
    if df is None or df.empty:
        return None
    idx_map = {str(i).strip().lower(): i for i in df.index}
    for cand in candidates:
        key = cand.strip().lower()
        if key in idx_map:
            return df.loc[idx_map[key]]
    for cand in candidates:
        key = cand.strip().lower()
        for low_i, orig_i in idx_map.items():
            if key in low_i:
                return df.loc[orig_i]
    return None


def _val(df: pd.DataFrame, candidates: list[str], col, default: float = np.nan) -> float:
    s = _get_row_series(df, candidates)
    if s is None or col not in s.index:
        return default
    v = s[col]
    if pd.isna(v):
        return default
    try:
        return float(v)
    except Exception:
        return default


def _safe_div(num: float, den: float, default: float = np.nan) -> float:
    if pd.isna(num) or pd.isna(den) or den == 0:
        return default
    return float(num) / float(den)


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_company_data(raw_query: str) -> dict:
    q = raw_query.strip().upper()
    if not q:
        q = "MARICO.NS"

    candidates = [q] if "." in q else [f"{q}.NS", f"{q}.BO", q]

    chosen_ticker = candidates[0]
    info, inc, bs, cf = {}, None, None, None

    for sym in candidates:
        tk = yf.Ticker(sym)
        try:
            _inc = tk.income_stmt
            _bs = tk.balance_sheet
            _cf = tk.cashflow
            if _inc is not None and not _inc.empty and _bs is not None and not _bs.empty:
                chosen_ticker = sym
                inc, bs, cf = _inc, _bs, _cf
                try:
                    info = tk.info or {}
                except Exception:
                    info = {}
                break
        except Exception:
            continue

    if inc is None or inc.empty or bs is None or bs.empty:
        return {"error": f"Could not find annual financial statements for '{raw_query}'. Try an NSE/BSE ticker like MARICO, RVNL, MPHASIS, ENGINERSIN, LT, TCS, or RELIANCE."}

    common_cols = sorted(list(set(inc.columns).intersection(set(bs.columns))), reverse=True)
    if len(common_cols) < 2:
        common_cols = sorted(list(inc.columns), reverse=True)
    if len(common_cols) < 2:
        return {"error": f"Insufficient multi-year history (< 2 fiscal years) for '{chosen_ticker}'."}

    currency = info.get("currency", "INR")
    scale = 1e7 if currency == "INR" else 1e6
    unit_label = "₹ Cr" if currency == "INR" else f"{currency} Mn"
    unit_full = "₹ Crores" if currency == "INR" else f"{currency} Millions"

    years_data = []
    for col in common_cols:
        yr_label = col.strftime("FY%y") if hasattr(col, "strftime") else str(col)[:4]
        rev = _val(inc, ["Total Revenue", "Operating Revenue", "Revenue"], col)
        cogs = _val(inc, ["Cost Of Revenue", "Reconciled Cost Of Revenue"], col)
        gross_profit = _val(inc, ["Gross Profit"], col)
        if pd.isna(gross_profit) and not pd.isna(rev) and not pd.isna(cogs):
            gross_profit = rev - cogs

        ebitda = _val(inc, ["EBITDA", "Normalized EBITDA"], col)
        ebit = _val(inc, ["EBIT", "Operating Income", "Total Operating Income As Reported"], col)
        dep = _val(inc, ["Reconciled Depreciation", "Depreciation And Amortization In Income Statement"], col)
        if pd.isna(dep):
            dep = _val(cf, ["Depreciation And Amortization", "Depreciation Amortization Depletion", "Depreciation"], col)
        if pd.isna(ebitda) and not pd.isna(ebit):
            ebitda = ebit + (0.0 if pd.isna(dep) else abs(dep))
        if pd.isna(ebit) and not pd.isna(ebitda):
            ebit = ebitda - (0.0 if pd.isna(dep) else abs(dep))

        sga = _val(inc, ["Selling General And Administration", "General And Administrative Expense"], col)
        interest = abs(_val(inc, ["Interest Expense", "Interest Expense Non Operating", "Net Interest Income"], col, 0.0))
        pat = _val(inc, ["Net Income", "Net Income Common Stockholders", "Net Income Continuous Operations"], col)

        total_assets = _val(bs, ["Total Assets"], col)
        curr_assets = _val(bs, ["Current Assets", "Total Current Assets"], col)
        curr_liab = _val(bs, ["Current Liabilities", "Total Current Liabilities"], col)
        cash = _val(bs, ["Cash And Cash Equivalents", "Cash Cash Equivalents And Short Term Investments"], col, 0.0)
        receivables = _val(bs, ["Accounts Receivable", "Receivables", "Gross Accounts Receivable"], col)
        inventory = _val(bs, ["Inventory", "Inventories"], col, 0.0)
        ppe = _val(bs, ["Net PPE", "Properties", "Gross PPE"], col)
        intangibles = _val(bs, ["Goodwill And Other Intangible Assets", "Other Intangible Assets", "Goodwill"], col, 0.0)
        total_liab = _val(bs, ["Total Liabilities Net Minority Interest", "Total Liabilities"], col)
        equity = _val(bs, ["Stockholders Equity", "Common Stock Equity", "Total Equity Gross Minority Interest"], col)
        retained_earnings = _val(bs, ["Retained Earnings"], col, 0.0)
        total_debt = _val(bs, ["Total Debt"], col)
        if pd.isna(total_debt):
            lt_debt = _val(bs, ["Long Term Debt", "Long Term Debt And Capital Lease Obligation"], col, 0.0)
            st_debt = _val(bs, ["Current Debt", "Current Debt And Capital Lease Obligation"], col, 0.0)
            total_debt = lt_debt + st_debt
        if pd.isna(total_liab) and not pd.isna(total_assets) and not pd.isna(equity):
            total_liab = total_assets - equity

        cfo = _val(cf, ["Operating Cash Flow", "Cash Flow From Continuing Operating Activities"], col)
        capex = abs(_val(cf, ["Capital Expenditure", "Purchase Of PPE", "Capital Expenditure Reported"], col, 0.0))
        fcf = _val(cf, ["Free Cash Flow"], col)
        if pd.isna(fcf) and not pd.isna(cfo):
            fcf = cfo - capex

        years_data.append(
            {
                "date": col, "label": yr_label, "revenue": rev, "cogs": cogs, "gross_profit": gross_profit,
                "ebitda": ebitda, "ebit": ebit, "dep": abs(dep) if not pd.isna(dep) else np.nan,
                "sga": sga, "interest": interest, "pat": pat, "total_assets": total_assets,
                "curr_assets": curr_assets, "curr_liab": curr_liab, "cash": cash, "receivables": receivables,
                "inventory": inventory, "ppe": ppe, "intangibles": intangibles, "total_liab": total_liab,
                "equity": equity, "retained_earnings": retained_earnings, "total_debt": total_debt,
                "cfo": cfo, "capex": capex, "fcf": fcf,
            }
        )

    benford_nums = []
    for frame in (inc, bs, cf):
        if frame is not None and not frame.empty:
            for v in frame.values.flatten():
                if pd.notna(v):
                    try:
                        fv = abs(float(v))
                        if fv >= 10:
                            benford_nums.append(fv)
                    except Exception:
                        pass

    return {
        "ticker": chosen_ticker,
        "name": info.get("shortName") or info.get("longName") or chosen_ticker.split(".")[0],
        "sector": info.get("sector") or "Listed Equity",
        "industry": info.get("industry") or "Live Exchange Data",
        "currency": currency,
        "scale": scale,
        "unit_label": unit_label,
        "unit_full": unit_full,
        "years": years_data,
        "benford_nums": benford_nums,
    }


# ==============================================================================
# 16-METRIC CEWS & FORENSIC ENGINE
# ==============================================================================
def compute_benford(nums: list[float]) -> dict:
    expected = {d: math.log10(1 + 1 / d) for d in range(1, 10)}
    counts = {d: 0 for d in range(1, 10)}
    for v in nums:
        s = f"{v:.10g}".lstrip("0.")
        if s and s[0].isdigit() and s[0] != "0":
            counts[int(s[0])] += 1
    total = sum(counts.values())
    if total == 0:
        return {"mad": np.nan, "total": 0, "actual": {}, "expected": expected, "conformity": "Insufficient Data"}
    actual = {d: counts[d] / total for d in range(1, 10)}
    mad = sum(abs(actual[d] - expected[d]) for d in range(1, 10)) / 9.0
    if mad <= 0.006:
        conf = "Close Conformity"
    elif mad <= 0.012:
        conf = "Acceptable Conformity"
    elif mad <= 0.015:
        conf = "Marginally Acceptable"
    else:
        conf = "Nonconformity (Anomaly)"
    return {"mad": mad, "total": total, "actual": actual, "expected": expected, "conformity": conf}


def _score_linear(val, good, bad, higher_is_better=True) -> float:
    if pd.isna(val):
        return 55.0
    if higher_is_better:
        if val >= good: return 100.0
        if val <= bad: return 10.0
        return 10.0 + 90.0 * (val - bad) / (good - bad)
    else:
        if val <= good: return 100.0
        if val >= bad: return 10.0
        return 10.0 + 90.0 * (bad - val) / (bad - good)


def _status_from_score(sc: float) -> str:
    if sc >= 72: return "Safe"
    if sc >= 45: return "Watch"
    return "Flag"


def compute_cews(data: dict) -> dict:
    t, tm1 = data["years"][0], data["years"][1]

    dsri = _safe_div(_safe_div(t["receivables"], t["revenue"]), _safe_div(tm1["receivables"], tm1["revenue"]), 1.0)
    gm_t, gm_tm1 = _safe_div(t["gross_profit"], t["revenue"]), _safe_div(tm1["gross_profit"], tm1["revenue"])
    gmi = _safe_div(gm_tm1, gm_t, 1.0) if (pd.notna(gm_t) and gm_t > 0 and pd.notna(gm_tm1)) else 1.0

    aqi_t = 1.0 - _safe_div((t["curr_assets"] or 0) + (t["ppe"] or 0), t["total_assets"]) if pd.notna(t["curr_assets"]) and pd.notna(t["ppe"]) else np.nan
    aqi_tm1 = 1.0 - _safe_div((tm1["curr_assets"] or 0) + (tm1["ppe"] or 0), tm1["total_assets"]) if pd.notna(tm1["curr_assets"]) and pd.notna(tm1["ppe"]) else np.nan
    aqi = _safe_div(aqi_t, aqi_tm1, 1.0) if (pd.notna(aqi_t) and pd.notna(aqi_tm1) and aqi_tm1 > 0) else 1.0

    sgi = _safe_div(t["revenue"], tm1["revenue"], 1.0)
    dep_t = _safe_div(t["dep"], (t["dep"] or 0) + (t["ppe"] or 0)) if pd.notna(t["dep"]) and pd.notna(t["ppe"]) else np.nan
    dep_tm1 = _safe_div(tm1["dep"], (tm1["dep"] or 0) + (tm1["ppe"] or 0)) if pd.notna(tm1["dep"]) and pd.notna(tm1["ppe"]) else np.nan
    depi = _safe_div(dep_tm1, dep_t, 1.0) if (pd.notna(dep_t) and dep_t > 0 and pd.notna(dep_tm1)) else 1.0

    sga_t, sga_tm1 = _safe_div(t["sga"], t["revenue"]), _safe_div(tm1["sga"], tm1["revenue"])
    sgai = _safe_div(sga_t, sga_tm1, 1.0) if (pd.notna(sga_t) and pd.notna(sga_tm1) and sga_tm1 > 0) else 1.0
    lvgi = _safe_div(_safe_div(t["total_liab"], t["total_assets"]), _safe_div(tm1["total_liab"], tm1["total_assets"]), 1.0)
    tata = _safe_div((t["pat"] - t["cfo"]) if (pd.notna(t["pat"]) and pd.notna(t["cfo"])) else np.nan, t["total_assets"], 0.0)

    dsri_c, gmi_c, aqi_c, sgi_c = [float(np.clip(x, 0.2, 4.0)) for x in (dsri, gmi, aqi, sgi)]
    depi_c, sgai_c, lvgi_c = [float(np.clip(x, 0.2, 4.0)) for x in (depi, sgai, lvgi)]
    tata_c = float(np.clip(tata, -0.5, 0.5))

    m_score = -4.84 + 0.92 * dsri_c + 0.528 * gmi_c + 0.404 * aqi_c + 0.892 * sgi_c + 0.115 * depi_c - 0.172 * sgai_c + 4.679 * tata_c - 0.327 * lvgi_c

    dso_t = _safe_div(t["receivables"], t["revenue"]) * 365 if pd.notna(t["receivables"]) else np.nan
    dso_tm1 = _safe_div(tm1["receivables"], tm1["revenue"]) * 365 if pd.notna(tm1["receivables"]) else np.nan
    dio_t = _safe_div(t["inventory"], t["cogs"] if pd.notna(t["cogs"]) else t["revenue"]) * 365 if pd.notna(t["inventory"]) else np.nan
    dio_tm1 = _safe_div(tm1["inventory"], tm1["cogs"] if pd.notna(tm1["cogs"]) else tm1["revenue"]) * 365 if pd.notna(tm1["inventory"]) else np.nan
    cash_ta_t, cash_ta_tm1 = _safe_div(t["cash"], t["total_assets"]), _safe_div(tm1["cash"], tm1["total_assets"])
    asset_growth = _safe_div(t["total_assets"], tm1["total_assets"], 1.0) - 1.0

    c_flags = {
        "CFO < Net Income (Accrual Gap)": bool(pd.notna(t["cfo"]) and pd.notna(t["pat"]) and t["cfo"] < t["pat"]),
        "Rising Receivable Days (DSO)": bool(pd.notna(dso_t) and pd.notna(dso_tm1) and dso_t > dso_tm1 * 1.05),
        "Rising Inventory / WIP Days": bool(pd.notna(dio_t) and pd.notna(dio_tm1) and dio_t > dio_tm1 * 1.05),
        "Falling Cash / Total Assets": bool(pd.notna(cash_ta_t) and pd.notna(cash_ta_tm1) and cash_ta_t < cash_ta_tm1 * 0.95),
        "Falling Depreciation Rate (DEPI > 1.05)": bool(depi_c > 1.05),
        "Rapid Total Asset Growth (> 10% YoY)": bool(asset_growth > 0.10),
    }
    c_score = sum(int(v) for v in c_flags.values())
    benford = compute_benford(data["benford_nums"])
    mad = benford["mad"]

    wc = (t["curr_assets"] - t["curr_liab"]) if (pd.notna(t["curr_assets"]) and pd.notna(t["curr_liab"])) else np.nan
    z_em = 3.25 + 6.56 * _safe_div(wc, t["total_assets"], 0.0) + 3.26 * _safe_div(t["retained_earnings"], t["total_assets"], 0.0) + 6.72 * _safe_div(t["ebit"], t["total_assets"], 0.0) + 1.05 * _safe_div(t["equity"], t["total_liab"], 1.0)

    ta_scaled = max(t["total_assets"] / data["scale"], 1.0) if pd.notna(t["total_assets"]) else 100.0
    o_logit = (
        -1.32 - 0.407 * math.log(ta_scaled) + 6.03 * _safe_div(t["total_liab"], t["total_assets"], 0.5)
        - 1.43 * _safe_div(wc, t["total_assets"], 0.1)
        + 0.0757 * (_safe_div(t["curr_liab"], t["curr_assets"], 0.8) if pd.notna(t["curr_assets"]) and t["curr_assets"] > 0 else 1.0)
        - 1.72 * (1.0 if (pd.notna(t["total_liab"]) and pd.notna(t["total_assets"]) and t["total_liab"] > t["total_assets"]) else 0.0)
        - 2.37 * _safe_div(t["pat"], t["total_assets"], 0.05) - 1.83 * _safe_div(t["cfo"], t["total_liab"], 0.15)
        + 0.285 * (1.0 if (pd.notna(t["pat"]) and pd.notna(tm1["pat"]) and t["pat"] < 0 and tm1["pat"] < 0) else 0.0)
        - 0.521 * (_safe_div(t["pat"] - tm1["pat"], abs(t["pat"]) + abs(tm1["pat"]), 0.0) if (pd.notna(t["pat"]) and pd.notna(tm1["pat"])) else 0.0)
    )
    o_prob = 1.0 / (1.0 + math.exp(-np.clip(o_logit, -20, 20)))

    tnw = (t["equity"] - (0.0 if pd.isna(t["intangibles"]) else t["intangibles"])) if pd.notna(t["equity"]) else np.nan
    tol_tnw = _safe_div(t["total_liab"], tnw) if (pd.notna(tnw) and tnw > 0) else _safe_div(t["total_liab"], t["equity"])
    icr = _safe_div(t["ebit"], t["interest"]) if (pd.notna(t["interest"]) and t["interest"] > 0) else (25.0 if (pd.notna(t["ebit"]) and t["ebit"] > 0) else 0.0)

    cfo_pat = _safe_div(t["cfo"], t["pat"]) if (pd.notna(t["pat"]) and t["pat"] > 0) else (0.0 if pd.notna(t["cfo"]) and t["cfo"] < 0 else 1.0)
    cfo_ebitda = _safe_div(t["cfo"], t["ebitda"])
    fcf_margin = _safe_div(t["fcf"], t["revenue"]) * 100.0 if pd.notna(t["fcf"]) else np.nan

    debt_ebitda = _safe_div(t["total_debt"], t["ebitda"]) if (pd.notna(t["ebitda"]) and t["ebitda"] > 0) else 6.0
    curr_ratio = _safe_div(t["curr_assets"], t["curr_liab"])
    cap_emp = (t["total_assets"] - t["curr_liab"]) if (pd.notna(t["total_assets"]) and pd.notna(t["curr_liab"])) else t["equity"]
    roce = _safe_div(t["ebit"], cap_emp) * 100.0 if (pd.notna(cap_emp) and cap_emp > 0) else np.nan
    opm = _safe_div(t["ebitda"], t["revenue"]) * 100.0

    metrics = [
        {"id": 1, "pillar": "Forensic & Manip.", "name": "Beneish M-Score", "value": m_score, "fmt": f"{m_score:.2f}", "threshold": "< -1.78 Safe", "score": _score_linear(m_score, -2.50, -1.20, False), "note": "Composite earnings manipulation score; values > -1.78 signal elevated accrual/revenue risk."},
        {"id": 2, "pillar": "Forensic & Manip.", "name": "Montier C-Score", "value": float(c_score), "fmt": f"{c_score} / 6", "threshold": "<= 2 Safe | >= 4 Flag", "score": _score_linear(c_score, 1.0, 5.0, False), "note": "Six-point creative accounting checklist tracking cash-profit divergence, DSO, WIP, and depreciation."},
        {"id": 3, "pillar": "Forensic & Manip.", "name": "DSRI (Receivables Index)", "value": dsri, "fmt": f"{dsri:.2f}x", "threshold": "<= 1.15x Safe | > 1.46x Flag", "score": _score_linear(dsri, 1.05, 1.60, False), "note": "Tests if receivables are outpacing sales growth—primary red flag for aggressive billing."},
        {"id": 4, "pillar": "Forensic & Manip.", "name": "Benford's Law (MAD)", "value": mad, "fmt": f"{mad:.4f}" if pd.notna(mad) else "N/A", "threshold": "<= 0.012 Acceptable", "score": _score_linear(mad, 0.008, 0.025, False), "note": f"First-digit Mean Absolute Deviation across {benford['total']} items ({benford['conformity']})."},
        {"id": 5, "pillar": "Bankruptcy & Solvency", "name": "Altman Z-Score (EM)", "value": z_em, "fmt": f"{z_em:.2f}", "threshold": "> 5.85 Safe | < 4.15 Distress", "score": _score_linear(z_em, 6.20, 3.20, True), "note": "Emerging-market multi-variable distress predictor combining liquidity, retained earnings, EBIT, and equity."},
        {"id": 6, "pillar": "Bankruptcy & Solvency", "name": "Ohlson O-Score (Default Prob.)", "value": o_prob * 100, "fmt": f"{o_prob * 100:.1f}%", "threshold": "< 15% Safe | > 50% High Risk", "score": _score_linear(o_prob * 100, 10.0, 60.0, False), "note": f"Logit probability of financial distress within 12 months (raw O-Score logit = {o_logit:.2f})."},
        {"id": 7, "pillar": "Bankruptcy & Solvency", "name": "TOL / TNW", "value": tol_tnw, "fmt": f"{tol_tnw:.2f}x" if pd.notna(tol_tnw) else "N/A", "threshold": "<= 2.0x Safe | > 3.5x Flag", "score": _score_linear(tol_tnw, 1.2, 4.0, False), "note": "Total Outside Liabilities to Tangible Net Worth—captures payables, advances, and off-debt obligations."},
        {"id": 8, "pillar": "Bankruptcy & Solvency", "name": "Interest Coverage (ICR)", "value": icr, "fmt": f"{icr:.1f}x" if icr < 25 else ">25x", "threshold": ">= 4.0x Safe | < 2.0x Flag", "score": _score_linear(min(icr, 15.0), 8.0, 1.5, True), "note": "Operating profit cushion available to meet scheduled interest payments."},
        {"id": 9, "pillar": "Cash Flow & WC", "name": "CFO / PAT", "value": cfo_pat, "fmt": f"{cfo_pat:.2f}x" if pd.notna(cfo_pat) else "N/A", "threshold": ">= 0.85x Safe | < 0.50x Flag", "score": _score_linear(cfo_pat, 1.0, 0.25, True), "note": "Cash conversion ratio—tests whether reported net profits materialize into operating cash."},
        {"id": 10, "pillar": "Cash Flow & WC", "name": "CFO / EBITDA", "value": cfo_ebitda, "fmt": f"{cfo_ebitda:.2f}x" if pd.notna(cfo_ebitda) else "N/A", "threshold": ">= 0.70x Safe | < 0.40x Flag", "score": _score_linear(cfo_ebitda, 0.80, 0.20, True), "note": "Operating cash realization before financing and tax effects."},
        {"id": 11, "pillar": "Cash Flow & WC", "name": "Free Cash Flow Margin", "value": fcf_margin, "fmt": f"{fcf_margin:.1f}%" if pd.notna(fcf_margin) else "N/A", "threshold": ">= 5% Safe | < 0% Cash Burn", "score": _score_linear(fcf_margin, 8.0, -6.0, True), "note": "Cash remaining after capex as a % of revenue to service debt principal."},
        {"id": 12, "pillar": "Cash Flow & WC", "name": "Receivable Days (DSO)", "value": dso_t, "fmt": f"{dso_t:.0f} days" if pd.notna(dso_t) else "N/A", "threshold": "<= 75d Safe | > 120d Stretch", "score": _score_linear(dso_t, 55.0, 150.0, False), "note": "Average collection period; elevated DSO signals working-capital lockup or dispute risk."},
        {"id": 13, "pillar": "Leverage & Eff.", "name": "Total Debt / EBITDA", "value": debt_ebitda, "fmt": f"{debt_ebitda:.2f}x" if pd.notna(debt_ebitda) else "N/A", "threshold": "<= 2.0x Safe | > 4.0x Flag", "score": _score_linear(debt_ebitda, 1.0, 4.5, False), "note": "Years of operating profit needed to extinguish total debt obligations."},
        {"id": 14, "pillar": "Leverage & Eff.", "name": "Current Ratio", "value": curr_ratio, "fmt": f"{curr_ratio:.2f}x" if pd.notna(curr_ratio) else "N/A", "threshold": ">= 1.33x Safe | < 1.0x Stress", "score": _score_linear(curr_ratio, 1.50, 0.85, True), "note": "Short-term liquidity buffer against obligations falling due within 12 months."},
        {"id": 15, "pillar": "Leverage & Eff.", "name": "ROCE", "value": roce, "fmt": f"{roce:.1f}%" if pd.notna(roce) else "N/A", "threshold": ">= 15% Strong | < 8% Weak", "score": _score_linear(roce, 18.0, 6.0, True), "note": "Return on Capital Employed—separates genuine capital efficiency from accounting margin optics."},
        {"id": 16, "pillar": "Leverage & Eff.", "name": "Operating Profit Margin (OPM)", "value": opm, "fmt": f"{opm:.1f}%" if pd.notna(opm) else "N/A", "threshold": ">= 12% Healthy | < 6% Thin", "score": _score_linear(opm, 16.0, 5.0, True), "note": "EBITDA margin; thin margins leave minimal room to absorb cost overruns or rate hikes."},
    ]

    for m in metrics:
        m["status"] = _status_from_score(m["score"])

    weights = {
        "Forensic & Manip.": 0.30,
        "Bankruptcy & Solvency": 0.25,
        "Cash Flow & WC": 0.25,
        "Leverage & Eff.": 0.20,
    }
    pillar_scores = {p: float(np.mean([m["score"] for m in metrics if m["pillar"] == p])) for p in weights}
    cews_score = round(sum(pillar_scores[p] * weights[p] for p in weights))

    if cews_score >= 75:
        verdict, risk_lbl, pill_cls, ring_color, icon_svg = (
            "APPROVE CREDIT", "Low Risk", "verdict-pill-green", "#10b981",
            "<svg width='20' height='20' viewBox='0 0 24 24' fill='#10b981'><circle cx='12' cy='12' r='10'/><path d='M9 12l2 2 4-4' stroke='white' stroke-width='2.2' fill='none' stroke-linecap='round'/></svg>",
        )
        verdict_desc = "Strong cash conversion, solvency, and clean forensic signals. Eligible for standard credit terms."
    elif cews_score >= 50:
        verdict, risk_lbl, pill_cls, ring_color, icon_svg = (
            "APPROVE WITH COVENANTS", "Moderate Risk", "verdict-pill-amber", "#f59e0b",
            "<svg width='20' height='20' viewBox='0 0 24 24' fill='#f59e0b'><circle cx='12' cy='12' r='10'/><path d='M12 8v5M12 16h.01' stroke='white' stroke-width='2.2' stroke-linecap='round'/></svg>",
        )
        verdict_desc = "Mixed cash-flow or forensic signals. Sanction only with ring-fenced covenants and quarterly monitoring."
    else:
        verdict, risk_lbl, pill_cls, ring_color, icon_svg = (
            "DECLINE / ESCALATE", "High Risk", "verdict-pill-red", "#ef4444",
            "<svg width='20' height='20' viewBox='0 0 24 24' fill='#ef4444'><circle cx='12' cy='12' r='10'/><path d='M15 9l-6 6M9 9l6 6' stroke='white' stroke-width='2.2' stroke-linecap='round'/></svg>",
        )
        verdict_desc = "Elevated forensic or solvency stress. Hold disbursement pending forensic audit of receivables & KAMs."

    return {
        "cews_score": cews_score,
        "verdict": verdict,
        "risk_lbl": risk_lbl,
        "pill_cls": pill_cls,
        "ring_color": ring_color,
        "icon_svg": icon_svg,
        "verdict_desc": verdict_desc,
        "pillar_scores": pillar_scores,
        "metrics": metrics,
        "m_components": {"DSRI": dsri_c, "GMI": gmi_c, "AQI": aqi_c, "SGI": sgi_c, "DEPI": depi_c, "SGAI": sgai_c, "LVGI": lvgi_c, "TATA": tata_c},
        "c_flags": c_flags,
        "benford": benford,
    }


def make_donut_svg(score: int, color: str) -> str:
    r = 34
    circ = 2 * math.pi * r
    dash = circ * (score / 100.0)
    return f"""
    <svg width="86" height="86" viewBox="0 0 86 86" style="flex-shrink:0;">
      <circle cx="43" cy="43" r="{r}" fill="none" stroke="#e2e8f0" stroke-width="8"/>
      <circle cx="43" cy="43" r="{r}" fill="none" stroke="{color}" stroke-width="8"
              stroke-dasharray="{dash:.1f} {circ:.1f}" stroke-linecap="round"
              transform="rotate(-90 43 43)"/>
      <text x="43" y="42" text-anchor="middle" font-size="20" font-weight="800" fill="#0f172a">{score}</text>
      <text x="43" y="56" text-anchor="middle" font-size="10" font-weight="600" fill="#94a3b8">/ 100</text>
    </svg>
    """


def build_credit_memo(data: dict, res: dict) -> str:
    flags = [m for m in res["metrics"] if m["status"] == "Flag"]
    watches = [m for m in res["metrics"] if m["status"] == "Watch"]
    safes = [m for m in res["metrics"] if m["status"] == "Safe"]
    t = data["years"][0]
    scale, u = data["scale"], data["unit_label"]

    rev_str = f"{t['revenue']/scale:,.0f} {u}" if pd.notna(t["revenue"]) else "N/A"
    pat_str = f"{t['pat']/scale:,.0f} {u}" if pd.notna(t["pat"]) else "N/A"
    cfo_str = f"{t['cfo']/scale:,.0f} {u}" if pd.notna(t["cfo"]) else "N/A"

    flag_lines = "\n".join([f"- **{m['name']} ({m['fmt']})** — {m['note']}" for m in flags]) or "- None triggered at critical severity."
    watch_lines = "\n".join([f"- **{m['name']} ({m['fmt']})** — {m['note']}" for m in watches]) or "- None on watchlist."

    covenants = []
    if any(m["name"] in ("CFO / PAT", "DSRI (Receivables Index)", "Receivable Days (DSO)") and m["status"] != "Safe" for m in res["metrics"]):
        covenants.append("Quarterly Receivable Ageing & Unbilled Revenue certification by statutory auditor; cap drawing power to <90-day receivables.")
    if any(m["name"] in ("TOL / TNW", "Total Debt / EBITDA", "Interest Coverage (ICR)") and m["status"] != "Safe" for m in res["metrics"]):
        covenants.append("Financial maintenance covenant capping TOL/TNW and Total Debt/EBITDA with mandatory cash-sweep if ICR drops below 2.5x.")
    if any(m["name"] in ("Beneish M-Score", "Montier C-Score", "Benford's Law (MAD)") and m["status"] != "Safe" for m in res["metrics"]):
        covenants.append("Pre-disbursement forensic verification of Annual Report Key Audit Matters (KAM), CARO clauses, and Related Party Transactions (RPTs).")
    if not covenants:
        covenants.append("Standard pari-passu charge and annual audited financial covenant compliance certificate.")

    cov_lines = "\n".join([f"{i+1}. {c}" for i, c in enumerate(covenants)])

    return f"""### Credit Committee Decision Brief — {data['name']} (`{data['ticker']}`)
**Sector / Industry:** {data['sector']} | {data['industry']}  
**Latest Fiscal Period ({t['label']}):** Revenue: **{rev_str}** | Net Profit: **{pat_str}** | Operating Cash Flow: **{cfo_str}**  
**CEWS Composite Score:** **{res['cews_score']} / 100** — **{res['verdict']}** ({res['risk_lbl']})

#### 1. Executive Underwriting Synthesis
Across the 16-metric CEWS framework, **{data['name']}** registers **{len(safes)} Safe**, **{len(watches)} Watchlist**, and **{len(flags)} Critical Red-Flag** signals. Pillar scores stand at Forensic & Manipulation **{res['pillar_scores']['Forensic & Manip.']:.0f}/100**, Bankruptcy & Solvency **{res['pillar_scores']['Bankruptcy & Solvency']:.0f}/100**, Cash Flow & Working Capital **{res['pillar_scores']['Cash Flow & WC']:.0f}/100**, and Leverage & Efficiency **{res['pillar_scores']['Leverage & Eff.']:.0f}/100**.

#### 2. Critical Red-Flag Triggers
{flag_lines}

#### 3. Secondary Watchlist Signals
{watch_lines}

#### 4. Recommended Credit Action & Protective Covenants
**Primary Decision:** {res['verdict_desc']}
{cov_lines}

#### 5. Human-in-the-Loop Audit Verification Checklist
- Cross-check quantitative spikes (DSRI, CFO/PAT) against the Independent Auditor's Report, **Key Audit Matters (KAM)**, and **CARO** disclosures to separate genuine working-capital cycles from aggressive revenue recognition.
- Inspect off-balance-sheet **Contingent Liabilities & Bank Guarantees** before final sanction.
"""


def answer_question_offline(question: str, data: dict, res: dict) -> str:
    q = question.lower()
    if any(k in q for k in ["beneish", "m-score", "manipul", "forensic", "c-score", "montier"]):
        m1, m2 = res["metrics"][0], res["metrics"][1]
        triggered = [k for k, v in res["c_flags"].items() if v]
        return (
            f"**Forensic Check ({data['name']}):** Beneish M-Score = `{m1['fmt']}` ({m1['status']}), "
            f"Montier C-Score = `{m2['fmt']}` ({m2['status']}; triggered: {', '.join(triggered) if triggered else 'None'}), "
            f"DSRI = `{res['metrics'][2]['fmt']}`, Benford MAD = `{res['metrics'][3]['fmt']}` ({res['benford']['conformity']})."
        )
    if any(k in q for k in ["cash", "cfo", "fcf", "receiv", "dso", "working capital"]):
        cf_m = [m for m in res["metrics"] if m["pillar"] == "Cash Flow & WC"]
        return f"**Cash Flow & Working Capital ({data['name']}):**\n" + "\n".join([f"- **{m['name']}:** `{m['fmt']}` ({m['status']})" for m in cf_m])
    if any(k in q for k in ["bankrupt", "z-score", "altman", "ohlson", "o-score", "solven", "debt", "default"]):
        sol_m = [m for m in res["metrics"] if m["pillar"] == "Bankruptcy & Solvency"]
        return f"**Bankruptcy & Solvency ({data['name']}):**\n" + "\n".join([f"- **{m['name']}:** `{m['fmt']}` ({m['status']})" for m in sol_m])
    return f"**{data['name']} (`{data['ticker']}`):** CEWS = **{res['cews_score']}/100** (**{res['verdict']}**). {res['verdict_desc']}"


# ==============================================================================
# TOP DARK NAVY NAVBAR WITH SEARCH BAR ON TOP RIGHT
# ==============================================================================
if "active_ticker" not in st.session_state:
    st.session_state.active_ticker = "MARICO"

with st.container(key="top_navbar"):
    nav_left, nav_right = st.columns([1.65, 1.0], vertical_alignment="center")
    with nav_left:
        st.markdown(
            """
            <div class="brand-wrap">
                <div class="brand-shield">
                    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
                    </svg>
                </div>
                <div>
                    <div class="brand-title-row">
                        <span class="brand-title">CEWS</span>
                        <span class="brand-pill">CREDIT &amp; FORENSIC AI</span>
                    </div>
                    <div class="brand-sub">Sector-Agnostic Credit Early-Warning &amp; Forensic Analytics System</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with nav_right:
        with st.form(key="ticker_search_form", border=False):
            s_col1, s_col2 = st.columns([3.2, 1.1])
            with s_col1:
                typed = st.text_input(
                    "Search Ticker",
                    value=st.session_state.active_ticker,
                    placeholder="Search NSE/BSE ticker (e.g., MARICO, RVNL, TCS)...",
                    label_visibility="collapsed",
                )
            with s_col2:
                submitted = st.form_submit_button("🔍 Search")
            if submitted and typed.strip():
                st.session_state.active_ticker = typed.strip().upper()


# ==============================================================================
# FETCH LIVE DATA & COMPUTE CEWS
# ==============================================================================
with st.container(key="main_body"):
    with st.spinner(f"Fetching live financial statements for {st.session_state.active_ticker}..."):
        data = fetch_company_data(st.session_state.active_ticker)

    if "error" in data:
        st.error(data["error"])
        st.stop()

    res = compute_cews(data)
    t0 = data["years"][0]
    scale, unit, unit_full = data["scale"], data["unit_label"], data["unit_full"]
    n_yrs = len(data["years"])

    # 4 CLEAN TABS MATCHING THE EXECUTIVE INTERFACE
    tab1, tab2, tab3, tab4 = st.tabs([
        "🧭 Executive Triage Overview",
        "🧮 16-Metric Forensic Matrix",
        "🔬 Forensic Lab & Benford's Law",
        "✨ AI Credit Committee Memo",
    ])

    # --------------------------------------------------------------------------
    # TAB 1: EXECUTIVE TRIAGE OVERVIEW
    # --------------------------------------------------------------------------
    with tab1:
        st.markdown(
            f"""
            <div class="comp-header">
                <div>
                    <div class="comp-name">{data['name']}<span class="comp-tag">{data['ticker']} • {data['sector']}</span></div>
                    <div class="comp-sub">All figures in {unit_full} &bull; Multi-year forensic &amp; credit underwriting view</div>
                </div>
                <div class="fy-meta">🕒 Latest FY: <strong>{t0['label']}</strong> ({n_yrs}-Yr Window)</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        flag_cnt = sum(1 for m in res["metrics"] if m["status"] == "Flag")
        watch_cnt = sum(1 for m in res["metrics"] if m["status"] == "Watch")
        safe_cnt = sum(1 for m in res["metrics"] if m["status"] == "Safe")

        rev_v = f"₹{t0['revenue']/scale:,.0f} Cr" if (data["currency"] == "INR" and pd.notna(t0["revenue"])) else (f"{t0['revenue']/scale:,.1f} {unit}" if pd.notna(t0["revenue"]) else "N/A")
        pat_v = f"₹{t0['pat']/scale:,.0f} Cr" if (data["currency"] == "INR" and pd.notna(t0["pat"])) else (f"{t0['pat']/scale:,.1f} {unit}" if pd.notna(t0["pat"]) else "N/A")
        cfo_v = f"₹{t0['cfo']/scale:,.0f} Cr" if (data["currency"] == "INR" and pd.notna(t0["cfo"])) else (f"{t0['cfo']/scale:,.1f} {unit}" if pd.notna(t0["cfo"]) else "N/A")
        cfo_cls = "snap-v-green" if (pd.notna(t0["cfo"]) and t0["cfo"] >= 0) else "snap-v-red"

        # 4 UNIFORM WHITE KPI CARDS
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            st.markdown(
                f"""
                <div class="dash-card">
                    <div class="donut-row">
                        {make_donut_svg(res['cews_score'], res['ring_color'])}
                        <div>
                            <div class="card-kicker">CEWS COMPOSITE</div>
                            <div style="font-size:1.05rem;font-weight:800;color:{res['ring_color']};margin:3px 0;">{res['risk_lbl']}</div>
                            <div class="card-desc" style="font-size:0.76rem;">Weighted across 4 pillars &amp; 16 metrics</div>
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with k2:
            st.markdown(
                f"""
                <div class="dash-card">
                    <div>
                        <div class="card-top">
                            <span class="card-kicker">CREDIT VERDICT</span>
                            {res['icon_svg']}
                        </div>
                        <div class="{res['pill_cls']}">{res['verdict']}</div>
                        <div class="card-desc">{res['verdict_desc']}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with k3:
            st.markdown(
                f"""
                <div class="dash-card">
                    <div>
                        <div class="card-top">
                            <span class="card-kicker">FORENSIC &amp; CREDIT ALERTS</span>
                            <svg width="18" height="18" viewBox="0 0 24 24" fill="#ef4444"><path d="M12 2L1 21h22L12 2zm0 5l7.5 13h-15L12 7zm-1 5v4h2v-4h-2zm0 5v2h2v-2h-2z"/></svg>
                        </div>
                        <div class="alert-counts">
                            <div><span class="cnt-red">{flag_cnt}</span><span class="cnt-lbl">Red Flags</span></div>
                            <div><span class="cnt-amber">{watch_cnt}</span><span class="cnt-lbl">Watch</span></div>
                        </div>
                    </div>
                    <div class="safe-foot">{safe_cnt} Safe metrics out of 16</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with k4:
            curr_sym = "₹" if data["currency"] == "INR" else "$"
            st.markdown(
                f"""
                <div class="dash-card">
                    <div>
                        <div class="card-top">
                            <span class="card-kicker">LATEST FY SNAPSHOT</span>
                            <span style="color:#2563eb;font-weight:800;font-size:1.1rem;">{curr_sym}</span>
                        </div>
                        <div class="snap-row"><span class="snap-k">Revenue</span><span class="snap-v">{rev_v}</span></div>
                        <div class="snap-row"><span class="snap-k">Net Profit (PAT)</span><span class="snap-v">{pat_v}</span></div>
                        <div class="snap-row"><span class="snap-k">Operating Cash (CFO)</span><span class="{cfo_cls}">{cfo_v}</span></div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        # 2 LARGE WHITE CHART CARDS SIDE-BY-SIDE
        ch_left, ch_right = st.columns([1.0, 1.35])

        with ch_left:
            st.markdown(
                """
                <div class="chart-card">
                    <div class="chart-title">4-Pillar CEWS Risk Profile</div>
                    <div class="chart-sub">Higher score (0–100) indicates stronger credit &amp; forensic health</div>
                """,
                unsafe_allow_html=True,
            )
            pillars = ["Forensic & Manip.", "Bankruptcy & Solvency", "Cash Flow & WC", "Leverage & Eff."]
            p_vals = [res["pillar_scores"][p] for p in pillars]
            fig_radar = go.Figure()
            fig_radar.add_trace(
                go.Scatterpolar(
                    r=p_vals + [p_vals[0]],
                    theta=pillars + [pillars[0]],
                    fill="toself",
                    fillcolor="rgba(37, 99, 235, 0.16)",
                    line=dict(color="#2563eb", width=2.5),
                    marker=dict(size=6, color="#2563eb"),
                )
            )
            fig_radar.update_layout(
                polar=dict(
                    bgcolor="#ffffff",
                    radialaxis=dict(visible=True, range=[0, 100], showticklabels=False, gridcolor="#e2e8f0"),
                    angularaxis=dict(gridcolor="#e2e8f0", tickfont=dict(color="#334155", size=11)),
                ),
                paper_bgcolor="#ffffff",
                showlegend=False,
                height=340,
                margin=dict(l=65, r=65, t=30, b=30),
            )
            st.plotly_chart(fig_radar, width="stretch", config={"displayModeBar": False})
            st.markdown("</div>", unsafe_allow_html=True)

        with ch_right:
            st.markdown(
                """
                <div class="chart-card">
                    <div class="chart-title">Earnings Quality: Revenue vs. PAT vs. Operating Cash Flow</div>
                    <div class="chart-sub">Persistent divergence between PAT and CFO is a primary forensic red flag</div>
                """,
                unsafe_allow_html=True,
            )
            yrs_rev = list(reversed(data["years"]))
            labels = [y["label"] for y in yrs_rev]
            revs = [y["revenue"] / scale if pd.notna(y["revenue"]) else 0 for y in yrs_rev]
            pats = [y["pat"] / scale if pd.notna(y["pat"]) else 0 for y in yrs_rev]
            cfos = [y["cfo"] / scale if pd.notna(y["cfo"]) else 0 for y in yrs_rev]

            fig_combo = go.Figure()
            fig_combo.add_trace(go.Bar(name="Net Profit (PAT)", x=labels, y=pats, marker_color="#3b82f6", marker_cornerradius=4, yaxis="y"))
            fig_combo.add_trace(go.Bar(name="Operating Cash (CFO)", x=labels, y=cfos, marker_color="#10b981", marker_cornerradius=4, yaxis="y"))
            fig_combo.add_trace(
                go.Scatter(
                    name="Revenue", x=labels, y=revs, mode="lines+markers",
                    line=dict(color="#0f172a", width=2.5),
                    marker=dict(size=7, color="#0f172a"),
                    yaxis="y2",
                )
            )
            fig_combo.update_layout(
                barmode="group",
                paper_bgcolor="#ffffff",
                plot_bgcolor="#ffffff",
                font=dict(color="#334155", size=11),
                yaxis=dict(title=f"PAT & CFO ({unit})", gridcolor="#f1f5f9", zerolinecolor="#cbd5e1"),
                yaxis2=dict(title=f"Revenue ({unit})", overlaying="y", side="right", showgrid=False),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                height=340,
                margin=dict(l=20, r=20, t=30, b=25),
            )
            st.plotly_chart(fig_combo, width="stretch", config={"displayModeBar": False})
            st.markdown("</div>", unsafe_allow_html=True)

        # PRIORITY ALERTS SECTION
        st.markdown("<div style='height:18px;'></div>", unsafe_allow_html=True)
        st.markdown("#### Priority Early-Warning Alerts")
        alerts = sorted([m for m in res["metrics"] if m["status"] in ("Flag", "Watch")], key=lambda x: x["score"])
        if not alerts:
            st.markdown("<div class='alert-safe'><strong>All Clear:</strong> No critical red flags or watchlist alerts triggered across all 16 metrics.</div>", unsafe_allow_html=True)
        else:
            for a in alerts[:6]:
                cls = "alert-flag" if a["status"] == "Flag" else "alert-watch"
                badge = "🔴 RED FLAG" if a["status"] == "Flag" else "🟠 WATCHLIST"
                st.markdown(
                    f"<div class='{cls}'><strong>{badge} — {a['name']}: {a['fmt']}</strong> (Threshold: {a['threshold']})<br>"
                    f"<span style='font-size:0.86rem;'>{a['note']}</span></div>",
                    unsafe_allow_html=True,
                )

    # --------------------------------------------------------------------------
    # TAB 2: 16-METRIC FORENSIC MATRIX
    # --------------------------------------------------------------------------
    with tab2:
        f1, f2 = st.columns(2)
        p_filter = f1.multiselect("Filter by Pillar", options=list(res["pillar_scores"].keys()), default=list(res["pillar_scores"].keys()))
        s_filter = f2.multiselect("Filter by Status", options=["Flag", "Watch", "Safe"], default=["Flag", "Watch", "Safe"])

        rows_html = []
        filtered_rows = []
        for m in res["metrics"]:
            if m["pillar"] in p_filter and m["status"] in s_filter:
                filtered_rows.append(m)
                b_cls = "badge-safe" if m["status"] == "Safe" else ("badge-watch" if m["status"] == "Watch" else "badge-flag")
                rows_html.append(
                    f"<tr><td>{m['id']}</td><td><strong>{m['pillar']}</strong></td><td><strong>{m['name']}</strong></td>"
                    f"<td><strong>{m['fmt']}</strong></td><td style='color:#64748b;'>{m['threshold']}</td>"
                    f"<td>{m['score']:.1f}</td><td><span class='{b_cls}'>{m['status']}</span></td>"
                    f"<td style='color:#475569;font-size:0.82rem;'>{m['note']}</td></tr>"
                )

        st.markdown(
            f"""
            <table class="matrix-table">
                <thead>
                    <tr>
                        <th>#</th><th>Pillar</th><th>Metric</th><th>Value</th>
                        <th>Benchmark</th><th>Score</th><th>Status</th><th>Credit Analyst Interpretation</th>
                    </tr>
                </thead>
                <tbody>{''.join(rows_html)}</tbody>
            </table>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
        df_export = pd.DataFrame(filtered_rows)[["id", "pillar", "name", "fmt", "threshold", "score", "status", "note"]]
        st.download_button(
            "⬇️ Download 16-Metric Audit Sheet (CSV)",
            data=df_export.to_csv(index=False).encode("utf-8"),
            file_name=f"{data['ticker']}_CEWS_16_Metrics.csv",
            mime="text/csv",
        )

    # --------------------------------------------------------------------------
    # TAB 3: FORENSIC LAB & BENFORD'S LAW
    # --------------------------------------------------------------------------
    with tab3:
        fl1, fl2, fl3, fl4 = st.columns(4)
        for col, idx_m in [(fl1, 0), (fl2, 1), (fl3, 4), (fl4, 5)]:
            m = res["metrics"][idx_m]
            b_cls = "badge-safe" if m["status"] == "Safe" else ("badge-watch" if m["status"] == "Watch" else "badge-flag")
            col.markdown(
                f"""
                <div class="dash-card" style="min-height:130px;">
                    <div class="card-top"><span class="card-kicker">{m['name']}</span><span class="{b_cls}">{m['status']}</span></div>
                    <div style="font-size:1.7rem;font-weight:800;color:#0f172a;">{m['fmt']}</div>
                    <div class="card-desc" style="font-size:0.78rem;">Benchmark: {m['threshold']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        b_left, b_right = st.columns(2)
        with b_left:
            st.markdown("<div class='chart-card'><div class='chart-title'>Beneish M-Score 8-Component Breakdown</div><div class='chart-sub'>Dashed line at 1.0x denotes YoY stability</div>", unsafe_allow_html=True)
            comp = res["m_components"]
            fig_m = go.Figure(
                go.Bar(
                    x=list(comp.keys()),
                    y=list(comp.values()),
                    marker_color=["#ef4444" if (k == "DSRI" and v > 1.3) or (k == "TATA" and v > 0.05) else "#2563eb" for k, v in comp.items()],
                    marker_cornerradius=4,
                )
            )
            fig_m.add_hline(y=1.0, line_dash="dash", line_color="#94a3b8")
            fig_m.update_layout(paper_bgcolor="#ffffff", plot_bgcolor="#ffffff", font=dict(color="#334155"), yaxis=dict(gridcolor="#f1f5f9"), height=320, margin=dict(l=20, r=20, t=20, b=20))
            st.plotly_chart(fig_m, width="stretch", config={"displayModeBar": False})
            st.markdown("</div>", unsafe_allow_html=True)

        with b_right:
            ben = res["benford"]
            st.markdown(f"<div class='chart-card'><div class='chart-title'>Newcomb-Benford's Law First-Digit Test</div><div class='chart-sub'>MAD = {ben['mad']:.4f} &bull; {ben['conformity']} ({ben['total']} items)</div>", unsafe_allow_html=True)
            digits = list(range(1, 10))
            fig_ben = go.Figure()
            fig_ben.add_trace(go.Bar(name="Observed %", x=digits, y=[ben["actual"].get(d, 0) * 100 for d in digits], marker_color="#4f46e5", marker_cornerradius=4))
            fig_ben.add_trace(go.Scatter(name="Benford Expected %", x=digits, y=[ben["expected"][d] * 100 for d in digits], mode="lines+markers", line=dict(color="#f59e0b", width=3)))
            fig_ben.update_layout(
                xaxis=dict(tickmode="linear", dtick=1, title="Leading Digit (1–9)"),
                yaxis=dict(title="Frequency (%)", gridcolor="#f1f5f9"),
                paper_bgcolor="#ffffff", plot_bgcolor="#ffffff", font=dict(color="#334155"),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                height=320, margin=dict(l=20, r=20, t=20, b=20),
            )
            st.plotly_chart(fig_ben, width="stretch", config={"displayModeBar": False})
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div style='height:18px;'></div>", unsafe_allow_html=True)
        st.markdown("#### Montier C-Score Checklist Diagnostics")
        c_cols = st.columns(3)
        for idx, (flag_name, triggered) in enumerate(res["c_flags"].items()):
            cls = "alert-flag" if triggered else "alert-safe"
            icon = "🚩 Triggered" if triggered else "✅ Clear"
            c_cols[idx % 3].markdown(f"<div class='{cls}'><strong>{icon}</strong><br>{flag_name}</div>", unsafe_allow_html=True)

    # --------------------------------------------------------------------------
    # TAB 4: AI CREDIT COMMITTEE MEMO
    # --------------------------------------------------------------------------
    with tab4:
        memo_md = build_credit_memo(data, res)
        st.markdown("<div class='memo-card'>", unsafe_allow_html=True)
        st.markdown(memo_md)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)
        st.markdown("#### Ask the Credit Analyst AI")
        user_q = st.text_input("Ask a follow-up question about forensic scores, cash conversion, solvency, or loan covenants:")
        if user_q:
            st.info(answer_question_offline(user_q, data, res))
