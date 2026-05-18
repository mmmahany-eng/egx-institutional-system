from config import BASE_DIR, DAILY_PRICES_FILE, REPORTS_DIR
from engines.source_registry import enabled_sources
from engines.data_quality import DataQuality
from data_collectors.manual_csv_collector import ManualCSVCollector

SOURCES_FILE = BASE_DIR / "config" / "sources.json"
SECTOR_MAP_FILE = BASE_DIR / "config" / "sectors.json"

def main():
    sources = enabled_sources(SOURCES_FILE)
    collected = None

    for source in sources:
        if source["type"] == "csv_folder":
            collector = ManualCSVCollector(
                imports_dir=BASE_DIR / source["path"],
                output_file=DAILY_PRICES_FILE,
                sector_map_file=SECTOR_MAP_FILE,
            )
            collected = collector.collect()

    if collected is None:
        raise RuntimeError("No enabled collector produced data.")

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    quality = DataQuality(collected).run_daily_checks()
    quality.to_csv(REPORTS_DIR / "data_quality_report.csv", index=False)

    print("Data collection completed.")
    print(quality.to_string(index=False))

if __name__ == "__main__":
    main()
