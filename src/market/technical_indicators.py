"""
Technical Indicators Module for FINALYTICS.

Computes RSI, Moving Averages, MACD, Bollinger Bands
from stock price data for market signal analysis.
"""

import pandas as pd
import numpy as np
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class TechnicalAnalyzer:
    """Compute technical indicators on stock price data."""

    def compute_all(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Compute all technical indicators and return enriched DataFrame.

        Args:
            df: DataFrame with at least a 'Close' column.

        Returns:
            DataFrame with added indicator columns.
        """
        df = df.copy()
        df = self.add_moving_averages(df)
        df = self.add_rsi(df)
        df = self.add_macd(df)
        df = self.add_bollinger_bands(df)
        return df

    def add_moving_averages(
        self, df: pd.DataFrame,
        short: int = 20, long: int = 50
    ) -> pd.DataFrame:
        """Add Simple Moving Averages (SMA)."""
        df[f'SMA_{short}'] = df['Close'].rolling(window=short).mean().round(2)
        df[f'SMA_{long}'] = df['Close'].rolling(window=long).mean().round(2)
        return df

    def add_rsi(self, df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        """
        Add Relative Strength Index (RSI).

        RSI > 70  → Overbought (potential sell signal)
        RSI < 30  → Oversold (potential buy signal)
        """
        delta = df['Close'].diff()
        gain = delta.where(delta > 0, 0.0)
        loss = (-delta).where(delta < 0, 0.0)

        avg_gain = gain.rolling(window=period, min_periods=period).mean()
        avg_loss = loss.rolling(window=period, min_periods=period).mean()

        rs = avg_gain / avg_loss
        df['RSI'] = (100 - (100 / (1 + rs))).round(2)
        return df

    def add_macd(
        self, df: pd.DataFrame,
        fast: int = 12, slow: int = 26, signal: int = 9
    ) -> pd.DataFrame:
        """
        Add MACD (Moving Average Convergence Divergence).

        MACD Line = EMA(fast) - EMA(slow)
        Signal Line = EMA of MACD Line
        Histogram = MACD - Signal (positive = bullish, negative = bearish)
        """
        ema_fast = df['Close'].ewm(span=fast, adjust=False).mean()
        ema_slow = df['Close'].ewm(span=slow, adjust=False).mean()

        df['MACD'] = (ema_fast - ema_slow).round(2)
        df['MACD_Signal'] = df['MACD'].ewm(span=signal, adjust=False).mean().round(2)
        df['MACD_Hist'] = (df['MACD'] - df['MACD_Signal']).round(2)
        return df

    def add_bollinger_bands(
        self, df: pd.DataFrame,
        period: int = 20, std_dev: float = 2.0
    ) -> pd.DataFrame:
        """Add Bollinger Bands (upper, middle, lower)."""
        sma = df['Close'].rolling(window=period).mean()
        std = df['Close'].rolling(window=period).std()

        df['BB_Upper'] = (sma + std_dev * std).round(2)
        df['BB_Middle'] = sma.round(2)
        df['BB_Lower'] = (sma - std_dev * std).round(2)
        return df

    def get_signal_summary(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate a human-readable signal summary from the latest data point.

        Returns:
            Dict with signal interpretations.
        """
        if df.empty:
            return {'error': 'No data available'}

        latest = df.iloc[-1]
        signals = {}

        # RSI Signal
        rsi = latest.get('RSI')
        if rsi is not None and not pd.isna(rsi):
            if rsi > 70:
                signals['RSI'] = {'value': rsi, 'signal': 'OVERBOUGHT', 'color': 'red'}
            elif rsi < 30:
                signals['RSI'] = {'value': rsi, 'signal': 'OVERSOLD', 'color': 'green'}
            else:
                signals['RSI'] = {'value': rsi, 'signal': 'NEUTRAL', 'color': 'gray'}

        # MACD Signal
        macd_hist = latest.get('MACD_Hist')
        if macd_hist is not None and not pd.isna(macd_hist):
            if macd_hist > 0:
                signals['MACD'] = {'value': macd_hist, 'signal': 'BULLISH', 'color': 'green'}
            else:
                signals['MACD'] = {'value': macd_hist, 'signal': 'BEARISH', 'color': 'red'}

        # Moving Average crossover
        sma_20 = latest.get('SMA_20')
        sma_50 = latest.get('SMA_50')
        if sma_20 is not None and sma_50 is not None:
            if not pd.isna(sma_20) and not pd.isna(sma_50):
                if sma_20 > sma_50:
                    signals['MA_Cross'] = {'signal': 'BULLISH (SMA20 > SMA50)', 'color': 'green'}
                else:
                    signals['MA_Cross'] = {'signal': 'BEARISH (SMA20 < SMA50)', 'color': 'red'}

        # Price vs Bollinger
        close = latest.get('Close')
        bb_upper = latest.get('BB_Upper')
        bb_lower = latest.get('BB_Lower')
        if close and bb_upper and bb_lower:
            if not pd.isna(bb_upper) and not pd.isna(bb_lower):
                if close > bb_upper:
                    signals['Bollinger'] = {'signal': 'ABOVE UPPER BAND', 'color': 'red'}
                elif close < bb_lower:
                    signals['Bollinger'] = {'signal': 'BELOW LOWER BAND', 'color': 'green'}
                else:
                    signals['Bollinger'] = {'signal': 'WITHIN BANDS', 'color': 'gray'}

        signals['price'] = round(float(close), 2) if close else None
        return signals


# ---------- CLI Test ----------
if __name__ == "__main__":
    from stock_data import StockDataFetcher

    fetcher = StockDataFetcher()
    analyzer = TechnicalAnalyzer()

    data = fetcher.fetch_stock_data("SBI", period="1y")
    if data is not None:
        enriched = analyzer.compute_all(data)
        print(enriched[['Close', 'SMA_20', 'RSI', 'MACD', 'MACD_Signal']].tail(5))

        signals = analyzer.get_signal_summary(enriched)
        print("\nSignal Summary:")
        for k, v in signals.items():
            print(f"  {k}: {v}")
