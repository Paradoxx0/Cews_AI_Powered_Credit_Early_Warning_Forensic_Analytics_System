# CEWS — AI-Powered Credit Early-Warning & Forensic Analytics System

Live Streamlit application built for the IIM Ranchi **Financial Statement Analysis & Forensic Auditing (FSAFA)** Working with AI (WAI) project.

## Features
- **Zero-Upload Live Data:** Fetches multi-year Income Statement, Balance Sheet, and Cash Flow Statement directly from Yahoo Finance (`yfinance`) for any NSE (`.NS`), BSE (`.BO`), or global listed ticker.
- **16-Metric CEWS Engine (4 Pillars):**
  1. *Forensic & Manipulation Risk (30%):* Beneish M-Score, Montier C-Score, DSRI, Newcomb-Benford's Law (MAD).
  2. *Bankruptcy & Solvency (25%):* Altman Z-Score (EM), Ohlson O-Score, TOL/TNW, Interest Coverage Ratio.
  3. *Cash Flow & Working Capital (25%):* CFO/PAT, CFO/EBITDA, Free Cash Flow Margin, Receivable Days (DSO).
  4. *Leverage, Liquidity & Efficiency (20%):* Total Debt/EBITDA, Current Ratio, ROCE, Operating Profit Margin.
- **AI Credit Committee Memo & Live Portfolio Screener:** Auto-generates underwriting briefs, covenant recommendations, and batch comparisons across multiple companies.

## Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy Free on Streamlit Community Cloud
1. Push `app.py` and `requirements.txt` to a public GitHub repository.
2. Go to [share.streamlit.io](https://share.streamlit.io) -> **Create app** -> select your repo and `app.py` -> **Deploy**.
