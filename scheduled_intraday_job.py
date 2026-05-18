# EGX Institutional Trading System v16 — Supabase Cloud Database + Online Data Manager

## v16 Adds
- Supabase Cloud Database support
- Online Data Manager inside Streamlit
- Save uploaded daily data to cloud
- Load latest cloud data without re-upload
- Save watchlists/risk/DNA/seasonality to Supabase
- Cloud persistence beyond Streamlit app restarts

## Main Cloud File
```text
cloud_app.py
```

## Supabase Setup
1. Create a Supabase project.
2. Open SQL Editor.
3. Run:
```text
supabase_schema.sql
```
4. In Streamlit Cloud → App → Settings → Secrets, add:
```toml
SUPABASE_URL = "https://YOUR_PROJECT.supabase.co"
SUPABASE_KEY = "YOUR_SUPABASE_ANON_KEY"
```
5. Reboot app.

## Dashboard Flow
- Upload TradingView CSV once
- Click Save uploaded data to Supabase
- Later open dashboard and click Load latest cloud data
- Run Engine online
