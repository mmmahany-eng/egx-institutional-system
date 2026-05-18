from pathlib import Path
import json
import pandas as pd
from config import BASE_DIR, REPORTS_DIR
from engines.tradingview_adapter import (
    combine_exports,
    normalize_daily_export,
    normalize_intraday_export,
    normalize_market_movers,
    load_sector_map,
)

CONFIG_FILE = BASE_DIR / "config" / "tradingview_config.json"

def load_config():
    return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))

def main():
    cfg = load_config()
    prefix = cfg.get("symbol_prefix", "EGX:")

    daily_dir = BASE_DIR / cfg["daily_exports_dir"]
    intraday_dir = BASE_DIR / cfg["intraday_exports_dir"]
    movers_dir = BASE_DIR / cfg["market_movers_dir"]
    normalized_dir = BASE_DIR / cfg["normalized_dir"]
    output_daily = BASE_DIR / cfg["output_daily_file"]
    output_intraday = BASE_DIR / cfg["output_intraday_file"]
    sector_map = load_sector_map(BASE_DIR / cfg["sector_map_file"])

    normalized_dir.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    status = []

    daily = combine_exports(daily_dir, normalize_daily_export, sector_map=sector_map, prefix=prefix)
    if not daily.empty:
        daily = daily.drop_duplicates(["date", "symbol"], keep="last").sort_values(["symbol", "date"])
        daily.to_csv(normalized_dir / "daily_prices.csv", index=False)
        output_daily.parent.mkdir(parents=True, exist_ok=True)
        daily.to_csv(output_daily, index=False)
        status.append({"source": "daily_exports", "status": "ok", "rows": len(daily), "symbols": daily["symbol"].nunique()})
    else:
        status.append({"source": "daily_exports", "status": "empty", "rows": 0, "symbols": 0})

    intraday = combine_exports(intraday_dir, normalize_intraday_export, prefix=prefix)
    if not intraday.empty:
        intraday = intraday.drop_duplicates(["datetime", "symbol", "timeframe"], keep="last").sort_values(["symbol", "timeframe", "datetime"])
        intraday.to_csv(normalized_dir / "intraday_prices.csv", index=False)
        output_intraday.parent.mkdir(parents=True, exist_ok=True)
        intraday.to_csv(output_intraday, index=False)
        status.append({"source": "intraday_exports", "status": "ok", "rows": len(intraday), "symbols": intraday["symbol"].nunique()})
    else:
        status.append({"source": "intraday_exports", "status": "empty", "rows": 0, "symbols": 0})

    movers = combine_exports(movers_dir, normalize_market_movers, prefix=prefix)
    if not movers.empty:
        movers = movers.drop_duplicates(["symbol"], keep="last")
        movers.to_csv(normalized_dir / "market_movers.csv", index=False)
        status.append({"source": "market_movers", "status": "ok", "rows": len(movers), "symbols": movers["symbol"].nunique()})
    else:
        status.append({"source": "market_movers", "status": "empty", "rows": 0, "symbols": 0})

    status_df = pd.DataFrame(status)
    status_df.to_csv(REPORTS_DIR / "tradingview_pipeline_status.csv", index=False)

    print("TradingView Pipeline v15 completed.")
    print(status_df.to_string(index=False))

if __name__ == "__main__":
    main()
