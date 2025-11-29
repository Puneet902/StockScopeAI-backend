import os
import logging
from typing import Dict, Any
import google.generativeai as genai
from dotenv import load_dotenv
import pathlib

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

env_path = pathlib.Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

GOOGLE_API_KEY = "AIzaSyDcu98_HJ7BnV8KXArjry42VThDzLCGYN8"
if GOOGLE_API_KEY:
    genai.configure(api_key=GOOGLE_API_KEY)
    logger.info("✅ Google Gemini API configured successfully")
else:
    logger.error("⚠️ GOOGLE_API_KEY not found in environment variables")

def format_levels(levels):
    if isinstance(levels, list) and levels:
        return ", ".join([f"₹{level:.2f}" for level in levels])
    elif isinstance(levels, (int, float)):
        return f"₹{levels:.2f}"
    return "None detected"

def create_stock_context(stock_data: Dict[str, Any]) -> str:
    symbol = stock_data.get("symbol", "Unknown")
    current_price = stock_data.get("current_price", 0)
    price_change = stock_data.get("price_change_percent", 0)
    signal = stock_data.get("signal", "neutral")
    confidence = stock_data.get("confidence", 0)
    support_str = format_levels(stock_data.get("support", []))
    resistance_str = format_levels(stock_data.get("resistance", []))
    return f"""
Stock Analysis Context:
- Symbol: {symbol}
- Current Price: ₹{current_price}
- Price Change: {price_change:+.2f}%
- Signal: {signal}
- Confidence: {confidence:.0%}
- Support Levels: {support_str}
- Resistance Levels: {resistance_str}
- Breakout Probability: {stock_data.get("breakout_probability", 0):.0%}
- Volume Surge: {'Yes' if stock_data.get('volume_surge') else 'No'}
"""

async def get_ai_response(user_message: str, stock_data: Dict[str, Any]) -> str:
    try:
        if not GOOGLE_API_KEY:
            return "⚠️ Missing GOOGLE_API_KEY in environment variables."

        context = create_stock_context(stock_data)
        model_names = ["gemini-1.5-flash", "gemini-1.5-pro"]

        for model_name in model_names:
            try:
                model = genai.GenerativeModel(model_name)
                logger.info(f"✅ Using model: {model_name}")
                response = model.generate_content(
                    f"""You are a professional stock analyst AI.
                    {context}
                    User Question: {user_message}
                    Provide short, clear, and actionable insights (2–3 sentences)."""
                )
                if hasattr(response, "text") and response.text:
                    return response.text.strip()
            except Exception as e:
                logger.warning(f"⚠️ Model {model_name} unavailable: {e}")
                continue

        return "❌ The selected AI model is unavailable or not enabled for your key."

    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        if "API key" in str(e) or "authentication" in str(e).lower():
            return "🔑 Authentication error. Please check your API key."
        elif "quota" in str(e) or "rate limit" in str(e).lower():
            return "🚫 API quota exceeded. Try again later."
        else:
            return f"⚠️ Unexpected error: {e}"

def get_welcome_message(symbol: str) -> str:
    return f"I've analyzed {symbol}. You can now ask about support, resistance, breakout chances, or trading suggestions!"
