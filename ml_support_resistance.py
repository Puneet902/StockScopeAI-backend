"""
Advanced Support and Resistance Detection using Machine Learning and Technical Analysis
"""
import numpy as np
import pandas as pd
from scipy.signal import argrelextrema
from sklearn.cluster import DBSCAN
import logging

logger = logging.getLogger(__name__)


def calculate_pivot_points(high, low, close):
    """
    Calculate classic pivot points (PP, R1, R2, R3, S1, S2, S3)
    """
    pp = (high + low + close) / 3
    r1 = 2 * pp - low
    r2 = pp + (high - low)
    r3 = high + 2 * (pp - low)
    s1 = 2 * pp - high
    s2 = pp - (high - low)
    s3 = low - 2 * (high - pp)
    
    return {
        'pivot': pp,
        'resistance': [r1, r2, r3],
        'support': [s1, s2, s3]
    }


def calculate_fibonacci_levels(high, low, current_price):
    """
    Calculate Fibonacci retracement levels
    """
    diff = high - low
    
    # Fibonacci ratios
    fib_levels = {
        0.236: high - (diff * 0.236),
        0.382: high - (diff * 0.382),
        0.500: high - (diff * 0.500),
        0.618: high - (diff * 0.618),
        0.786: high - (diff * 0.786),
    }
    
    support = []
    resistance = []
    
    for ratio, level in fib_levels.items():
        if level < current_price:
            support.append(level)
        elif level > current_price:
            resistance.append(level)
    
    return support, resistance


def detect_swing_points(prices, order=5):
    """
    Detect swing highs and lows using local extrema
    """
    if len(prices) < order * 2:
        return [], []
    
    # Find local maxima (resistance)
    highs_idx = argrelextrema(prices, np.greater_equal, order=order)[0]
    # Find local minima (support)
    lows_idx = argrelextrema(prices, np.less_equal, order=order)[0]
    
    highs = prices[highs_idx].tolist()
    lows = prices[lows_idx].tolist()
    
    return lows, highs


def cluster_levels(levels, tolerance=0.02):
    """
    Cluster nearby price levels using DBSCAN
    tolerance: percentage difference (e.g., 0.02 = 2%)
    """
    if not levels or len(levels) < 2:
        return levels
    
    levels_array = np.array(levels).reshape(-1, 1)
    
    # Calculate epsilon based on tolerance
    eps = np.mean(levels_array) * tolerance
    
    # Cluster using DBSCAN
    clustering = DBSCAN(eps=eps, min_samples=1).fit(levels_array)
    
    # Get cluster centers
    clustered_levels = []
    for label in set(clustering.labels_):
        cluster_points = levels_array[clustering.labels_ == label]
        clustered_levels.append(float(np.mean(cluster_points)))
    
    return sorted(clustered_levels)


def calculate_support_resistance(
    current_price: float,
    day_high: float,
    day_low: float,
    prev_close: float,
    historical_data: pd.DataFrame = None
):
    """
    Calculate support and resistance levels using multiple methods
    
    Args:
        current_price: Current stock price
        day_high: Day's high price
        day_low: Day's low price
        prev_close: Previous close price
        historical_data: Optional DataFrame with historical prices
    
    Returns:
        dict with support and resistance levels
    """
    all_support = []
    all_resistance = []
    
    # Method 1: Pivot Points (Classic)
    pivots = calculate_pivot_points(day_high, day_low, current_price)
    all_support.extend([s for s in pivots['support'] if s > 0 and s < current_price])
    all_resistance.extend([r for r in pivots['resistance'] if r > current_price])
    
    # Method 2: Fibonacci Levels
    fib_support, fib_resistance = calculate_fibonacci_levels(day_high, day_low, current_price)
    all_support.extend(fib_support)
    all_resistance.extend(fib_resistance)
    
    # Method 3: Percentage-based levels
    # Support levels
    all_support.extend([
        current_price * 0.99,   # 1% below
        current_price * 0.98,   # 2% below
        current_price * 0.97,   # 3% below
        current_price * 0.95,   # 5% below
        day_low,                # Day's low
        prev_close * 0.98,      # 2% below previous close
    ])
    
    # Resistance levels
    all_resistance.extend([
        current_price * 1.01,   # 1% above
        current_price * 1.02,   # 2% above
        current_price * 1.03,   # 3% above
        current_price * 1.05,   # 5% above
        day_high,               # Day's high
        prev_close * 1.02,      # 2% above previous close
    ])
    
    # Method 4: Historical swing points (if data available)
    if historical_data is not None and len(historical_data) > 10:
        try:
            prices = historical_data['close'].values if 'close' in historical_data.columns else historical_data['lastPrice'].values
            swing_lows, swing_highs = detect_swing_points(prices, order=3)
            all_support.extend([s for s in swing_lows if s < current_price])
            all_resistance.extend([r for r in swing_highs if r > current_price])
        except Exception as e:
            logger.warning(f"Could not calculate swing points: {e}")
    
    # Filter and clean levels
    all_support = [s for s in all_support if s > 0 and s < current_price]
    all_resistance = [r for r in all_resistance if r > current_price]
    
    # Cluster nearby levels
    support_clustered = cluster_levels(all_support, tolerance=0.015)
    resistance_clustered = cluster_levels(all_resistance, tolerance=0.015)
    
    # Sort and take top levels - only the best 2 closest to current price
    support_levels = sorted(support_clustered, reverse=True)[:2]  # Top 2 closest to current
    resistance_levels = sorted(resistance_clustered)[:2]  # Top 2 closest to current
    
    # Round to 2 decimal places
    support_levels = [round(s, 2) for s in support_levels]
    resistance_levels = [round(r, 2) for r in resistance_levels]
    
    # Ensure we always have at least 2 levels (but no more than 2)
    if len(support_levels) < 2:
        fallback_support = [
            round(current_price * 0.98, 2),
            round(current_price * 0.96, 2),
        ]
        support_levels.extend([s for s in fallback_support if s not in support_levels])
        support_levels = sorted(set(support_levels), reverse=True)[:2]
    
    if len(resistance_levels) < 2:
        fallback_resistance = [
            round(current_price * 1.02, 2),
            round(current_price * 1.04, 2),
        ]
        resistance_levels.extend([r for r in fallback_resistance if r not in resistance_levels])
        resistance_levels = sorted(set(resistance_levels))[:2]
    
    return {
        'support': support_levels,
        'resistance': resistance_levels,
        'pivot_point': round(pivots['pivot'], 2),
        'strength': calculate_level_strength(support_levels, resistance_levels, current_price)
    }


def calculate_level_strength(support_levels, resistance_levels, current_price):
    """
    Calculate the strength/confidence of support and resistance levels
    """
    if not support_levels or not resistance_levels:
        return 0.5
    
    # Calculate distance to nearest support and resistance
    nearest_support = max([s for s in support_levels if s < current_price], default=current_price * 0.95)
    nearest_resistance = min([r for r in resistance_levels if r > current_price], default=current_price * 1.05)
    
    support_distance = (current_price - nearest_support) / current_price
    resistance_distance = (nearest_resistance - current_price) / current_price
    
    # Strength is higher when levels are closer
    strength = 1 - min(support_distance + resistance_distance, 1.0)
    
    return round(strength, 2)


def analyze_breakout_probability(current_price, support_levels, resistance_levels, price_change_percent):
    """
    Analyze the probability of a breakout
    """
    if not resistance_levels:
        return 0.5
    
    nearest_resistance = min(resistance_levels)
    distance_to_resistance = (nearest_resistance - current_price) / current_price
    
    # Higher probability if:
    # 1. Price is close to resistance
    # 2. Positive price momentum
    # 3. Strong volume (would need volume data)
    
    proximity_score = max(0, 1 - (distance_to_resistance / 0.02))  # Within 2%
    momentum_score = min(1, max(0, price_change_percent / 5))  # Up to 5% gain
    
    breakout_probability = (proximity_score * 0.6 + momentum_score * 0.4)
    
    return round(breakout_probability, 2)
