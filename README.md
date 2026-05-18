# EGX Institutional Trading System v15 — TradingView Data Pipeline

## v15 Adds
- TradingView Data Pipeline
- Daily TradingView export importer
- Intraday TradingView export importer
- Market movers importer
- Technical snapshot template
- Unified normalized schema
- Pipeline status dashboard
- Data source freshness checks
- Integration with existing cloud engine

## Current Practical Mode
TradingView does not provide a simple free official API for full EGX daily/intraday/movers/technicals.

So v15 supports the most stable legal workflow now:
1. Export CSV from TradingView.
2. Upload or place it in the TradingView data folders.
3. Run normalization.
4. Feed normalized data into the dashboard engine.

## Folders
```text
data/tradingview/daily_exports/
data/tradingview/intraday_exports/
data/tradingview/market_movers/
data/tradingview/technicals/
data/tradingview/normalized/
```

## Run Locally
```bash
python tradingview_pipeline.py
python run_pipeline.py --mode full --skip-import
```

## Streamlit Cloud
Use `cloud_app.py`.  
Upload the normalized daily CSV or TradingView CSV directly.

## Normalized Outputs
```text
data/tradingview/normalized/daily_prices.csv
data/tradingview/normalized/intraday_prices.csv
data/tradingview/normalized/market_movers.csv
reports/tradingview_pipeline_status.csv
```
