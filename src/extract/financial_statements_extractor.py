
import pandas as pd
import yfinance as yf

from src.extract.base_extractor import BaseExtractor


class FinancialStatementsExtractor(BaseExtractor):
    def __init__(self, config):
        super().__init__(
            config=config,
            output_dir="data/raw/financial_statements",
            file_prefix="financial_statements"
        )

    def extract(self):
        records = []

        statement_sources = {
            "income_statement": {
                "annual": "income_stmt",
                "quarterly": "quarterly_income_stmt"
            },
            "balance_sheet": {
                "annual": "balance_sheet",
                "quarterly": "quarterly_balance_sheet"
            },
            "cash_flow": {
                "annual": "cashflow",
                "quarterly": "quarterly_cashflow"
            }
        }

        for ticker in self.tickers:
            print(f"Extracting financial statements: {ticker}")

            try:
                stock = yf.Ticker(ticker)

                # Get reporting currency
                try:
                    info = stock.info
                    currency = (
                        info.get("financialCurrency")
                        or info.get("currency")
                    )
                except Exception:
                    currency = None

                for statement_type, periods in statement_sources.items():
                    for period_type, attribute in periods.items():

                        try:
                            statement = getattr(stock, attribute)

                            if statement is None or statement.empty:
                                print(
                                    f"No data: {ticker} - "
                                    f"{statement_type} - {period_type}"
                                )
                                continue

                            # Convert wide format to long format
                            df = statement.copy()
                            df.index.name = "metric_name"

                            df = (
                                df.reset_index()
                                .melt(
                                    id_vars="metric_name",
                                    var_name="period_end_date",
                                    value_name="metric_value"
                                )
                            )

                            df = df.dropna(subset=["metric_value"])

                            for row in df.itertuples(index=False):
                                records.append({
                                    "ticker": ticker,
                                    "period_end_date": pd.Timestamp(
                                        row.period_end_date
                                    ).date(),
                                    "period_type": period_type,
                                    "statement_type": statement_type,
                                    "metric_name": row.metric_name,
                                    "metric_value": row.metric_value,
                                    "currency": currency,
                                    "ingested_at": pd.Timestamp.now(
                                        tz="Asia/Jakarta"
                                    )
                                })

                        except Exception as error:
                            print(
                                f"Failed: {ticker} - "
                                f"{statement_type} - {period_type}: {error}"
                            )

            except Exception as error:
                print(f"Failed to process {ticker}: {error}")

        if not records:
            raise ValueError(
                "No financial statement data was extracted."
            )

        return pd.DataFrame(records)
