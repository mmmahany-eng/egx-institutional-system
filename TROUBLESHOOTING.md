# Troubleshooting

## 1. Missing daily_prices.csv
Put a valid file here:
```text
data/raw/daily_prices.csv
```

Required columns:
```text
date,symbol,open,high,low,close,volume,sector
```

## 2. TradingView symbols like EGX:OIH
The importer normalizes them to:
```text
OIH
```

## 3. Dashboard not opening
Run:
```bash
streamlit run dashboard/app.py
```

## 4. No intraday signals
Check:
```text
data/raw/intraday_prices.csv
```

Required columns:
```text
datetime,symbol,open,high,low,close,volume,timeframe
```

## 5. Low-quality ranking
You need more historical data. The sample data is only for structure testing.
