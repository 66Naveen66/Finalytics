"""
Stock Market Data Module for FINALYTICS.

Fetches historical stock prices for Indian banks using yfinance.
Maps bank names to BSE/NSE ticker symbols.
"""

import yfinance as yf
import pandas as pd
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# NSE ticker mapping for Indian banks
BANK_TICKERS = {
    'SBI': 'SBIN.NS',
    'HDFC': 'HDFCBANK.NS',
    'ICICI': 'ICICIBANK.NS',
    'Axis': 'AXISBANK.NS',
    'Kotak': 'KOTAKBANK.NS',
    'BoB': 'BANKBARODA.NS',
    'PNB': 'PNB.NS',
    'Canara': 'CANBK.NS',
    'IndusInd': 'INDUSINDBK.NS',
    'YES_Bank': 'YESBANK.NS',
}

# Nifty Bank index for sector benchmark
NIFTY_BANK_TICKER = '^NSEBANK'


class StockDataFetcher:
    """Fetch and manage stock price data for Indian banks."""

    def __init__(self):
        self.cache: Dict[str, pd.DataFrame] = {}

    def get_ticker(self, bank_name: str) -> Optional[str]:
        """Get NSE ticker symbol for a bank name."""
        return BANK_TICKERS.get(bank_name)

    def fetch_stock_data(
        self,
        bank_name: str,
        period: str = "2y",
        interval: str = "1d"
    ) -> Optional[pd.DataFrame]:
        """
        Fetch historical stock data for a bank.

        Args:
            bank_name: Bank name (e.g., 'SBI', 'HDFC').
            period: Data period ('1y', '2y', '5y', 'max').
            interval: Data interval ('1d', '1wk', '1mo').

        Returns:
            DataFrame with OHLCV data, or None on failure.
        """
        cache_key = f"{bank_name}_{period}_{interval}"
        if cache_key in self.cache:
            return self.cache[cache_key]

        ticker = self.get_ticker(bank_name)
        if not ticker:
            logger.warning(f"No ticker found for bank: {bank_name}")
            return None

        try:
            logger.info(f"Fetching stock data for {bank_name} ({ticker})...")
            stock = yf.Ticker(ticker)
            df = stock.history(period=period, interval=interval)

            if df.empty:
                logger.warning(f"No data returned for {ticker}")
                return None

            # Clean up columns
            df = df[['Open', 'High', 'Low', 'Close', 'Volume']].copy()
            df.index = pd.to_datetime(df.index).tz_localize(None)
            df = df.round(2)

            self.cache[cache_key] = df
            logger.info(f"Fetched {len(df)} rows for {bank_name}")
            return df

        except Exception as e:
            logger.error(f"Failed to fetch data for {bank_name}: {e}")
            return None

    def fetch_multiple_banks(
        self,
        bank_names: List[str],
        period: str = "1y"
    ) -> Dict[str, pd.DataFrame]:
        """Fetch stock data for multiple banks."""
        results = {}
        for bank in bank_names:
            data = self.fetch_stock_data(bank, period=period)
            if data is not None:
                results[bank] = data
        return results

    def get_latest_price(self, bank_name: str) -> Optional[Dict[str, Any]]:
        """Get the latest price info for a bank."""
        ticker = self.get_ticker(bank_name)
        if not ticker:
            return None

        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            return {
                'bank': bank_name,
                'ticker': ticker,
                'current_price': info.get('currentPrice') or info.get('regularMarketPrice'),
                'day_high': info.get('dayHigh'),
                'day_low': info.get('dayLow'),
                'fifty_two_week_high': info.get('fiftyTwoWeekHigh'),
                'fifty_two_week_low': info.get('fiftyTwoWeekLow'),
                'market_cap': info.get('marketCap'),
                'pe_ratio': info.get('trailingPE'),
                'pb_ratio': info.get('priceToBook'),
                'dividend_yield': info.get('dividendYield'),
            }
        except Exception as e:
            logger.error(f"Failed to get latest price for {bank_name}: {e}")
            return None

    def get_price_change(
        self,
        bank_name: str,
        days: int = 30
    ) -> Optional[Dict[str, float]]:
        """Calculate price change over N days."""
        df = self.fetch_stock_data(bank_name, period="3mo")
        if df is None or len(df) < 2:
            return None

        current = df['Close'].iloc[-1]
        past = df['Close'].iloc[-min(days, len(df))]
        change = ((current - past) / past) * 100

        return {
            'bank': bank_name,
            'current_price': round(current, 2),
            'price_n_days_ago': round(past, 2),
            'change_percent': round(change, 2),
            'days': days
        }

    def fetch_nifty_bank(self, period: str = "1y") -> Optional[pd.DataFrame]:
        """Fetch Nifty Bank index data for sector benchmark."""
        try:
            idx = yf.Ticker(NIFTY_BANK_TICKER)
            df = idx.history(period=period)
            if not df.empty:
                df = df[['Open', 'High', 'Low', 'Close', 'Volume']].copy()
                df.index = pd.to_datetime(df.index).tz_localize(None)
            return df
        except Exception as e:
            logger.error(f"Failed to fetch Nifty Bank: {e}")
            return None


# ---------- CLI Test ----------
if __name__ == "__main__":
    fetcher = StockDataFetcher()

    # Test single bank
    data = fetcher.fetch_stock_data("SBI", period="6mo")
    if data is not None:
        print(f"SBI stock data: {len(data)} rows")
        print(data.tail(3))

    # Test price change
    change = fetcher.get_price_change("SBI", days=30)
    if change:
        print(f"\nSBI 30-day change: {change['change_percent']}%")
