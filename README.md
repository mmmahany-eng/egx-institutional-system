# EGX Institutional Trading System v14 — Real EGX Universe + Persistent Database

## v14 Adds
- EGX Universe starter database
- Persistent SQLite database
- Saved daily runs
- Saved watchlists
- Saved risk allocation
- Saved Stock DNA
- Saved Seasonality
- Saved intraday/live signals
- Persistent Journal tables
- Database Browser tab in dashboard
- Cloud app can append runs to SQLite during the session
- Local app keeps database file permanently

## Main Cloud File
```text
cloud_app.py
```

## Main Local Dashboard
```text
dashboard/app.py
```

## Universe File
```text
data/reference/egx_universe.csv
```

You can edit/add symbols anytime.

## Persistent DB
```text
databases/egx_persistent.sqlite
```

## Important Cloud Note
On Streamlit Cloud, local SQLite persistence may reset when the app restarts.  
For true permanent cloud persistence, v15 should connect to:
- Supabase
- Neon Postgres
- Google Sheets
- S3/R2 object storage
