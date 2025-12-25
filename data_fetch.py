from nsepython import *
import pandas as pd
import logging
import yfinance as yf

logger = logging.getLogger(__name__)

def fetch_nse_data(symbol: str):
    try:
        logger.info(f"📊 Fetching NSE data for {symbol}...")
        
        # Try method 1: nsepython nse_quote
        try:
            quote = nse_quote(symbol)
            logger.info(f"NSE quote response: {quote is not None}")
            
            if quote and 'priceInfo' in quote:
                price_info = quote['priceInfo']
                
                last_price = float(price_info.get("lastPrice", 0))
                day_high = float(price_info.get("intraDayHighLow", {}).get("max", 0))
                day_low = float(price_info.get("intraDayHighLow", {}).get("min", 0))
                prev_close = float(price_info.get("previousClose", last_price))
                
                logger.info(f"✅ nsepython succeeded: {last_price}")
                return create_dataframe(symbol, last_price, day_high, day_low, prev_close)
        except Exception as e:
            logger.warning(f"nsepython failed: {e}, trying fallback...")
        
        # Fallback method 2: yfinance with .NS suffix
        try:
            logger.info(f"Trying yfinance with {symbol}.NS...")
            ticker = yf.Ticker(f"{symbol}.NS")
            info = ticker.info
            hist = ticker.history(period="1d")
            
            if not hist.empty:
                last_price = float(hist['Close'].iloc[-1])
                day_high = float(hist['High'].iloc[-1])
                day_low = float(hist['Low'].iloc[-1])
                prev_close = float(info.get('previousClose', last_price))
                
                logger.info(f"✅ yfinance succeeded: {last_price}")
                return create_dataframe(symbol, last_price, day_high, day_low, prev_close)
        except Exception as e:
            logger.warning(f"yfinance fallback failed: {e}")
        
        # If all methods fail
        raise ValueError(f"Unable to fetch data for {symbol} from any source")

    except Exception as e:
        logger.error(f"❌ Error fetching NSE data for {symbol}: {e}")
        raise ValueError(f"Error fetching NSE data for {symbol}: {e}")

def create_dataframe(symbol, last_price, day_high, day_low, prev_close):
    """Helper function to create standardized dataframe"""
    # Validate and adjust high/low if needed
    if day_high == 0 or day_high < last_price:
        day_high = last_price * 1.02
        logger.warning(f"⚠️ dayHigh adjusted for {symbol}: {day_high}")
    
    if day_low == 0 or day_low > last_price:
        day_low = last_price * 0.98
        logger.warning(f"⚠️ dayLow adjusted for {symbol}: {day_low}")

    df = pd.DataFrame([{
        "symbol": symbol,
        "lastPrice": last_price,
        "dayHigh": day_high,
        "dayLow": day_low,
        "previousClose": prev_close
    }])

    logger.info(f"✅ Data prepared for {symbol}: ₹{last_price} (High: ₹{day_high}, Low: ₹{day_low})")
    return df
