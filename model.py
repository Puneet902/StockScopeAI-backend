# backend/model.py
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
import logging

logger = logging.getLogger(__name__)

def detect_simple_support_resistance(df: pd.DataFrame, window: int = 10) -> pd.DataFrame:
    """
    Adds simple rolling support and resistance levels to the DataFrame.
    These are typically used for short-term breakout detection within the model.
    """
    df = df.copy()
    if len(df) < window:
        # Not enough data for rolling window, fill with NaN
        df["support_simple"] = np.nan
        df["resistance_simple"] = np.nan
        return df

    # Ensure columns are lowercase
    df.columns = df.columns.str.lower()

    # Calculate rolling min for support and rolling max for resistance
    df["support_simple"] = df["low"].rolling(window=window, min_periods=1).min()
    df["resistance_simple"] = df["high"].rolling(window=window, min_periods=1).max()
    return df


def predict_breakout(df: pd.DataFrame) -> str:
    """
    Predicts a bullish breakout, bearish breakdown, or consolidation
    based on the latest price relative to simple S/R and the overall trend.

    Args:
        df (pd.DataFrame): DataFrame with 'close', 'high', 'low', 'support_simple',
                           'resistance_simple' (from detect_simple_support_resistance),
                           and optionally 'ema20', 'ema50' for trend.
    Returns:
        str: A prediction string (e.g., "🔼 Bullish Breakout", "🔻 Bearish Breakdown").
    """
    if len(df) < 50: # Requires sufficient data for trend and indicators
        return "Insufficient Data for Breakout Prediction"

    df = df.copy()
    df.columns = df.columns.str.lower() # Ensure columns are lowercase

    # Add simple S/R if not already present (for robustness)
    if "support_simple" not in df.columns or "resistance_simple" not in df.columns:
        df = detect_simple_support_resistance(df)

    # Drop any rows that might have NaNs from indicator calculations or initial S/R
    df_clean = df.dropna(subset=['close', 'support_simple', 'resistance_simple', 'high', 'low'])

    if df_clean.empty or len(df_clean) < 20: # Need enough *clean* data for reliable analysis
        return "Not enough clean data for prediction"

    # --- Trend Analysis using Linear Regression ---
    # Using a recent window for trend to capture current momentum
    trend_window = min(len(df_clean), 30) # Use up to last 30 periods for trend
    X = np.arange(trend_window).reshape(-1, 1)
    y = df_clean["close"].iloc[-trend_window:].values

    if len(X) < 2:
        return "Not enough data points for trend analysis"

    model = LinearRegression()
    model.fit(X, y)
    trend_slope = model.coef_[0] # Positive for uptrend, negative for downtrend

    # --- Latest Data Points ---
    latest_price = df_clean["close"].iloc[-1]
    latest_resistance = df_clean["resistance_simple"].iloc[-1]
    latest_support = df_clean["support_simple"].iloc[-1]

    # --- Breakout/Breakdown Logic ---
    # Define thresholds to avoid false positives on minor fluctuations
    breakout_tolerance = 1.005 # Price must exceed resistance by X%
    breakdown_tolerance = 0.995 # Price must fall below support by X%
    trend_threshold = 0.001 # Minimum slope to consider a strong trend

    signal = "⚖️ Consolidation"

    if latest_price > latest_resistance * breakout_tolerance and trend_slope > trend_threshold:
        signal = "🔼 Bullish Breakout"
    elif latest_price < latest_support * breakdown_tolerance and trend_slope < -trend_threshold:
        signal = "🔻 Bearish Breakdown"
    elif latest_price > latest_resistance: # Price above resistance but weak/no uptrend
        signal = "↗️ Approaching Resistance, Potential Breakout"
    elif latest_price < latest_support: # Price below support but weak/no downtrend
        signal = "↘️ Approaching Support, Potential Breakdown"

    # Additional trend sentiment based on EMAs if available
    if "ema20" in df_clean.columns and "ema50" in df_clean.columns:
        if df_clean["ema20"].iloc[-1] > df_clean["ema50"].iloc[-1] and df_clean["close"].iloc[-1] > df_clean["ema20"].iloc[-1]:
            if "Bullish" not in signal: # Don't override a stronger breakout signal
                signal += " (EMA Golden Cross)"
        elif df_clean["ema20"].iloc[-1] < df_clean["ema50"].iloc[-1] and df_clean["close"].iloc[-1] < df_clean["ema20"].iloc[-1]:
            if "Bearish" not in signal:
                signal += " (EMA Death Cross)"

    return signal


def analyze_stock(df: pd.DataFrame) -> dict:
    """
    Performs a comprehensive analysis on the DataFrame including various indicators
    and generates actionable insights.

    Args:
        df (pd.DataFrame): DataFrame with 'open', 'high', 'low', 'close', 'volume'
                           and all technical indicators added by `add_indicators()`.
    Returns:
        dict: A dictionary containing the analysis results.
    """
    if df.empty:
        logger.warning("Attempted to analyze an empty DataFrame.")
        return {
            "latest_price": None,
            "signal": "No data for analysis",
            "current_trend": "Unknown",
            "message": "Please check if data fetching was successful."
        }

    # Ensure all columns are lowercase for consistency
    df.columns = df.columns.str.lower()

    # The `main.py` is responsible for calling `add_indicators` and `detect_levels`.
    # So `df` here should already contain all those calculated columns.
    # We will only add simple S/R again specifically for the `predict_breakout` function.
    df = detect_simple_support_resistance(df)

    signal = predict_breakout(df)
    latest = df.iloc[-1] # Get the last row for the most recent indicator values

    # Determine current trend based on EMAs (if available)
    current_trend = "Neutral"
    if "ema20" in latest and "ema50" in latest and not pd.isna(latest["ema20"]) and not pd.isna(latest["ema50"]):
        if latest["ema20"] > latest["ema50"]:
            current_trend = "Uptrend"
        elif latest["ema20"] < latest["ema50"]:
            current_trend = "Downtrend"
    elif "ema200" in latest and not pd.isna(latest["ema200"]):
        if latest["close"] > latest["ema200"]:
            current_trend = "Long-term Uptrend"
        elif latest["close"] < latest["ema200"]:
            current_trend = "Long-term Downtrend"

    # Generate a sentiment/recommendation based on multiple indicators
    sentiment_score = 0
    recommendation = "Hold"
    
    # RSI: Bullish if oversold, Bearish if overbought
    if "rsi" in latest and not pd.isna(latest["rsi"]):
        if latest["rsi"] < 30: sentiment_score += 1 # Oversold, bullish
        if latest["rsi"] > 70: sentiment_score -= 1 # Overbought, bearish

    # MACD: Bullish if MACD > Signal, Bearish if MACD < Signal
    if "macd" in latest and "macd_signal" in latest and not pd.isna(latest["macd"]) and not pd.isna(latest["macd_signal"]):
        if latest["macd"] > latest["macd_signal"]: sentiment_score += 1
        if latest["macd"] < latest["macd_signal"]: sentiment_score -= 1

    # Bollinger Bands: Price above middle band (bullish), below (bearish)
    if "bb_middle" in latest and not pd.isna(latest["bb_middle"]):
        if latest["close"] > latest["bb_middle"]: sentiment_score += 1
        if latest["close"] < latest["bb_middle"]: sentiment_score -= 1

    # Volume: High volume on upward movement (bullish), high volume on downward (bearish)
    if "vol_sma_ratio" in latest and "close" in latest and "open" in latest and not pd.isna(latest["vol_sma_ratio"]):
        if latest["vol_sma_ratio"] > 1.2: # Significantly higher volume
            if latest["close"] > latest["open"]: sentiment_score += 0.5 # Green candle, high volume
            elif latest["close"] < latest["open"]: sentiment_score -= 0.5 # Red candle, high volume

    if sentiment_score >= 2:
        recommendation = "Buy"
    elif sentiment_score <= -2:
        recommendation = "Sell"

    # Prepare the analysis output dictionary
    analysis_output = {
        "latest_timestamp": latest.get("timestamp", pd.NaT).isoformat() if "timestamp" in latest and not pd.isna(latest.get("timestamp")) else None,
        "latest_price": round(float(latest["close"]), 4) if "close" in latest and not pd.isna(latest["close"]) else None,
        "signal": signal,
        "recommendation": recommendation
    }