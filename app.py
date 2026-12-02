import math
import json
import urllib.request
import urllib.error
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf

# ==============================================================================
# PAGE CONFIG & CLEAN LIGHT-MODE EXECUTIVE DASHBOARD THEME
# ==============================================================================
st.set_page_config(
    page_title="CEWS | AI-Powered Credit Early-Warning & Forensic Analytics",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    /* Global Light Canvas */
    .stApp, [data-testid="stAppViewContainer"] {
        background-color: #f1f5f9 !important;
        color: #0f172a !important;
    }
    header[data-testid="stHeader"] {
        background-color: #ffffff !important;
        border-bottom: 1px solid #e2e8f0;
    }
    section[data-testid="stSidebar"] {
        background-color: #ffffff !important;
        border-right: 1px solid #e2e8f0 !important;
    }
    section[data-testid="stSidebar"] * {
        color: #1e293b !important;
    }
    section[data-testid="stSidebar"] .stButton > button {
        background-color: #f8fafc !important;
        color: #0f172a !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        transition: all 0.15s ease;
    }
    section[data-testid="stSidebar"] .stButton > button:hover {
        background-color: #eff6ff !important;
        border-color: #3b82f6 !important;
        color: #1d4ed8 !important;
    }

    /* Typography overrides for crisp readability */
    h1, h2, h3, h4, h5, h6, p, li, label, .stMarkdown {
        color: #0f172a !important;
    }
    .stCaption, [data-testid="stCaptionContainer"] {
        color: #475569 !important;
    }

    /* Top Header Banner */
    .top-banner {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 20px 24px;
        margin-bottom: 18px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 16px;
    }
    .company-title {
        font-size: 1.55rem;
        font-weight: 800;
        color: #0f172a;
        margin: 0;
        line-height: 1.2;
    }
    .ticker-pill {
        display: inline-block;
        background: #eff6ff;
        color: #1d4ed8;
        border: 1px solid #bfdbfe;
        font-size: 0.8rem;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 999px;
        margin-left: 8px;
        vertical-align: middle;
    }
    .company-meta {
        font-size: 0.88rem;
        color: #475569;
        margin-top: 6px;
    }

    /* Verdict Badges */
    .verdict-green {
        background: #ecfdf5;
        border: 1.5px solid #10b981;
        color: #065f46;
        border-radius: 12px;
        padding: 12px 18px;
        text-align: right;
        min-width: 240px;
    }
    .verdict-amber {
        background: #fffbeb;
        border: 1.5px solid #f59e0b;
        color: #92400e;
        border-radius: 12px;
        padding: 12px 18px;
        text-align: right;
        min-width: 240px;
    }
    .verdict-red {
        background: #fef2f2;
        border: 1.5px solid #ef4444;
        color: #991b1b;
        border-radius: 12px;
        padding: 12px 18px;
        text-align: right;
        min-width: 240px;
    }
    .verdict-score {
        font-size: 1.35rem;
        font-weight: 800;
        line-height: 1.1;
    }
    .verdict-label {
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.04em;
        margin-top: 3px;
    }

    /* KPI Dashboard Cards */
    .kpi-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-top: 4px solid #2563eb;
        border-radius: 12px;
        padding: 16px 18px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        margin-bottom: 14px;
    }
    .kpi-card.green { border-top-color: #10b981; }
    .kpi-card.amber { border-top-color: #f59e0b; }
    .kpi-card.red { border-top-color: #ef4444; }
    .kpi-card.indigo { border-top-color: #6366f1; }

    .kpi-title {
        font-size: 0.76rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #64748b;
        margin-bottom: 6px;
    }
    .kpi-value {
        font-size: 1.65rem;
        font-weight: 800;
        color: #0f172a;
        line-height: 1.15;
    }
    .kpi-sub {
        font-size: 0.8rem;
        color: #475569;
        margin-top: 4px;
    }

    /* Alert Cards */
    .alert-flag {
        background: #fef2f2;
        border: 1px solid #fecaca;
        border-left: 4px solid #ef4444;
        color: #7f1d1d;
        padding: 12px 16px;
        border-radius: 8px;
        margin-bottom: 10px;
    }
    .alert-watch {
        background: #fffbeb;
        border: 1px solid #fde68a;
        border-left: 4px solid #f59e0b;
        color: #78350f;
        padding: 12px 16px;
        border-radius: 8px;
        margin-bottom: 10px;
    }
    .alert-safe {
        background: #ecfdf5;
        border: 1px solid #a7f3d0;
        border-left: 4px solid #10b981;
        color: #064e3b;
        padding: 12px 16px;
        border-radius: 8px;
        margin-bottom: 10px;
    }

    /* Tabs Styling */
    button[data-baseweb="tab"] {
        background-color: transparent !important;
        color: #475569 !important;
        font-weight: 600 !important;
        padding: 10px 16px !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #1d4ed8 !important;
        border-bottom-color: #2563eb !important;
    }

    /* Memo Card */
    .memo-box {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 24px 28px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==============================================================================
# DATA FETCHING & PARSING (LIVE YAHOO FINANCE)
# ==============================================================================
def _normalize_ticker(raw_ticker: str, exchange: str) -> str:
    t = raw_ticker.strip().upper()
    if not t:
        return "RVNL.NS"
    if "." in t:
        return t
    if exchange == "NSE (.NS)":
        return f"{t}.NS"
    if exchange == "BSE (.BO)":
        return f"{t}.BO"
    return t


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
def fetch_company_data(ticker_symbol: str) -> dict:
    tk = yf.Ticker(ticker_symbol)
    try:
        info = tk.info or {}
    except Exception:
        info = {}

    inc = tk.income_stmt
    bs = tk.balance_sheet
    cf = tk.cashflow

    if inc is None or inc.empty or bs is None or bs.empty:
        return {"error": f"No annual financial statements returned for '{ticker_symbol}'. Verify the ticker symbol (e.g., RVNL.NS, MPHASIS.NS, LT.NS, TCS.NS)."}

    common_cols = sorted(
        list(set(inc.columns).intersection(set(bs.columns))),
        reverse=True,
    )
    if len(common_cols) < 2:
        common_cols = sorted(list(inc.columns), reverse=True)

    if len(common_cols) < 2:
        return {"error": f"Insufficient multi-year history (< 2 fiscal years) for '{ticker_symbol}'."}

    currency = info.get("currency", "INR")
    scale = 1e7 if currency == "INR" else 1e6
    unit_label = "₹ Cr" if currency == "INR" else f"{currency} Mn"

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
                "date": col,
                "label": yr_label,
                "revenue": rev,
                "cogs": cogs,
                "gross_profit": gross_profit,
                "ebitda": ebitda,
                "ebit": ebit,
                "dep": abs(dep) if not pd.isna(dep) else np.nan,
                "sga": sga,
                "interest": interest,
                "pat": pat,
                "total_assets": total_assets,
                "curr_assets": curr_assets,
                "curr_liab": curr_liab,
                "cash": cash,
                "receivables": receivables,
                "inventory": inventory,
                "ppe": ppe,
                "intangibles": intangibles,
                "total_liab": total_liab,
                "equity": equity,
                "retained_earnings": retained_earnings,
                "total_debt": total_debt,
                "cfo": cfo,
                "capex": capex,
                "fcf": fcf,
            }
        )

    benford_nums = []
    for frame in (inc, bs, cf):
        if frame is not None and not frame.empty:
            vals = frame.values.flatten()
            for v in vals:
                if pd.notna(v):
                    try:
                        fv = abs(float(v))
                        if fv >= 10:
                            benford_nums.append(fv)
                    except Exception:
                        pass

    return {
        "ticker": ticker_symbol,
        "name": info.get("longName") or info.get("shortName") or ticker_symbol,
        "sector": info.get("sector", "Unclassified"),
        "industry": info.get("industry", "N/A"),
        "market_cap": info.get("marketCap", np.nan),
        "price": info.get("currentPrice") or info.get("regularMarketPrice", np.nan),
        "currency": currency,
        "scale": scale,
        "unit_label": unit_label,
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
        if val >= good:
            return 100.0
        if val <= bad:
            return 10.0
        return 10.0 + 90.0 * (val - bad) / (good - bad)
    else:
        if val <= good:
            return 100.0
        if val >= bad:
            return 10.0
        return 10.0 + 90.0 * (bad - val) / (bad - good)


def _status_from_score(sc: float) -> str:
    if sc >= 72:
        return "Safe"
    if sc >= 45:
        return "Watch"
    return "Flag"


def compute_cews(data: dict) -> dict:
    t = data["years"][0]
    tm1 = data["years"][1]

    rec_sales_t = _safe_div(t["receivables"], t["revenue"])
    rec_sales_tm1 = _safe_div(tm1["receivables"], tm1["revenue"])
    dsri = _safe_div(rec_sales_t, rec_sales_tm1, 1.0)

    gm_t = _safe_div(t["gross_profit"], t["revenue"])
    gm_tm1 = _safe_div(tm1["gross_profit"], tm1["revenue"])
    gmi = _safe_div(gm_tm1, gm_t, 1.0) if (pd.notna(gm_t) and gm_t > 0 and pd.notna(gm_tm1)) else 1.0

    aqi_t = 1.0 - _safe_div((t["curr_assets"] or 0) + (t["ppe"] or 0), t["total_assets"]) if pd.notna(t["curr_assets"]) and pd.notna(t["ppe"]) else np.nan
    aqi_tm1 = 1.0 - _safe_div((tm1["curr_assets"] or 0) + (tm1["ppe"] or 0), tm1["total_assets"]) if pd.notna(tm1["curr_assets"]) and pd.notna(tm1["ppe"]) else np.nan
    aqi = _safe_div(aqi_t, aqi_tm1, 1.0) if (pd.notna(aqi_t) and pd.notna(aqi_tm1) and aqi_tm1 > 0) else 1.0

    sgi = _safe_div(t["revenue"], tm1["revenue"], 1.0)

    dep_rate_t = _safe_div(t["dep"], (t["dep"] or 0) + (t["ppe"] or 0)) if pd.notna(t["dep"]) and pd.notna(t["ppe"]) else np.nan
    dep_rate_tm1 = _safe_div(tm1["dep"], (tm1["dep"] or 0) + (tm1["ppe"] or 0)) if pd.notna(tm1["dep"]) and pd.notna(tm1["ppe"]) else np.nan
    depi = _safe_div(dep_rate_tm1, dep_rate_t, 1.0) if (pd.notna(dep_rate_t) and dep_rate_t > 0 and pd.notna(dep_rate_tm1)) else 1.0

    sga_t = _safe_div(t["sga"], t["revenue"])
    sga_tm1 = _safe_div(tm1["sga"], tm1["revenue"])
    sgai = _safe_div(sga_t, sga_tm1, 1.0) if (pd.notna(sga_t) and pd.notna(sga_tm1) and sga_tm1 > 0) else 1.0

    lev_t = _safe_div(t["total_liab"], t["total_assets"])
    lev_tm1 = _safe_div(tm1["total_liab"], tm1["total_assets"])
    lvgi = _safe_div(lev_t, lev_tm1, 1.0)

    tata = _safe_div((t["pat"] - t["cfo"]) if (pd.notna(t["pat"]) and pd.notna(t["cfo"])) else np.nan, t["total_assets"], 0.0)

    dsri_c = float(np.clip(dsri, 0.2, 4.0))
    gmi_c = float(np.clip(gmi, 0.2, 4.0))
    aqi_c = float(np.clip(aqi, 0.2, 4.0))
    sgi_c = float(np.clip(sgi, 0.2, 4.0))
    depi_c = float(np.clip(depi, 0.2, 4.0))
    sgai_c = float(np.clip(sgai, 0.2, 4.0))
    lvgi_c = float(np.clip(lvgi, 0.2, 4.0))
    tata_c = float(np.clip(tata, -0.5, 0.5))

    m_score = (
        -4.84
        + 0.92 * dsri_c
        + 0.528 * gmi_c
        + 0.404 * aqi_c
        + 0.892 * sgi_c
        + 0.115 * depi_c
        - 0.172 * sgai_c
        + 4.679 * tata_c
        - 0.327 * lvgi_c
    )

    dso_t = _safe_div(t["receivables"], t["revenue"]) * 365 if pd.notna(t["receivables"]) else np.nan
    dso_tm1 = _safe_div(tm1["receivables"], tm1["revenue"]) * 365 if pd.notna(tm1["receivables"]) else np.nan
    dio_t = _safe_div(t["inventory"], t["cogs"] if pd.notna(t["cogs"]) else t["revenue"]) * 365 if pd.notna(t["inventory"]) else np.nan
    dio_tm1 = _safe_div(tm1["inventory"], tm1["cogs"] if pd.notna(tm1["cogs"]) else tm1["revenue"]) * 365 if pd.notna(tm1["inventory"]) else np.nan
    cash_ta_t = _safe_div(t["cash"], t["total_assets"])
    cash_ta_tm1 = _safe_div(tm1["cash"], tm1["total_assets"])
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
    x1 = _safe_div(wc, t["total_assets"], 0.0)
    x2 = _safe_div(t["retained_earnings"], t["total_assets"], 0.0)
    x3 = _safe_div(t["ebit"], t["total_assets"], 0.0)
    x4 = _safe_div(t["equity"], t["total_liab"], 1.0)
    z_em = 3.25 + 6.56 * x1 + 3.26 * x2 + 6.72 * x3 + 1.05 * x4

    ta_scaled = max(t["total_assets"] / data["scale"], 1.0) if pd.notna(t["total_assets"]) else 100.0
    size_term = math.log(ta_scaled)
    tlta = _safe_div(t["total_liab"], t["total_assets"], 0.5)
    wcta = _safe_div(wc, t["total_assets"], 0.1)
    clca = _safe_div(t["curr_liab"], t["curr_assets"], 0.8) if pd.notna(t["curr_assets"]) and t["curr_assets"] > 0 else 1.0
    oeneg = 1.0 if (pd.notna(t["total_liab"]) and pd.notna(t["total_assets"]) and t["total_liab"] > t["total_assets"]) else 0.0
    nita = _safe_div(t["pat"], t["total_assets"], 0.05)
    futl = _safe_div(t["cfo"], t["total_liab"], 0.15)
    intwo = 1.0 if (pd.notna(t["pat"]) and pd.notna(tm1["pat"]) and t["pat"] < 0 and tm1["pat"] < 0) else 0.0
    chin = _safe_div(t["pat"] - tm1["pat"], abs(t["pat"]) + abs(tm1["pat"]), 0.0) if (pd.notna(t["pat"]) and pd.notna(tm1["pat"])) else 0.0

    o_logit = (
        -1.32
        - 0.407 * size_term
        + 6.03 * tlta
        - 1.43 * wcta
        + 0.0757 * clca
        - 1.72 * oeneg
        - 2.37 * nita
        - 1.83 * futl
        + 0.285 * intwo
        - 0.521 * chin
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
        {"id": 1, "pillar": "Forensic & Manipulation", "name": "Beneish M-Score", "value": m_score, "fmt": f"{m_score:.2f}", "threshold": "< -1.78 Safe", "score": _score_linear(m_score, -2.50, -1.20, False), "note": "Composite earnings manipulation score; values > -1.78 signal elevated accrual/revenue manipulation risk."},
        {"id": 2, "pillar": "Forensic & Manipulation", "name": "Montier C-Score", "value": float(c_score), "fmt": f"{c_score} / 6", "threshold": "<= 2 Safe | >= 4 Flag", "score": _score_linear(c_score, 1.0, 5.0, False), "note": "Six-point creative accounting checklist tracking cash-profit divergence, DSO, WIP, and depreciation shifts."},
        {"id": 3, "pillar": "Forensic & Manipulation", "name": "DSRI (Receivables Index)", "value": dsri, "fmt": f"{dsri:.2f}x", "threshold": "<= 1.15x Safe | > 1.46x Flag", "score": _score_linear(dsri, 1.05, 1.60, False), "note": "Measures whether receivables are growing faster than sales—primary red flag for aggressive billing."},
        {"id": 4, "pillar": "Forensic & Manipulation", "name": "Benford's Law (MAD)", "value": mad, "fmt": f"{mad:.4f}" if pd.notna(mad) else "N/A", "threshold": "<= 0.012 Acceptable", "score": _score_linear(mad, 0.008, 0.025, False), "note": f"First-digit Mean Absolute Deviation across {benford['total']} line items ({benford['conformity']})."},
        {"id": 5, "pillar": "Bankruptcy & Solvency", "name": "Altman Z-Score (EM)", "value": z_em, "fmt": f"{z_em:.2f}", "threshold": "> 5.85 Safe | < 4.15 Distress", "score": _score_linear(z_em, 6.20, 3.20, True), "note": "Emerging-market multi-variable distress predictor combining liquidity, retained earnings, EBIT, and equity cushion."},
        {"id": 6, "pillar": "Bankruptcy & Solvency", "name": "Ohlson O-Score (Default Prob.)", "value": o_prob * 100, "fmt": f"{o_prob * 100:.1f}%", "threshold": "< 15% Safe | > 50% High Risk", "score": _score_linear(o_prob * 100, 10.0, 60.0, False), "note": f"Logit probability of financial distress within 12 months (raw O-Score logit = {o_logit:.2f})."},
        {"id": 7, "pillar": "Bankruptcy & Solvency", "name": "TOL / TNW", "value": tol_tnw, "fmt": f"{tol_tnw:.2f}x" if pd.notna(tol_tnw) else "N/A", "threshold": "<= 2.0x Safe | > 3.5x Flag", "score": _score_linear(tol_tnw, 1.2, 4.0, False), "note": "Total Outside Liabilities to Tangible Net Worth—captures payables, advances, and off-debt obligations."},
        {"id": 8, "pillar": "Bankruptcy & Solvency", "name": "Interest Coverage (ICR)", "value": icr, "fmt": f"{icr:.1f}x" if icr < 25 else ">25x (Low Debt)", "threshold": ">= 4.0x Safe | < 2.0x Flag", "score": _score_linear(min(icr, 15.0), 8.0, 1.5, True), "note": "Operating profit cushion available to meet scheduled interest payments."},
        {"id": 9, "pillar": "Cash Flow & Working Capital", "name": "CFO / PAT", "value": cfo_pat, "fmt": f"{cfo_pat:.2f}x" if pd.notna(cfo_pat) else "N/A", "threshold": ">= 0.85x Safe | < 0.50x Flag", "score": _score_linear(cfo_pat, 1.0, 0.25, True), "note": "Cash conversion ratio—tests whether reported net profits materialize into operating cash."},
        {"id": 10, "pillar": "Cash Flow & Working Capital", "name": "CFO / EBITDA", "value": cfo_ebitda, "fmt": f"{cfo_ebitda:.2f}x" if pd.notna(cfo_ebitda) else "N/A", "threshold": ">= 0.70x Safe | < 0.40x Flag", "score": _score_linear(cfo_ebitda, 0.80, 0.20, True), "note": "Operating cash realization before financing and tax effects."},
        {"id": 11, "pillar": "Cash Flow & Working Capital", "name": "Free Cash Flow Margin", "value": fcf_margin, "fmt": f"{fcf_margin:.1f}%" if pd.notna(fcf_margin) else "N/A", "threshold": ">= 5% Safe | < 0% Cash Burn", "score": _score_linear(fcf_margin, 8.0, -6.0, True), "note": "Cash remaining after capex as a % of revenue to service debt principal."},
        {"id": 12, "pillar": "Cash Flow & Working Capital", "name": "Receivable Days (DSO)", "value": dso_t, "fmt": f"{dso_t:.0f} days" if pd.notna(dso_t) else "N/A", "threshold": "<= 75d Safe | > 120d Stretch", "score": _score_linear(dso_t, 55.0, 150.0, False), "note": "Average collection period; elevated DSO signals working-capital lockup or dispute risk."},
        {"id": 13, "pillar": "Leverage, Liquidity & Efficiency", "name": "Total Debt / EBITDA", "value": debt_ebitda, "fmt": f"{debt_ebitda:.2f}x" if pd.notna(debt_ebitda) else "N/A", "threshold": "<= 2.0x Safe | > 4.0x Flag", "score": _score_linear(debt_ebitda, 1.0, 4.5, False), "note": "Years of operating profit needed to extinguish total debt obligations."},
        {"id": 14, "pillar": "Leverage, Liquidity & Efficiency", "name": "Current Ratio", "value": curr_ratio, "fmt": f"{curr_ratio:.2f}x" if pd.notna(curr_ratio) else "N/A", "threshold": ">= 1.33x Safe | < 1.0x Stress", "score": _score_linear(curr_ratio, 1.50, 0.85, True), "note": "Short-term liquidity buffer against obligations falling due within 12 months."},
        {"id": 15, "pillar": "Leverage, Liquidity & Efficiency", "name": "ROCE", "value": roce, "fmt": f"{roce:.1f}%" if pd.notna(roce) else "N/A", "threshold": ">= 15% Strong | < 8% Weak", "score": _score_linear(roce, 18.0, 6.0, True), "note": "Return on Capital Employed—separates genuine capital efficiency from accounting margin optics."},
        {"id": 16, "pillar": "Leverage, Liquidity & Efficiency", "name": "Operating Profit Margin (OPM)", "value": opm, "fmt": f"{opm:.1f}%" if pd.notna(opm) else "N/A", "threshold": ">= 12% Healthy | < 6% Thin", "score": _score_linear(opm, 16.0, 5.0, True), "note": "EBITDA margin; thin margins leave minimal room to absorb cost overruns or rate hikes."},
    ]

    for m in metrics:
        m["status"] = _status_from_score(m["score"])

    weights = {
        "Forensic & Manipulation": 0.30,
        "Bankruptcy & Solvency": 0.25,
        "Cash Flow & Working Capital": 0.25,
        "Leverage, Liquidity & Efficiency": 0.20,
    }
    pillar_scores = {p: float(np.mean([m["score"] for m in metrics if m["pillar"] == p])) for p in weights}
    cews_score = sum(pillar_scores[p] * weights[p] for p in weights)

    if cews_score >= 75:
        verdict, tier, verdict_cls, accent = "APPROVE CREDIT LIMIT", "Low Risk (Green)", "verdict-green", "green"
        action = "Sanction working-capital/term facilities under standard pricing and annual financial covenant review."
    elif cews_score >= 50:
        verdict, tier, verdict_cls, accent = "APPROVE WITH COVENANTS & MONITORING", "Moderate / Watchlist (Amber)", "verdict-amber", "amber"
        action = "Restrict sanction to ring-fenced TRA/escrow structures, enforce quarterly receivable ageing audits, and cap TOL/TNW."
    else:
        verdict, tier, verdict_cls, accent = "DECLINE / ESCALATE TO FORENSIC COMMITTEE", "High Risk (Red)", "verdict-red", "red"
        action = "Hold disbursement. Trigger mandatory forensic audit of unbilled revenues, KAM/CARO disclosures, and cash conversion."

    return {
        "cews_score": round(cews_score, 1),
        "verdict": verdict,
        "tier": tier,
        "verdict_cls": verdict_cls,
        "accent": accent,
        "action": action,
        "pillar_scores": pillar_scores,
        "metrics": metrics,
        "m_components": {"DSRI": dsri_c, "GMI": gmi_c, "AQI": aqi_c, "SGI": sgi_c, "DEPI": depi_c, "SGAI": sgai_c, "LVGI": lvgi_c, "TATA": tata_c},
        "c_flags": c_flags,
        "benford": benford,
    }


# ==============================================================================
# AI CREDIT COMMITTEE MEMO & INTERACTIVE ANALYST
# ==============================================================================
def build_credit_memo(data: dict, res: dict) -> str:
    flags = [m for m in res["metrics"] if m["status"] == "Flag"]
    watches = [m for m in res["metrics"] if m["status"] == "Watch"]
    safes = [m for m in res["metrics"] if m["status"] == "Safe"]
    t = data["years"][0]
    scale, u = data["scale"], data["unit_label"]

    rev_str = f"{t['revenue']/scale:,.1f} {u}" if pd.notna(t["revenue"]) else "N/A"
    pat_str = f"{t['pat']/scale:,.1f} {u}" if pd.notna(t["pat"]) else "N/A"
    cfo_str = f"{t['cfo']/scale:,.1f} {u}" if pd.notna(t["cfo"]) else "N/A"

    flag_lines = "\n".join([f"- **{m['name']} ({m['fmt']})** — {m['note']}" for m in flags]) or "- None triggered at critical severity."
    watch_lines = "\n".join([f"- **{m['name']} ({m['fmt']})** — {m['note']}" for m in watches]) or "- None on watchlist."

    covenants = []
    if any(m["name"] in ("CFO / PAT", "DSRI (Receivables Index)", "Receivable Days (DSO)") and m["status"] != "Safe" for m in res["metrics"]):
        covenants.append("Quarterly Receivable Ageing & Unbilled Revenue certification by statutory auditor; link drawing power strictly to <90-day receivables.")
    if any(m["name"] in ("TOL / TNW", "Total Debt / EBITDA", "Interest Coverage (ICR)") and m["status"] != "Safe" for m in res["metrics"]):
        covenants.append("Financial maintenance covenant capping TOL/TNW and Total Debt/EBITDA with mandatory cash-sweep if ICR falls below 2.5x.")
    if any(m["name"] in ("Beneish M-Score", "Montier C-Score", "Benford's Law (MAD)") and m["status"] != "Safe" for m in res["metrics"]):
        covenants.append("Pre-disbursement forensic verification of Annual Report Key Audit Matters (KAM), CARO clauses, and Related Party Transactions (RPTs).")
    if not covenants:
        covenants.append("Standard pari-passu charge and annual audited financial covenant compliance certificate.")

    cov_lines = "\n".join([f"{i+1}. {c}" for i, c in enumerate(covenants)])

    return f"""### Credit Committee Decision Brief — {data['name']} (`{data['ticker']}`)
**Sector / Industry:** {data['sector']} | {data['industry']}  
**Latest Fiscal Period ({t['label']}):** Revenue: **{rev_str}** | Net Profit: **{pat_str}** | Operating Cash Flow: **{cfo_str}**  
**CEWS Composite Score:** **{res['cews_score']} / 100** — **{res['verdict']}** ({res['tier']})

#### 1. Executive Underwriting Synthesis
Across the 16-metric CEWS framework, **{data['name']}** registers **{len(safes)} Safe**, **{len(watches)} Watchlist**, and **{len(flags)} Critical Red-Flag** signals. Pillar performance stands at Forensic & Manipulation **{res['pillar_scores']['Forensic & Manipulation']:.0f}/100**, Bankruptcy & Solvency **{res['pillar_scores']['Bankruptcy & Solvency']:.0f}/100**, Cash Flow & Working Capital **{res['pillar_scores']['Cash Flow & Working Capital']:.0f}/100**, and Leverage/Efficiency **{res['pillar_scores']['Leverage, Liquidity & Efficiency']:.0f}/100**.

#### 2. Critical Red-Flag Triggers
{flag_lines}

#### 3. Secondary Watchlist Signals
{watch_lines}

#### 4. Recommended Credit Action & Protective Covenants
**Primary Decision:** {res['action']}
{cov_lines}

#### 5. Human-in-the-Loop Audit Verification Checklist
- Cross-check quantitative spikes (DSRI, CFO/PAT) against the Independent Auditor's Report, **Key Audit Matters (KAM)**, and **CARO** disclosures to distinguish genuine project/working-capital cycles from aggressive revenue recognition.
- Inspect off-balance-sheet **Contingent Liabilities & Bank Guarantees** (not captured in standard Yahoo Finance balance sheet rows).
"""


def ask_gemini_api(api_key: str, prompt: str) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            return body["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        return f"Live Gemini API call failed ({e}). Falling back to built-in analytical engine."


def answer_question_offline(question: str, data: dict, res: dict) -> str:
    q = question.lower()
    if any(k in q for k in ["beneish", "m-score", "manipul", "forensic", "c-score", "montier"]):
        m1, m2 = res["metrics"][0], res["metrics"][1]
        triggered = [k for k, v in res["c_flags"].items() if v]
        return (
            f"**Forensic Earnings Check for {data['name']}:**\n"
            f"- **Beneish M-Score:** `{m1['fmt']}` ({m1['status']}; threshold < -1.78).\n"
            f"- **Montier C-Score:** `{m2['fmt']}` ({m2['status']}). Triggered flags: {', '.join(triggered) if triggered else 'None'}.\n"
            f"- **DSRI:** `{res['metrics'][2]['fmt']}` | **Benford MAD:** `{res['metrics'][3]['fmt']}` ({res['benford']['conformity']})."
        )
    if any(k in q for k in ["cash", "cfo", "fcf", "receiv", "dso", "working capital"]):
        cf_metrics = [m for m in res["metrics"] if m["pillar"] == "Cash Flow & Working Capital"]
        return f"**Cash Flow & Working Capital Diagnostic ({data['name']}):**\n" + "\n".join([f"- **{m['name']}:** `{m['fmt']}` ({m['status']}) — {m['note']}" for m in cf_metrics])
    if any(k in q for k in ["bankrupt", "z-score", "altman", "ohlson", "o-score", "solven", "debt", "default"]):
        sol_metrics = [m for m in res["metrics"] if m["pillar"] == "Bankruptcy & Solvency"]
        return f"**Bankruptcy & Solvency Profile ({data['name']}):**\n" + "\n".join([f"- **{m['name']}:** `{m['fmt']}` ({m['status']}) — {m['note']}" for m in sol_metrics])
    if any(k in q for k in ["covenant", "approve", "lend", "decision", "recommend", "risk"]):
        return f"**Credit Verdict:** **{res['verdict']}** (CEWS `{res['cews_score']}/100`).\n\n{res['action']}"
    flags = [m for m in res["metrics"] if m["status"] == "Flag"]
    top = ", ".join([f"{m['name']} ({m['fmt']})" for m in flags]) if flags else "no critical red flags"
    return f"For **{data['name']}** (`{data['ticker']}`), CEWS is **{res['cews_score']}/100** (**{res['verdict']}**). Key pressure points: {top}. Ask about *forensic scores*, *cash flow*, *solvency/default*, or *covenants*."


# ==============================================================================
# SIDEBAR CONTROLS
# ==============================================================================
with st.sidebar:
    st.markdown("## 🛡️ CEWS Credit AI")
    st.caption("Live NSE / BSE Financial Forensics & Credit Early-Warning System")

    exchange = st.selectbox("Default Exchange Suffix", ["NSE (.NS)", "BSE (.BO)", "Global / Exact Ticker"], index=0)

    if "selected_ticker" not in st.session_state:
        st.session_state.selected_ticker = "RVNL.NS"

    raw_input = st.text_input(
        "Enter Any Listed Company Ticker",
        value=st.session_state.selected_ticker,
        help="Examples: RVNL.NS, ENGINERSIN.NS, MPHASIS.NS, LT.NS, TCS.NS, RELIANCE.NS, ETERNAL.NS",
    )
    ticker = _normalize_ticker(raw_input, exchange)

    st.markdown("**Quick-Load Benchmarks (1-Click):**")
    q_cols = st.columns(2)
    presets = [
        ("RVNL", "RVNL.NS"),
        ("Engineers India", "ENGINERSIN.NS"),
        ("Mphasis", "MPHASIS.NS"),
        ("L&T", "LT.NS"),
        ("TCS", "TCS.NS"),
        ("Reliance", "RELIANCE.NS"),
    ]
    for idx, (label, sym) in enumerate(presets):
        if q_cols[idx % 2].button(label, width="stretch"):
            st.session_state.selected_ticker = sym
            st.rerun()

    st.divider()
    gemini_key = st.text_input(
        "Optional: Gemini API Key",
        type="password",
        help="Leave blank to use the built-in deterministic Credit AI engine, or paste a free Gemini API key for live LLM memos.",
    )
    st.caption("Data Source: Live Yahoo Finance (`yfinance`) • 16-Metric CEWS Engine")


# ==============================================================================
# MAIN EXECUTION
# ==============================================================================
with st.spinner(f"Fetching live financial statements for {ticker}..."):
    data = fetch_company_data(ticker)

if "error" in data:
    st.error(data["error"])
    st.info("Tip: For Indian stocks listed on NSE, add `.NS` (e.g., `RVNL.NS`, `MPHASIS.NS`, `ENGINERSIN.NS`, `LT.NS`). For BSE, add `.BO`.")
    st.stop()

res = compute_cews(data)
t0 = data["years"][0]
scale = data["scale"]
unit = data["unit_label"]

# Top Executive Banner
st.markdown(
    f"""
    <div class="top-banner">
        <div>
            <div class="company-title">{data['name']}<span class="ticker-pill">{data['ticker']}</span></div>
            <div class="company-meta">
                <strong>Sector:</strong> {data['sector']} &nbsp;|&nbsp;
                <strong>Industry:</strong> {data['industry']} &nbsp;|&nbsp;
                <strong>Latest Filing:</strong> {t0['label']} &nbsp;|&nbsp;
                <strong>Units:</strong> {unit}
            </div>
        </div>
        <div class="{res['verdict_cls']}">
            <div class="verdict-score">CEWS: {res['cews_score']} / 100</div>
            <div class="verdict-label">{res['verdict']}</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Executive Triage",
    "🧮 16-Metric Matrix",
    "🔬 Forensic Lab & Benford",
    "🤖 AI Credit Memo & Q&A",
    "📋 Live Multi-Company Screener",
])

# ------------------------------------------------------------------------------
# TAB 1: EXECUTIVE TRIAGE OVERVIEW
# ------------------------------------------------------------------------------
with tab1:
    rev_txt = f"{t0['revenue']/scale:,.1f} {unit}" if pd.notna(t0["revenue"]) else "N/A"
    pat_txt = f"{t0['pat']/scale:,.1f} {unit}" if pd.notna(t0["pat"]) else "N/A"
    cfo_txt = f"{t0['cfo']/scale:,.1f} {unit}" if pd.notna(t0["cfo"]) else "N/A"
    flag_cnt = sum(1 for m in res["metrics"] if m["status"] == "Flag")

    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(
        f"<div class='kpi-card {res['accent']}'><div class='kpi-title'>CEWS Composite Score</div>"
        f"<div class='kpi-value'>{res['cews_score']} / 100</div><div class='kpi-sub'>{res['tier']} • {flag_cnt} Red Flags</div></div>",
        unsafe_allow_html=True,
    )
    k2.markdown(
        f"<div class='kpi-card'><div class='kpi-title'>Revenue ({t0['label']})</div>"
        f"<div class='kpi-value'>{rev_txt}</div><div class='kpi-sub'>Latest audited annual top line</div></div>",
        unsafe_allow_html=True,
    )
    k3.markdown(
        f"<div class='kpi-card indigo'><div class='kpi-title'>Net Profit ({t0['label']})</div>"
        f"<div class='kpi-value'>{pat_txt}</div><div class='kpi-sub'>OPM: {res['metrics'][15]['fmt']} • ROCE: {res['metrics'][14]['fmt']}</div></div>",
        unsafe_allow_html=True,
    )
    k4.markdown(
        f"<div class='kpi-card green'><div class='kpi-title'>Operating Cash Flow ({t0['label']})</div>"
        f"<div class='kpi-value'>{cfo_txt}</div><div class='kpi-sub'>CFO/PAT: {res['metrics'][8]['fmt']} • DSO: {res['metrics'][11]['fmt']}</div></div>",
        unsafe_allow_html=True,
    )

    c_left, c_right = st.columns([1, 1.2])

    with c_left:
        gauge_color = "#10b981" if res["cews_score"] >= 75 else ("#f59e0b" if res["cews_score"] >= 50 else "#ef4444")
        fig_gauge = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=res["cews_score"],
                title={"text": "CEWS Credit Health Gauge", "font": {"color": "#0f172a", "size": 16}},
                number={"font": {"color": "#0f172a", "size": 42}},
                gauge={
                    "axis": {"range": [0, 100], "tickcolor": "#64748b"},
                    "bar": {"color": gauge_color},
                    "bgcolor": "#f1f5f9",
                    "borderwidth": 1,
                    "bordercolor": "#e2e8f0",
                    "steps": [
                        {"range": [0, 50], "color": "#fee2e2"},
                        {"range": [50, 75], "color": "#fef3c7"},
                        {"range": [75, 100], "color": "#d1fae5"},
                    ],
                },
            )
        )
        fig_gauge.update_layout(paper_bgcolor="#ffffff", font={"color": "#0f172a"}, height=310, margin=dict(l=20, r=20, t=55, b=15))
        st.plotly_chart(fig_gauge, width="stretch")

    with c_right:
        pillars = list(res["pillar_scores"].keys())
        p_vals = list(res["pillar_scores"].values())
        fig_radar = go.Figure()
        fig_radar.add_trace(
            go.Scatterpolar(
                r=p_vals + [p_vals[0]],
                theta=pillars + [pillars[0]],
                fill="toself",
                fillcolor="rgba(37, 99, 235, 0.18)",
                line=dict(color="#2563eb", width=2.5),
                name=data["ticker"],
            )
        )
        fig_radar.update_layout(
            polar=dict(
                bgcolor="#f8fafc",
                radialaxis=dict(visible=True, range=[0, 100], gridcolor="#cbd5e1", tickfont=dict(color="#64748b")),
                angularaxis=dict(gridcolor="#cbd5e1", tickfont=dict(color="#0f172a", size=11)),
            ),
            paper_bgcolor="#ffffff",
            showlegend=False,
            title=dict(text="4-Pillar Risk Profile (0–100)", font=dict(color="#0f172a", size=15)),
            height=310,
            margin=dict(l=45, r=45, t=55, b=20),
        )
        st.plotly_chart(fig_radar, width="stretch")

    yrs_rev = list(reversed(data["years"]))
    labels = [y["label"] for y in yrs_rev]
    revs = [y["revenue"] / scale if pd.notna(y["revenue"]) else 0 for y in yrs_rev]
    pats = [y["pat"] / scale if pd.notna(y["pat"]) else 0 for y in yrs_rev]
    cfos = [y["cfo"] / scale if pd.notna(y["cfo"]) else 0 for y in yrs_rev]

    fig_trend = go.Figure()
    fig_trend.add_trace(go.Bar(name="Revenue", x=labels, y=revs, marker_color="#2563eb"))
    fig_trend.add_trace(go.Bar(name="Net Profit (PAT)", x=labels, y=pats, marker_color="#10b981"))
    fig_trend.add_trace(go.Scatter(name="Operating Cash Flow (CFO)", x=labels, y=cfos, mode="lines+markers", line=dict(color="#f59e0b", width=3)))
    fig_trend.update_layout(
        title=dict(text=f"Multi-Year Earnings vs. Cash Conversion ({unit})", font=dict(color="#0f172a", size=15)),
        barmode="group",
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        font=dict(color="#0f172a"),
        xaxis=dict(gridcolor="#e2e8f0"),
        yaxis=dict(gridcolor="#e2e8f0"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        height=340,
        margin=dict(l=20, r=20, t=55, b=20),
    )
    st.plotly_chart(fig_trend, width="stretch")

    st.markdown("#### Priority Early-Warning Alerts")
    alerts = [m for m in res["metrics"] if m["status"] in ("Flag", "Watch")]
    alerts.sort(key=lambda x: x["score"])
    if not alerts:
        st.markdown("<div class='alert-safe'><strong>All Clear:</strong> No critical red flags or watchlist alerts triggered across all 16 metrics.</div>", unsafe_allow_html=True)
    else:
        for a in alerts[:6]:
            cls = "alert-flag" if a["status"] == "Flag" else "alert-watch"
            badge = "🔴 RED FLAG" if a["status"] == "Flag" else "🟠 WATCHLIST"
            st.markdown(
                f"<div class='{cls}'><strong>{badge} — {a['name']}: {a['fmt']}</strong> (Threshold: {a['threshold']})<br>"
                f"<span style='font-size:0.88rem;'>{a['note']}</span></div>",
                unsafe_allow_html=True,
            )

# ------------------------------------------------------------------------------
# TAB 2: 16-METRIC FORENSIC MATRIX
# ------------------------------------------------------------------------------
with tab2:
    f1, f2 = st.columns(2)
    pillar_filter = f1.multiselect("Filter by Pillar", options=list(res["pillar_scores"].keys()), default=list(res["pillar_scores"].keys()))
    status_filter = f2.multiselect("Filter by Status", options=["Flag", "Watch", "Safe"], default=["Flag", "Watch", "Safe"])

    df_m = pd.DataFrame(res["metrics"])
    df_view = df_m[df_m["pillar"].isin(pillar_filter) & df_m["status"].isin(status_filter)][
        ["id", "pillar", "name", "fmt", "threshold", "score", "status", "note"]
    ].copy()
    df_view.columns = ["#", "Pillar", "Metric", "Value", "Benchmark Threshold", "Score (0-100)", "Status", "Credit Analyst Interpretation"]
    df_view["Score (0-100)"] = df_view["Score (0-100)"].round(1)

    st.dataframe(df_view, width="stretch", hide_index=True)

    st.download_button(
        "⬇️ Download 16-Metric Audit Sheet (CSV)",
        data=df_view.to_csv(index=False).encode("utf-8"),
        file_name=f"{data['ticker']}_CEWS_16_Metrics.csv",
        mime="text/csv",
    )

# ------------------------------------------------------------------------------
# TAB 3: FORENSIC LAB & BENFORD'S LAW
# ------------------------------------------------------------------------------
with tab3:
    fl1, fl2, fl3, fl4 = st.columns(4)
    for col, idx_m in [(fl1, 0), (fl2, 1), (fl3, 4), (fl4, 5)]:
        m = res["metrics"][idx_m]
        acc = "green" if m["status"] == "Safe" else ("amber" if m["status"] == "Watch" else "red")
        col.markdown(
            f"<div class='kpi-card {acc}'><div class='kpi-title'>{m['name']}</div>"
            f"<div class='kpi-value'>{m['fmt']}</div><div class='kpi-sub'>{m['status']} • {m['threshold']}</div></div>",
            unsafe_allow_html=True,
        )

    col_b1, col_b2 = st.columns(2)
    with col_b1:
        comp = res["m_components"]
        fig_m = go.Figure(
            go.Bar(
                x=list(comp.keys()),
                y=list(comp.values()),
                marker_color=["#ef4444" if (k == "DSRI" and v > 1.3) or (k == "TATA" and v > 0.05) else "#2563eb" for k, v in comp.items()],
            )
        )
        fig_m.add_hline(y=1.0, line_dash="dash", line_color="#64748b")
        fig_m.update_layout(
            title=dict(text="Beneish M-Score 8-Component Breakdown", font=dict(color="#0f172a", size=15)),
            paper_bgcolor="#ffffff",
            plot_bgcolor="#ffffff",
            font=dict(color="#0f172a"),
            yaxis=dict(gridcolor="#e2e8f0"),
            height=330,
        )
        st.plotly_chart(fig_m, width="stretch")

    with col_b2:
        ben = res["benford"]
        digits = list(range(1, 10))
        act_pct = [ben["actual"].get(d, 0) * 100 for d in digits]
        exp_pct = [ben["expected"][d] * 100 for d in digits]
        fig_ben = go.Figure()
        fig_ben.add_trace(go.Bar(name="Observed %", x=digits, y=act_pct, marker_color="#4f46e5"))
        fig_ben.add_trace(go.Scatter(name="Benford Expected %", x=digits, y=exp_pct, mode="lines+markers", line=dict(color="#f59e0b", width=3)))
        fig_ben.update_layout(
            title=dict(text=f"Newcomb-Benford's Law Test (MAD = {ben['mad']:.4f} | {ben['conformity']})", font=dict(color="#0f172a", size=14)),
            xaxis=dict(tickmode="linear", dtick=1, title="Leading Digit (1–9)", gridcolor="#e2e8f0"),
            yaxis=dict(title="Frequency (%)", gridcolor="#e2e8f0"),
            paper_bgcolor="#ffffff",
            plot_bgcolor="#ffffff",
            font=dict(color="#0f172a"),
            height=330,
        )
        st.plotly_chart(fig_ben, width="stretch")

    st.markdown("#### Montier C-Score Checklist Diagnostics")
    c_cols = st.columns(3)
    for idx, (flag_name, triggered) in enumerate(res["c_flags"].items()):
        cls = "alert-flag" if triggered else "alert-safe"
        icon = "🚩 Triggered" if triggered else "✅ Clear"
        c_cols[idx % 3].markdown(f"<div class='{cls}'><strong>{icon}</strong><br>{flag_name}</div>", unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# TAB 4: AI CREDIT COMMITTEE MEMO & Q&A
# ------------------------------------------------------------------------------
with tab4:
    memo_md = build_credit_memo(data, res)
    st.markdown("<div class='memo-box'>", unsafe_allow_html=True)
    st.markdown(memo_md)
    st.markdown("</div>", unsafe_allow_html=True)

    if gemini_key:
        if st.button("✨ Enhance Memo with Live Gemini AI"):
            with st.spinner("Generating live Gemini underwriting narrative..."):
                ai_prompt = (
                    f"You are a senior corporate credit analyst at an Indian commercial bank. "
                    f"Review this structured CEWS diagnostic for {data['name']} ({data['ticker']}) and write a crisp, "
                    f"executive 250-word Credit Committee commentary highlighting hidden risks, sector nuances, and specific loan covenants:\n\n{memo_md}"
                )
                st.markdown("#### Live Gemini Credit Commentary")
                st.write(ask_gemini_api(gemini_key, ai_prompt))

    st.divider()
    st.markdown("#### Ask the Credit Analyst AI")
    user_q = st.text_input("Ask a follow-up question about this company's credit risk, forensic scores, cash flows, or covenants:")
    if user_q:
        if gemini_key:
            with st.spinner("Querying Gemini..."):
                ans = ask_gemini_api(
                    gemini_key,
                    f"Answer concisely as a corporate credit analyst using ONLY these metrics for {data['name']}:\n{memo_md}\n\nQuestion: {user_q}",
                )
            st.info(ans)
        else:
            st.info(answer_question_offline(user_q, data, res))

# ------------------------------------------------------------------------------
# TAB 5: LIVE MULTI-COMPANY SCREENER
# ------------------------------------------------------------------------------
with tab5:
    st.markdown("Compare multiple listed companies live side-by-side without uploading any Excel files.")
    tickers_str = st.text_input(
        "Comma-separated tickers",
        value="RVNL.NS, ENGINERSIN.NS, MPHASIS.NS, LT.NS, NCC.NS",
    )
    if st.button("🚀 Run Live Portfolio Triage"):
        sym_list = [s.strip().upper() for s in tickers_str.split(",") if s.strip()]
        rows = []
        prog = st.progress(0)
        for i, sym in enumerate(sym_list):
            d = fetch_company_data(sym)
            if "error" not in d:
                r = compute_cews(d)
                rows.append(
                    {
                        "Ticker": d["ticker"],
                        "Company": d["name"],
                        "Sector": d["sector"],
                        "CEWS Score": r["cews_score"],
                        "Verdict": r["verdict"],
                        "M-Score": round(r["metrics"][0]["value"], 2),
                        "C-Score": int(r["metrics"][1]["value"]),
                        "Z-Score (EM)": round(r["metrics"][4]["value"], 2),
                        "CFO/PAT": round(r["metrics"][8]["value"], 2) if pd.notna(r["metrics"][8]["value"]) else None,
                        "DSRI": round(r["metrics"][2]["value"], 2),
                        "Red Flags": sum(1 for m in r["metrics"] if m["status"] == "Flag"),
                    }
                )
            prog.progress((i + 1) / len(sym_list))

        if rows:
            df_port = pd.DataFrame(rows).sort_values("CEWS Score", ascending=False)
            st.dataframe(df_port, width="stretch", hide_index=True)
            st.download_button(
                "⬇️ Download Portfolio Triage (CSV)",
                data=df_port.to_csv(index=False).encode("utf-8"),
                file_name="CEWS_Portfolio_Triage.csv",
                mime="text/csv",
            )
        else:
            st.warning("Could not fetch data for the entered tickers.")
