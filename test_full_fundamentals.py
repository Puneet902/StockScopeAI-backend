import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fundamentals_fetch import fetch_fundamentals
import json

symbol = "RELIANCE"
print(f"Testing full fundamentals fetch for {symbol}...\n")

try:
    data = fetch_fundamentals(symbol)
    
    print("✅ Successfully fetched fundamentals!")
    print(f"\nCurrent Price: ₹{data.get('current_price')}")
    print(f"Company: {data.get('company_name')}")
    print(f"Sector: {data.get('sector')}")
    print(f"52W High: ₹{data.get('week_52_high')}")
    print(f"52W Low: ₹{data.get('week_52_low')}")
    print(f"P/E Ratio: {data.get('pe_ratio')}")
    print(f"Market Cap: ₹{data.get('market_cap')}")
    
    print("\n📊 Full data:")
    print(json.dumps(data, indent=2))
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
