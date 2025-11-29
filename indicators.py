# backend/indicators.py
import pandas as pd
import numpy as np
from ta.momentum import RSIIndicator, StochasticOscillator
from ta.trend import EMAIndicator, MACD, IchimokuIndicator
from ta.volatility import BollingerBands
from ta.volume import VolumeWeightedAveragePrice

def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add a comprehensive set of technical indicators to the dataframe.
    Ensures column names are standardized to lowercase for consistency.
    Handles missing required columns and NaN values gracefully.
    """
    df = df.copy()

    # Standardize column names to lowercase
    df.columns = df.columns.str.lower()

    # Check for essential columns required by most indicators
    required_cols = ['open', 'high', 'low', 'close', 'volume']
    missing_cols = [col for col in required_cols if col not in df.columns]

    if missing_cols:
        raise ValueError(f"Missing essential columns for indicator calculation: {missing_cols}. Cannot proceed.")

    # --- Trend Indicators ---
    # EMA (Exponential Moving Averages)
    df["ema20"] = EMAIndicator(df["close"], window=20).ema_indicator()
    df["ema50"] = EMAIndicator(df["close"], window=50).ema_indicator()
    df["ema200"] = EMAIndicator(df["close"], window=200).ema_indicator() # Long-term trend

    # MACD (Moving Average Convergence Divergence)
    macd = MACD(df["close"], window_fast=12, window_slow=26, window_sign=9)
    df["macd"] = macd.macd()
    df["macd_signal"] = macd.macd_signal()
    df["macd_hist"] = macd.macd_diff() # MACD Histogram

    # Ichimoku Kinko Hyo (Cloud) - Requires more data, can produce many NaNs initially
    # If not enough data, these columns will be mostly NaN
    ichimoku = IchimokuIndicator(
        high=df["high"], low=df["low"], close=df["close"],
        window1=9, window2=26, window3=52, window_senkou=26
    )
    df["ichimoku_conv"] = ichimoku.ichimoku_conversion_line()
    df["ichimoku_base"] = ichimoku.ichimoku_base_line()
    df["ichimoku_a"] = ichimoku.ichimoku_a() # Leading Span A
    df["ichimoku_b"] = ichimoku.ichimoku_b() # Leading Span B


    # --- Momentum Indicators ---
    # RSI (Relative Strength Index)
    df["rsi"] = RSIIndicator(df["close"], window=14).rsi()

    # Stochastic Oscillator
    stoch = StochasticOscillator(high=df["high"], low=df["low"], close=df["close"], window=14, smooth_window=3)
    df["stoch_k"] = stoch.stoch()
    df["stoch_d"] = stoch.stoch_signal()

    # --- Volatility Indicators ---
    # Bollinger Bands
    bb = BollingerBands(df["close"], window=20, window_dev=2)
    df["bb_upper"] = bb.bollinger_hband()
    df["bb_lower"] = bb.bollinger_lband()
    df["bb_middle"] = bb.bollinger_mavg() # Middle band (SMA)

    # Bollinger Band Percentage (position within bands: 0 to 1)
    df["bbp"] = (df["close"] - df["bb_lower"]) / (df["bb_upper"] - df["bb_lower"] + 1e-9)
    df["bb_width"] = (df["bb_upper"] - df["bb_lower"]) / (df["bb_middle"] + 1e-9) # Band width normalized

    # --- Volume Indicators ---
    # Volume SMA and ratio
    df["vol_sma"] = df["volume"].rolling(window=20, min_periods=1).mean() # Use 20-period for consistency
    df["vol_sma_ratio"] = df["volume"] / (df["vol_sma"] + 1e-9)

    # VWAP (Volume Weighted Average Price) - only makes sense for intraday data
    if 'timestamp' in df.columns and pd.api.types.is_datetime64_any_dtype(df['timestamp']):
        # If your data is truly intraday, you might group by day to calculate VWAP for each day
        # For simplicity, here's a cumulative VWAP which resets daily or for the whole period if not grouped
        # Ensure 'timestamp' is sorted if grouping
        df['vwap'] = df.groupby(df['timestamp'].dt.date, group_keys=False).apply(
            lambda x: (x['close'] * x['volume']).cumsum() / x['volume'].cumsum()
        )
    else:
        df["vwap"] = np.nan # Not applicable or missing timestamp

    # --- Handle NaN values ---
    # Forward fill then backward fill to handle NaNs at the beginning/end introduced by indicators.
    # This assumes that a previous valid value is suitable for filling.
    df = df.ffill().bfill()

    # If there are still NaNs (e.g., if the DataFrame was too short for the longest indicator window), fill with 0
    # Or, you might drop rows with NaNs depending on your analysis strategy.
    df = df.fillna(0) # Filling with 0 is a common fallback, but consider its impact on your model.

    return df