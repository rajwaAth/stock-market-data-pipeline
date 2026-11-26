from src.config.config_loader import ConfigLoader

from src.extract.stock_price_extractor import StockPriceExtractor
from src.extract.corporate_actions_extractor import CorporateActionsExtractor
from src.extract.financial_statements_extractor import FinancialStatementsExtractor
from src.extract.stock_reference_extractor import StockReferenceExtractor

import warnings
warnings.filterwarnings("ignore")

def main():
    config = ConfigLoader().load()

    print("============== STOCK MARKET DATA PIPELINE ==============")
    print(f'Total tickers: {len(config['tickers'])}')
    print(f'Start date: {config['start_date']}')
    print(f'End date: {config['end_date']}')

    extractors = {
        'stock price': StockPriceExtractor(config),
        'corporate actions': CorporateActionsExtractor(config),
        'financial statements': FinancialStatementsExtractor(config),
        'stock reference': StockReferenceExtractor(config)
    }

    pipeline_results = {}

    for name, extractor in extractors.items():
        print(f'============== Running {name} extractors ==============')
        try:
            extractor.run()
            pipeline_results[name] = "SUCCESS"
        except Exception as error:
            pipeline_results[name] = "FAILED: {error}"
            print(f"Extractor {name} failed: {error}")

    print('\nExtraction pipeline completed')
    print('\n============== PIPELINE SUMMARY ==============')
    for name, status in pipeline_results.items():
        if status == "SUCCESS":
            print(f"{name:<22}: SUCCESS")
        else:
            print(f"{name:<22}: FAILED")     

if __name__ == '__main__':
    main()






