from src.config.config_loader import ConfigLoader

from src.extract.stock_price_extractor import StockPriceExtractor
from src.extract.corporate_actions_extractor import CorporateActionsExtractor

def main():
    config_loader = ConfigLoader()
    config = config_loader.load()

    print("============== STOCK MARKET DATA PIPELINE ==============")
    print(f'Total tickers: {len(config['tickers'])}')
    print(f'Start date: {config['start_date']}')
    print(f'End date: {config['end_date']}')

    # Initial extractor var
    stock_price_extractor = StockPriceExtractor(config)
    corporate_actions_extractor = CorporateActionsExtractor(config)

    # running extractor
    stock_price_extractor.run()
    corporate_actions_extractor.run()

    print('\nExtraction pipeline completed')

if __name__ == '__main__':
    main()






