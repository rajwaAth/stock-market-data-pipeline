from abc import ABC, abstractmethod
from pathlib import Path
import pandas as pd


class BaseProfiler(ABC):
    def __init__(self, raw_data_dir):
        self.raw_data_dir = Path(raw_data_dir)

    def get_latest_file(self, dataset_folder):
        "Getting latest data from each dataset"
        folder_path = self.raw_data_dir/dataset_folder

        if not folder_path.exists():
            raise FileNotFoundError(
                f"Dataset folder not found: {folder_path}"
            )

        files = list(folder_path.glob("*.parquet"))

        if not files:
            raise FileNotFoundError(
                f"File parquet not found in: {folder_path}"
            )

        return max(files, key=lambda file: file.stat().st_mtime)

    def load_dataset(self, file_path):
        """Load Parquet dataset using Pandas."""

        return pd.read_parquet(file_path)

    @abstractmethod
    def run(self):
        """Execute profiling process."""
        pass


