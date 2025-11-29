import yfinance as yf

# Test fetching data for RELIANCE
symbol = "RELIANCE.NS"
print(f"Testing {symbol}...")

try:
    stock = yf.Ticker(symbol)
    info = stock.info
    
    print("\n✅ Successfully fetched data!")
    print(f"Company Name: {info.get('longName', 'N/A')}")
    print(f"Current Price: {info.get('currentPrice', 'N/A')}")
    print(f"Market Cap: {info.get('marketCap', 'N/A')}")
    print(f"P/E Ratio: {info.get('trailingPE', 'N/A')}")
    print(f"Sector: {info.get('sector', 'N/A')}")
    print(f"52 Week High: {info.get('fiftyTwoWeekHigh', 'N/A')}")
    print(f"52 Week Low: {info.get('fiftyTwoWeekLow', 'N/A')}")
    
    print("\n📊 All available keys:")
    print(list(info.keys())[:20])  # Show first 20 keys
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
