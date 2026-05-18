from pathlib import Path
import pandas as pd

def write_daily_report(ranked: pd.DataFrame, output_path: Path, top_n: int = 10):
    top = ranked.head(top_n).copy()

    lines = []
    lines.append("# EGX Daily Watchlist Report")
    lines.append("")
    if not top.empty and "date" in top.columns:
        lines.append(f"Date: {top.iloc[0]['date']}")
        lines.append("")

    lines.append("## Top Watchlist")
    lines.append("")
    lines.append("| Rank | Symbol | Sector | Close | RVOL | Close Quality | Seasonality | DNA | Final Score | Decision |")
    lines.append("|---:|---|---|---:|---:|---:|---:|---:|---:|---|")

    for i, row in enumerate(top.itertuples(index=False), start=1):
        lines.append(
            f"| {i} | {row.symbol} | {row.sector} | {row.close:.2f} | "
            f"{row.rvol:.2f} | {row.close_quality:.2f} | "
            f"{row.seasonality_score:.2f} | {row.dna_score:.2f} | "
            f"{row.final_score:.2f} | {row.decision} |"
        )

    lines.append("")
    lines.append("## Notes")
    lines.append("- This report is a ranking aid, not a guaranteed signal.")
    lines.append("- Exclude stocks with distributions, rights issues, weak liquidity, or suspicious manipulation before entry.")
    lines.append("- Final execution still requires intraday confirmation.")

    output_path.write_text("\n".join(lines), encoding="utf-8")
