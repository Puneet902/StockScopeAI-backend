# backend/support_resistance.py
import pandas as pd
import numpy as np
from scipy.signal import argrelextrema
import logging

logger = logging.getLogger(__name__)

def detect_levels(df: pd.DataFrame, window: int = 20):
    """
    Detects potential support and resistance levels using local extrema,
    with an optional volume confirmation.
    Returns two lists: support_levels, resistance_levels (raw pivot prices).

    Args:
        df (pd.DataFrame): DataFrame with 'high', 'low', 'close', and 'volume' columns.
                           Column names will be lowercased automatically.
        window (int): The window size for local extrema detection.
                      Larger window means fewer, more significant levels.
                      Should be an even number, as it's typically a look-back period.
    """
    df = df.copy()

    # Standardize column names to lowercase
    df.columns = df.columns.str.lower()

    # Check for essential columns
    required_cols = ['high', 'low', 'volume', 'close']
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        logger.warning(f"Missing columns for level detection: {missing_cols}. Returning empty lists.")
        return [], []

    # Ensure enough data points for the window
    if len(df) < window * 2: # Need at least twice the window for reliable extrema
        logger.debug(f"DataFrame length ({len(df)}) too short for window ({window}). Returning min/max as temporary levels.")
        if not df.empty:
            # Fallback: simple min/max of the existing data
            return [round(float(df["low"].min()), 4)], [round(float(df["high"].max()), 4)]
        return [], []

    # Calculate local extrema indices
    # `order` parameter in argrelextrema: how many points to compare on either side
    # For a 'window', we usually compare `window` points on either side.
    # Using a 2*window for a broader view for extrema.
    try:
        # Find local maxima on 'high' prices
        res_idx = argrelextrema(df["high"].values, comparator=np.greater_equal, order=window)[0]
        # Find local minima on 'low' prices
        sup_idx = argrelextrema(df["low"].values, comparator=np.less_equal, order=window)[0]
    except Exception as e:
        logger.error(f"Error during argrelextrema calculation: {e}", exc_info=True)
        return [], []

    resistance_prices = [float(df["high"].iat[i]) for i in res_idx]
    support_prices = [float(df["low"].iat[i]) for i in sup_idx]

    # Optional: Volume confirmation for stronger levels
    # This part requires 'volume' which is checked above.
    avg_vol = df["volume"].rolling(window=window, min_periods=1).mean()

    resistance_conf = []
    for idx in res_idx:
        # Ensure index is within bounds and volume is significant
        if idx < len(df) and df["volume"].iat[idx] > avg_vol.iat[idx]:
            resistance_conf.append(float(df["high"].iat[idx]))

    support_conf = []
    for idx in sup_idx:
        if idx < len(df) and df["volume"].iat[idx] > avg_vol.iat[idx]:
            support_conf.append(float(df["low"].iat[idx]))

    # Prioritize volume-confirmed levels; if none, use all detected levels
    final_resistance_list = resistance_conf if resistance_conf else resistance_prices
    final_support_list = support_conf if support_conf else support_prices

    # Return unique sorted lists of rounded prices
    final_resistance_list = sorted(list(set([round(x, 4) for x in final_resistance_list])))
    final_support_list = sorted(list(set([round(x, 4) for x in final_support_list])))

    return final_support_list, final_resistance_list


def compress_levels(levels: list[float], tolerance: float = 0.005) -> list[float]:
    """
    Merges nearby price levels within a given relative tolerance.
    For example, tolerance=0.005 (0.5%) means levels within 0.5% of each other are merged.

    Args:
        levels (list[float]): A list of price levels (support or resistance).
        tolerance (float): The maximum relative difference for levels to be merged.
                           (e.g., 0.01 for 1% tolerance).
    Returns:
        list[float]: A new list with compressed and averaged levels.
    """
    if not levels:
        return []

    levels = sorted(list(levels))
    compressed_levels = [levels[0]]

    for current_level in levels[1:]:
        last_compressed_level = compressed_levels[-1]
        # Check if the current level is within tolerance of the last compressed level
        # Use max(last_compressed_level, 1e-8) to avoid division by zero for very small prices
        if abs(current_level - last_compressed_level) / max(last_compressed_level, 1e-8) <= tolerance:
            # Merge by averaging the two levels
            compressed_levels[-1] = round((last_compressed_level + current_level) / 2.0, 4)
        else:
            compressed_levels.append(round(current_level, 4))

    return compressed_levels