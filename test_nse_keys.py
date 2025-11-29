from nsepython import *
import json

symbol = "RELIANCE"
print(f"Fetching data for {symbol}...\n")

quote_data = nse_eq(symbol)

print("Top level keys:")
print(list(quote_data.keys()))

print("\n'info' keys:")
if 'info' in quote_data:
    print(list(quote_data['info'].keys()))

print("\n'metadata' keys:")
if 'metadata' in quote_data:
    print(list(quote_data['metadata'].keys()))

print("\n'priceInfo' keys:")
if 'priceInfo' in quote_data:
    print(list(quote_data['priceInfo'].keys()))
    print("\nPrice Info values:")
    print(json.dumps(quote_data['priceInfo'], indent=2))

print("\n'preOpenMarket' keys:")
if 'preOpenMarket' in quote_data:
    print(list(quote_data['preOpenMarket'].keys()))
