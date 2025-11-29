from nsepython import *
import json

# Test NSE API
symbol = "RELIANCE"
print(f"Testing NSE API for {symbol}...")

# Try different function names
try:
    print("\n1. Trying nse_quote()...")
    quote_data = nse_quote(symbol)
    print("✅ Success with nse_quote()!")
    print(json.dumps(quote_data, indent=2)[:500])
except Exception as e:
    print(f"❌ nse_quote failed: {e}")

try:
    print("\n2. Trying nse_eq()...")
    eq_data = nse_eq(symbol)
    print("✅ Success with nse_eq()!")
    print(json.dumps(eq_data, indent=2)[:500])
except Exception as e:
    print(f"❌ nse_eq failed: {e}")

try:
    print("\n3. Trying equity_quote_page()...")
    page_data = equity_quote_page(symbol)
    print("✅ Success with equity_quote_page()!")
    print(str(page_data)[:500])
except Exception as e:
    print(f"❌ equity_quote_page failed: {e}")
