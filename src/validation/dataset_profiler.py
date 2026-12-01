from pathlib import Path
import pandas as pd

from src.validation.base_profiler import BaseProfiler

class DatasetProfiler(BaseProfiler):
    def __init__(self, raw_data_dir, report_dir):
        super().__init__(raw_data_dir)
        self.report_dir = Path(report_dir)
        self.datasets = {
            "stock_prices": "stock_prices",
            "corporate_actions": "corporate_actions",
            "stock_reference": "stock_reference",
            "financial_statements": "financial_statements"
        }

    def profile_dataset(self, dataset_name, file_path):
        """Generate profiling information for one dataset"""
        df = self.load_dataset(file_path)

        summary = {
            "dataset": dataset_name,
            "file_name": file_path.name,
            "row_count": len(df),
            "col_count": len(df.columns),
            "duplicate_rows": int(df.duplicated().sum()),
            "size": round(
                df.memory_usage(deep=True).sum() / (1024**2), 2
            )
        }

        column_profiles = []
        for col in df.columns:
            col_profile = {
                "dataset": dataset_name,
                "col_name": col,
                "data_type": str(df[col].dtype),
                "missing_count": int(df[col].isna().sum()),
                "missing_persentage": round(df[col].isna().mean()*100, 2),
                "unique_count": int(df[col].nunique(dropna=True))
            }
            column_profiles.append(col_profile)

        return summary, column_profiles

    def run(self):
        """Profile all available datasets and save reports"""
        self.report_dir.mkdir(parents=True, exist_ok=True)

        summaries = []
        all_col_profiles = []

        for dataset_name, folder_name in self.datasets.items():
            try:
                file_path = self.get_latest_file(folder_name)

                summary, column_profiles = self.profile_dataset(dataset_name, file_path)
                summaries.append(summary)
                all_col_profiles.extend(column_profiles)

                print(
                    f"SUCCESS profiled {dataset_name}: {summary['row_count']}"
                )

            except Exception as error:
                print(f"FAILED {dataset_name}: {error}")

        if summaries:
            pd.DataFrame(summaries).to_csv(
                self.report_dir / "dataset_summary.csv",
                index=False
            )

        if all_col_profiles:
            pd.DataFrame(all_col_profiles).to_csv(
                self.report_dir / "column_profile.csv",
                index=False
            )

        print("\nDataset profiling completed.") 


