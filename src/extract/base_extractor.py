from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

class BaseExtractor(ABC):
    def __init__(self, config, output_dir, file_prefix):
        self.tickers = config['tickers']
        self.start_date = config['start_date']
        self.end_date = config['end_date']
        self.output_dir = Path(output_dir)
        self.file_prefix = file_prefix
        self.timezone = ZoneInfo("Asia/Jakarta")

        @abstractmethod
        def extract(self):
            """"Extraction logic must be implemented in subclasses"""
            pass

        def save(self, df):
            "save extracted data as Parquet file"

            self.output_dir.mkdir(
                parents=True,
                exist_ok=True
            )

            timestamp = datetime.now(self.timezone).strftime("%Y%m%d_%H%M%S")

            file_path = (
                self.output_dir /
                f"{self.file_prefix}_{timestamp}.parquet"
            )

            df.to_parduet(file_path, index=False, engine="pyarrow")

            print(f"Data saved: {file_path}")
            print(f"Total rows: {len(df)}")

            return file_path

        def run(self):
            "run the extraction process"
            print(f"\nRunning {self.__class__.__name__}")

            df = self.extract()

            if df in None or df.empty:
                raise RuntimeError("Extraction return None")

            self.save(df)
            return df
