import pandas as pd
import yfinance as yf

from src.extract.base_extractor import BaseExtractor


class CorporateActionsExtractor(BaseExtractor):
    def __init__(self, config):
        super().__init__(
            config=config,
            output_dir="data/raw/corporate_actions",
            file_prefix="corporate_actions"
        )

    def extract(self):
        """Extract dividends and stock splits"""
        extracted_data = []

        for ticker in self.tickers:
            print(f"Extracting corporate actions for {ticker}...")

            try:
                stock = yf.Ticker(ticker)

                dividends = stock.dividends
                if not dividends.empty:
                    dividend_df = (
                        dividends.rename("event_value")
                        .rename_axis('event_date').reset_index()
                    )

                    dividend_df['event_type'] = 'dividend'
                    dividend_df['ticker'] = ticker
                    extracted_data.append(dividend_df)

                splits = stock.splits

                if not splits.empty:
                    split_df = (
                        splits.rename("event_value")
                        .rename_axis('event_date').reset_index()
                    )

                    split_df['ticker'] = ticker
                    split_df['event_type'] = "stock_split"
                    extracted_data.append(split_df)

            except Exception as error:
                print(f"Failed {ticker}: {error}")

        # Executed AFTER looping through all tickers:
        if not extracted_data:
            return pd.DataFrame(
                columns=[
                    "ticker",
                    "event_date",
                    "event_type",
                    "event_value",
                    "ingested_at"
                ]
            )

        result = pd.concat(
            extracted_data,
            ignore_index=True
        )

        result["ingested_at"] = pd.Timestamp.now(
            tz="Asia/Jakarta"
        )

        result = result[
            [
                "ticker",
                "event_date",
                "event_type",
                "event_value",
                "ingested_at"
            ]
        ]

        return result