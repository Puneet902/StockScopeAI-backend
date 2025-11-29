import sys
import os

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any
from data_fetch import fetch_nse_data
from ml_support_resistance import calculate_support_resistance, analyze_breakout_probability
from ai_chat import get_ai_response
from fundamentals_fetch import fetch_fundamentals, get_peer_comparison
import logging

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Pydantic model for chat request
class ChatRequest(BaseModel):
    message: str
    stock_data: Dict[str, Any]


@app.get("/analyze")
def analyze_stock(symbol: str):
    try:
        logger.info(f"📊 Analyzing {symbol}...")
        df = fetch_nse_data(symbol)

        last_close = float(df["lastPrice"].iloc[-1])
        day_low = float(df["dayLow"].iloc[-1])
        day_high = float(df["dayHigh"].iloc[-1])
        prev_close = float(df["previousClose"].iloc[-1])

        # Calculate price change percentage
        price_change_percent = ((last_close - prev_close) / prev_close) * 100 if prev_close else 0
        
        # Use advanced ML-based support/resistance detection
        sr_analysis = calculate_support_resistance(
            current_price=last_close,
            day_high=day_high,
            day_low=day_low,
            prev_close=prev_close,
            historical_data=None  # Can be enhanced with historical data
        )
        
        support_levels = sr_analysis['support']
        resistance_levels = sr_analysis['resistance']
        level_strength = sr_analysis['strength']
        
        # Calculate breakout probability
        breakout_prob = analyze_breakout_probability(
            last_close, support_levels, resistance_levels, price_change_percent
        )
        
        # Determine signal based on price position and momentum
        nearest_resistance = min(resistance_levels) if resistance_levels else last_close * 1.05
        nearest_support = max(support_levels) if support_levels else last_close * 0.95
        
        resistance_distance = (nearest_resistance - last_close) / last_close
        support_distance = (last_close - nearest_support) / last_close
        
        # Signal logic
        if last_close >= day_high and price_change_percent > 1:
            signal = "bullish_breakout"
            confidence = min(0.95, 0.70 + breakout_prob * 0.25)
        elif last_close <= day_low and price_change_percent < -1:
            signal = "bearish_breakdown"
            confidence = min(0.95, 0.70 + abs(price_change_percent) * 0.05)
        elif resistance_distance < 0.01 and price_change_percent > 0.5:
            signal = "bullish_breakout"
            confidence = 0.75
        elif support_distance < 0.01 and price_change_percent < -0.5:
            signal = "bearish_breakdown"
            confidence = 0.75
        elif price_change_percent > 2:
            signal = "bullish_breakout"
            confidence = 0.80
        elif price_change_percent < -2:
            signal = "bearish_breakdown"
            confidence = 0.80
        else:
            signal = "neutral"
            confidence = 0.50 + level_strength * 0.2

        logger.info(f"✅ Analysis complete for {symbol}")
        logger.info(f"   Price: ₹{last_close:.2f} | Signal: {signal} | Confidence: {confidence:.0%}")
        logger.info(f"   Support: {support_levels}")
        logger.info(f"   Resistance: {resistance_levels}")
        
        return {
            "symbol": symbol,
            "current_price": round(last_close, 2),
            "previous_close": round(prev_close, 2),
            "price_change_percent": round(price_change_percent, 2),
            "day_high": round(day_high, 2),
            "day_low": round(day_low, 2),
            "support": support_levels,
            "resistance": resistance_levels,
            "pivot_point": sr_analysis.get('pivot_point', round(last_close, 2)),
            "signal": signal,
            "confidence": round(confidence, 2),
            "level_strength": level_strength,
            "breakout_probability": breakout_prob,
            "volume_surge": abs(price_change_percent) > 3,
            "timeframe": "1d"
        }

    except Exception as e:
        logger.error(f"❌ Error analyzing {symbol}: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/chat")
async def chat_with_ai(request: ChatRequest):
    """
    AI Chat endpoint - answers user questions about stock analysis
    """
    try:
        logger.info(f"💬 Chat request: {request.message[:50]}...")

        # Get AI response
        ai_response = await get_ai_response(request.message, request.stock_data)

        logger.info(f"✅ AI response generated successfully")

        return {
            "response": ai_response,
            "symbol": request.stock_data.get("symbol", "Unknown")
        }

    except Exception as e:
        logger.error(f"❌ Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/fundamentals")
def get_fundamentals(symbol: str):
    """
    Get fundamental analysis data for a stock
    """
    try:
        logger.info(f"📈 Fetching fundamentals for {symbol}...")
        
        # Fetch fundamental data
        fundamentals = fetch_fundamentals(symbol)
        
        # Get peer comparison
        peers = get_peer_comparison(symbol)
        
        # Combine data
        result = {
            **fundamentals,
            "peers": peers["peers"],
            "peer_count": peers["peer_count"]
        }
        
        logger.info(f"✅ Fundamentals fetched for {symbol}")
        return result
        
    except Exception as e:
        logger.error(f"❌ Error fetching fundamentals for {symbol}: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/")
def root():
    return {"message": "✅ NSE StockAI API running successfully 🚀"}
