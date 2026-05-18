# EGX Institutional Trading System v13 — Cloud Web Dashboard Ready

This version is prepared for online deployment as a web dashboard.

## Goal
Open the EGX dashboard from any device by URL, without installing anything locally.

## Best Deployment Option
Streamlit Cloud.

## Deploy Steps
1. Create a GitHub repository.
2. Upload this project.
3. Go to Streamlit Cloud.
4. New app.
5. Select the repository.
6. Main file:
```text
cloud_app.py
```
7. Deploy.

## What the Cloud App Supports
- Upload daily OHLCV CSV from the browser
- Upload intraday CSV from the browser
- Run the full ranking engine online
- See:
  - Daily Ranking
  - Execution Plan
  - Risk Allocation
  - Intraday Signals
  - Stock DNA
  - Seasonality
  - Data Quality

## Required Daily CSV Columns
```text
date,symbol,open,high,low,close,volume,sector
```

## Required Intraday CSV Columns
```text
datetime,symbol,open,high,low,close,volume,timeframe
```

## Important
This cloud version uses uploaded files inside the session. For persistent database/history, connect cloud storage or a database later.
