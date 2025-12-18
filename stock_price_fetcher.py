import yfinance as yf
import logging
from datetime import datetime, timedelta
import pandas as pd

logger = logging.getLogger(__name__)

class StockPriceFetcher:
    def __init__(self):
        self.cache = {}
        self.cache_timeout = 300
        
    def get_current_price(self, ticker):
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            current_price = info.get('currentPrice') or info.get('regularMarketPrice')
            
            if current_price:
                return float(current_price)
            
            hist = stock.history(period='1d')
            if not hist.empty:
                return float(hist['Close'].iloc[-1])
                
            logger.warning(f"Could not fetch price for {ticker}")
            return None
            
        except Exception as e:
            logger.error(f"Error fetching price for {ticker}: {e}")
            return None
    
    def get_historical_prices(self, ticker, period='5d', interval='1d'):
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period=period, interval=interval)
            
            if hist.empty:
                logger.warning(f"No historical data for {ticker}")
                return []
            
            prices = []
            for index, row in hist.iterrows():
                prices.append({
                    'timestamp': index.isoformat(),
                    'price': float(row['Close']),
                    'date': index.strftime('%Y-%m-%d %H:%M')
                })
            
            return prices
            
        except Exception as e:
            logger.error(f"Error fetching historical prices for {ticker}: {e}")
            return []
    
    def get_multiple_prices(self, tickers):
        prices = {}
        for ticker in tickers:
            price = self.get_current_price(ticker)
            if price:
                prices[ticker] = price
        return prices

stock_price_fetcher = StockPriceFetcher()
