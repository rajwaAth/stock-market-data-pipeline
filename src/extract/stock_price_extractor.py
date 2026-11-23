import pandas as pd
import yfinance as yf

from src.extract.base_extractor import BaseExtractor


class StockPriceExtractor(BaseExtractor):
    def __init__(self, config):
        super().__init__(
            config=config,
            output_dir="data/raw/stock_prices",
            file_prefix="stock_prices"
        )

    def extract(self):
        "extract daily stock prices"

        extracted_data = []

        for ticker in self.tickers:
            print(f"Extracting data for {ticker}...")

            try:
                stock = yf.Ticker(ticker)

                df = stock.history(
                    start = self.start_date,
                    end = self.end_date,
                    interval = "1d",
                    auto_adjust = False,
                    actions = False
                )

                if df.empty:
                    print(f"No data available for {ticker}")
                    continue

                df = df.reset_index()
                df.columns = [
                    str(col).lower().replace(" ", "_") for col in df.columns
                ]

                if "datetime" in df.columns:
                    df = df.rename(columns={"datetime": "date"})


                df.insert(0, "ticker", ticker)

                df["ingested_at"] = pd.Timestamp.now(
                    tz="Asia/Jakarta"
                )

                extracted_data.append(df)

                print(
                    f"{ticker}: {len(df):,} rows extracted"
                )

            except Exception as error:
                print(f"Failed {ticker}: {error}")

        if not  extracted_data:
            raise RuntimeError('No stock price data was extracted')

        result = pd.concat(
            extracted_data,
            ignore_index=True
        )

        return result