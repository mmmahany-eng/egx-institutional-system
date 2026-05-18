# TradingView Data Pipeline

## Accepted Daily Export Columns
The adapter accepts common TradingView CSV headers:

```text
time,ticker,open,high,low,close,Volume
```

and normalizes to:

```text
date,symbol,open,high,low,close,volume,sector
```

## Accepted Intraday Export Columns
```text
time,ticker,open,high,low,close,Volume,timeframe
```

or:

```text
datetime,symbol,open,high,low,close,volume,timeframe
```

## Symbol Normalization
```text
EGX:OIH -> OIH
EGX:TMGH -> TMGH
```

## Output
```text
data/raw/daily_prices.csv
data/raw/intraday_prices.csv
```

These files feed the full EGX Institutional Engine.

## Practical Usage
For now:
- Export from TradingView
- Put files into the matching folder
- Run `python tradingview_pipeline.py`
- Then run the dashboard/pipeline
