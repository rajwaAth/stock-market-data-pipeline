import pandas as pd
import yfinance as yf

from src.extract.base_extractor import BaseExtractor


class StockReferenceExtractor(BaseExtractor):
    def __init__(self, config):
        super().__init__(
            config=config,
            output_dir="data/raw/stock_reference",
            file_prefix="stock_reference"
        )

    def extract(self):
        records = []

        for ticker in self.tickers:
            print(f"Extracting reference info for {ticker}...")
            try:
                stock = yf.Ticker(ticker)
                info = stock.info
                 
                if info:
                    record = {
                        "ticker": ticker,
                        "company_name": info.get("longName") or info.get("shortName"),
                        "sector": info.get("sector"),
                        "industry": info.get("industry"),
                        "currency": info.get("currency"),
                        "exchange": (
                            info.get("fullExchangeName")
                            or info.get("exchange")
                        ),
                        "country": info.get("country"),
                        "website": info.get("website"),
                        "company_type": info.get("quoteType"),
                        "ingested_at": pd.Timestamp.now(tz="Asia/Jakarta")
                    }
                    records.append(record)

            except Exception as error:
                print(f"Failed {ticker}: {error}")

        if not records:
            raise RuntimeError("No stock reference data was extracted")

        return pd.DataFrame(records)