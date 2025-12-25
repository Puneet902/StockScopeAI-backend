from nsepython import *
import pandas as pd
import logging

logger = logging.getLogger(__name__)

def fetch_nse_data(symbol: str):
    try:
        logger.info(f"📊 Fetching NSE data for {symbol}...")
        
        # Fetch quote data using nsepython
        quote = nse_quote(symbol)
        
        if not quote or 'priceInfo' not in quote:
            raise ValueError(f"⚠️ No data found for symbol {symbol}")
        
        price_info = quote['priceInfo']
        
        # Extract price data
        last_price = float(price_info.get("lastPrice", 0))
        day_high = float(price_info.get("intraDayHighLow", {}).get("max", 0))
        day_low = float(price_info.get("intraDayHighLow", {}).get("min", 0))
        prev_close = float(price_info.get("previousClose", last_price))
        
        # Fallback: if dayHigh/dayLow are 0 or missing, estimate from current price
        if day_high == 0 or day_high < last_price:
            day_high = last_price * 1.02  # Assume 2% above current as high
            logger.warning(f"⚠️ dayHigh missing for {symbol}, using estimated value: {day_high}")
        
        if day_low == 0 or day_low > last_price:
            day_low = last_price * 0.98  # Assume 2% below current as low
            logger.warning(f"⚠️ dayLow missing for {symbol}, using estimated value: {day_low}")

        df = pd.DataFrame([{
            "symbol": symbol,
            "lastPrice": last_price,
            "dayHigh": day_high,
            "dayLow": day_low,
            "previousClose": prev_close
        }])

        logger.info(f"✅ Successfully fetched data for {symbol}: ₹{last_price} (High: ₹{day_high}, Low: ₹{day_low})")
        return df

    except Exception as e:
        logger.error(f"❌ Error fetching NSE data for {symbol}: {e}")
        raise ValueError(f"Error fetching NSE data for {symbol}: {e}")
