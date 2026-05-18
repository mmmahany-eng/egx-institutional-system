from config import BASE_DIR, REPORTS_DIR
from pathlib import Path
import pandas as pd
from engines.risk_engine import load_risk_config, RiskEngine

WATCHLIST_FILE = REPORTS_DIR / "daily_watchlist.csv"
RISK_CONFIG_FILE = BASE_DIR / "config" / "risk_config.json"

def main():
    if not WATCHLIST_FILE.exists():
        raise FileNotFoundError("Run python main.py first.")

    ranked = pd.read_csv(WATCHLIST_FILE)
    config = load_risk_config(RISK_CONFIG_FILE)

    allocated = RiskEngine(config).allocate(ranked)
    allocated.to_csv(REPORTS_DIR / "risk_allocation.csv", index=False)

    approved = allocated[allocated["risk_decision"].str.contains("Approved|Small Size", na=False)]
    total_exposure = approved["position_value"].sum()
    total_risk = approved["trade_risk_value"].sum()

    lines = [
        "# EGX Risk Allocation Summary",
        "",
        f"Capital: {config['capital']}",
        f"Max risk per trade %: {config['max_risk_per_trade_pct']}",
        f"Max position %: {config['max_position_pct']}",
        "",
        f"Approved/conditional trades: {len(approved)}",
        f"Total planned exposure: {round(total_exposure, 2)}",
        f"Total planned risk: {round(total_risk, 2)}",
        "",
        "## Top Allocations",
        ""
    ]

    cols = ["symbol", "close", "stop_loss", "suggested_qty", "position_value", "trade_risk_value", "risk_decision"]
    for row in allocated[cols].head(10).itertuples(index=False):
        lines.append(
            f"- {row.symbol}: qty={row.suggested_qty}, value={row.position_value}, "
            f"risk={row.trade_risk_value}, decision={row.risk_decision}"
        )

    (REPORTS_DIR / "risk_summary.md").write_text("\n".join(lines), encoding="utf-8")

    print("Risk Allocation v9 completed.")
    print(allocated[[
        "symbol", "close", "stop_loss", "suggested_qty",
        "position_value", "trade_risk_value",
        "capital_allocation_pct", "risk_allocation_pct", "risk_decision"
    ]].head(20).to_string(index=False))

if __name__ == "__main__":
    main()
