# Cloud Deployment Guide v15

## Main file
```text
cloud_app.py
```

## TradingView Workflow
Current safest workflow:
1. Export CSV from TradingView.
2. Upload it in the dashboard.
3. Or upload files into:
```text
data/tradingview/daily_exports/
data/tradingview/intraday_exports/
```
4. Run:
```bash
python tradingview_pipeline.py
```

## Direct TradingView API
Not included as a live API dependency because TradingView does not offer a simple free official API for full EGX historical/intraday/movers access.

## Next Upgrade v16
- Supabase / Postgres persistent cloud DB
- Scheduled jobs
- Automatic ingestion from allowed providers
- Optional browser automation workflow
