from pathlib import Path
import pandas as pd
from data_collectors.base_collector import BaseCollector
from engines.csv_connector import import_folder

class ManualCSVCollector(BaseCollector):
    def __init__(self, imports_dir: Path, output_file: Path, sector_map_file: Path):
        self.imports_dir = imports_dir
        self.output_file = output_file
        self.sector_map_file = sector_map_file

    def collect(self) -> pd.DataFrame:
        return import_folder(self.imports_dir, self.output_file, self.sector_map_file)
