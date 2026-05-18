# Cloud Deployment Guide

## Option A — Streamlit Cloud

### 1. Create GitHub repo
Upload all files from this folder.

### 2. Deploy
- Open Streamlit Cloud
- Click New App
- Select repository
- Main file path:
```text
cloud_app.py
```

### 3. Use
- Open app link
- Upload daily CSV
- Optional: upload intraday CSV
- Click Run Cloud Engine

## Current Cloud Mode
This version is stateless:
- Uploaded files are used during the current session
- Results can be downloaded
- Persistent history requires connecting database/cloud storage later

## Later Upgrade
v14 can add:
- Login
- Permanent database
- Auto data source
- Saved journal
- User-specific watchlists
