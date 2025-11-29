import yfinance as yf
from nsepython import *
import json

# Test RELIANCE
symbol = "RELIANCE"
print(f"\n{'='*60}")
print(f"Testing {symbol}")
print(f"{'='*60}\n")

# Test NSE
print("1. NSE Data (nsepython):")
try:
    nse_data = nse_eq(symbol)
    if nse_data:
        price_info = nse_data.get('priceInfo', {})
        metadata = nse_data.get('metadata', {})
        print(f"   Current Price: {price_info.get('lastPrice')}")
        print(f"   Previous Close: {price_info.get('previousClose')}")
        print(f"   P/E Ratio: {metadata.get('pdSymbolPe')}")
        print(f"   52W High: {price_info.get('weekHighLow', {}).get('max')}")
        print(f"   52W Low: {price_info.get('weekHighLow', {}).get('min')}")
except Exception as e:
    print(f"   Error: {e}")

# Test yfinance
print("\n2. yfinance Data:")
try:
    ticker = yf.Ticker(f"{symbol}.NS")
    info = ticker.info
    print(f"   Total fields: {len(info)}")
    print(f"   Current Price: {info.get('currentPrice', info.get('regularMarketPrice'))}")
    print(f"   P/E Ratio: {info.get('trailingPE')}")
    print(f"   Forward P/E: {info.get('forwardPE')}")
    print(f"   ROE: {info.get('returnOnEquity')}")
    print(f"   Profit Margin: {info.get('profitMargins')}")
    print(f"   Operating Margin: {info.get('operatingMargins')}")
    print(f"   Revenue: {info.get('totalRevenue')}")
    print(f"   Revenue Growth: {info.get('revenueGrowth')}")
    print(f"   Market Cap: {info.get('marketCap')}")
    print(f"   Book Value: {info.get('bookValue')}")
    print(f"   EPS: {info.get('trailingEps')}")
    print(f"   Debt/Equity: {info.get('debtToEquity')}")
    
    # Print all available keys
    print(f"\n   Available keys ({len(info)}):")
    for key in sorted(info.keys())[:20]:  # Show first 20 keys
        print(f"      - {key}: {info[key]}")
        
except Exception as e:
    print(f"   Error: {e}")

print(f"\n{'='*60}\n")
