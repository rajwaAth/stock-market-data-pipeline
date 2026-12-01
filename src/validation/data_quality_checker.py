
from pathlib import Path
import pandas as pd


class DataQualityChecker:

    def __init__(self, raw_data_dir, report_dir):
        self.raw_data_dir = Path(raw_data_dir)
        self.report_dir = Path(report_dir)

        self.rules = {
            "stock_prices": {
                "required_columns": [
                    "ticker",
                    "date",
                    "open",
                    "high",
                    "low",
                    "close",
                    "adj_close",
                    "volume",
                    "ingested_at"
                ],
                "critical_columns": [
                    "ticker",
                    "date",
                    "open",
                    "high",
                    "low",
                    "close",
                    "adj_close",
                    "volume"
                ],
                "duplicate_keys": ["ticker", "date"]
            },
            "corporate_actions": {
                "required_columns": [
                    "ticker",
                    "event_date",
                    "event_type",
                    "event_value",
                    "ingested_at"
                ],
                "critical_columns": [
                    "ticker",
                    "event_date",
                    "event_type",
                    "event_value"
                ],
                "duplicate_keys": [
                    "ticker",
                    "event_date",
                    "event_type",
                    "event_value"
                ]
            },
            "stock_reference": {
                "required_columns": [
                    "ticker",
                    "company_name",
                    "sector",
                    "industry",
                    "currency",
                    "exchange",
                    "country",
                    "website",
                    "company_type",
                    "ingested_at"
                ],
                "critical_columns": [
                    "ticker",
                    "company_name",
                    "currency",
                    "exchange",
                    "company_type"
                ],
                "duplicate_keys": ["ticker"]
            },
            "financial_statements": {
                "required_columns": [
                    "ticker",
                    "period_end_date",
                    "period_type",
                    "statement_type",
                    "metric_name",
                    "metric_value",
                    "currency",
                    "ingested_at"
                ],
                "critical_columns": [
                    "ticker",
                    "period_end_date",
                    "period_type",
                    "statement_type",
                    "metric_name",
                    "metric_value"
                ],
                "duplicate_keys": [
                    "ticker",
                    "period_end_date",
                    "period_type",
                    "statement_type",
                    "metric_name"
                ]
            }
        }

    def load_dataset(self, dataset_name):
        """Load the latest Parquet file."""

        folder = self.raw_data_dir / dataset_name

        if not folder.exists():
            raise FileNotFoundError(f"Folder not found: {folder}")

        files = list(folder.glob("*.parquet"))

        if not files:
            raise FileNotFoundError(
                f"No Parquet file found in: {folder}"
            )

        latest_file = max(
            files,
            key=lambda file: file.stat().st_mtime
        )

        return pd.read_parquet(latest_file)

    def add_result(
        self,
        results,
        dataset,
        check_name,
        status,
        failed_records=0,
        details=""
    ):
        results.append({
            "dataset": dataset,
            "check_name": check_name,
            "status": status,
            "failed_records": failed_records,
            "details": details
        })

    def check_required_columns(self, df, dataset, rules, results):
        """Check whether required columns exist."""

        missing_columns = [
            column
            for column in rules["required_columns"]
            if column not in df.columns
        ]

        status = "FAIL" if missing_columns else "PASS"

        self.add_result(
            results,
            dataset,
            "required_columns",
            status,
            len(missing_columns),
            f"Missing columns: {missing_columns}"
        )

        return not missing_columns

    def check_missing_values(self, df, dataset, rules, results):
        """Check missing values in critical columns."""

        for column in rules["critical_columns"]:

            if column not in df.columns:
                continue

            missing_count = int(df[column].isna().sum())

            self.add_result(
                results,
                dataset,
                f"missing_values_{column}",
                "FAIL" if missing_count > 0 else "PASS",
                missing_count,
                f"Missing values in {column}"
            )

    def check_duplicates(self, df, dataset, rules, results):
        """Check duplicate records based on business keys."""

        keys = rules["duplicate_keys"]

        if not all(column in df.columns for column in keys):
            self.add_result(
                results,
                dataset,
                "duplicate_business_keys",
                "SKIPPED",
                0,
                "One or more business key columns are missing"
            )
            return

        duplicate_count = int(
            df.duplicated(subset=keys).sum()
        )

        self.add_result(
            results,
            dataset,
            "duplicate_business_keys",
            "FAIL" if duplicate_count > 0 else "PASS",
            duplicate_count,
            f"Duplicate keys: {keys}"
        )

    def check_stock_price_rules(self, df, dataset, results):
        """Validate stock price values when columns are available."""

        price_columns = ["open", "high", "low", "close"]

        if not all(column in df.columns for column in price_columns):
            self.add_result(
                results,
                dataset,
                "stock_price_validity",
                "SKIPPED",
                0,
                "OHLC columns are not available"
            )
            return

        invalid_price = (
            df[price_columns].lt(0).any(axis=1)
            | (df["high"] < df["low"])
        )

        invalid_count = int(invalid_price.sum())

        self.add_result(
            results,
            dataset,
            "stock_price_validity",
            "FAIL" if invalid_count > 0 else "PASS",
            invalid_count,
            "Check negative OHLC values and High < Low"
        )

    def run(self):
        """Execute data quality checks for all datasets."""

        self.report_dir.mkdir(parents=True, exist_ok=True)

        results = []

        for dataset_name, rules in self.rules.items():

            print(f"\nChecking data quality: {dataset_name}")

            try:
                df = self.load_dataset(dataset_name)

                schema_valid = self.check_required_columns(
                    df, dataset_name, rules, results
                )

                if not schema_valid:
                    continue

                self.check_missing_values(
                    df, dataset_name, rules, results
                )

                self.check_duplicates(
                    df, dataset_name, rules, results
                )

                if dataset_name == "stock_prices":
                    self.check_stock_price_rules(
                        df, dataset_name, results
                    )

            except Exception as error:
                self.add_result(
                    results,
                    dataset_name,
                    "dataset_load",
                    "ERROR",
                    0,
                    str(error)
                )

        report = pd.DataFrame(results)

        report.to_csv(
            self.report_dir / "data_quality_report.csv",
            index=False
        )

        print("\nData quality validation completed.")
        print(report.to_string(index=False))

        return report
