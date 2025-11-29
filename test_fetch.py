from fundamentals_fetch import fetch_fundamentals
import json

print("\nTesting RELIANCE fundamentals fetch...\n")
data = fetch_fundamentals('RELIANCE')

# Print key metrics
print("Key Metrics:")
print(f"  Current Price: ₹{data.get('current_price', 0):.2f}")
print(f"  Previous Close: ₹{data.get('previous_close', 0):.2f}")
print(f"  P/E Ratio: {data.get('pe_ratio', 0):.2f}")
print(f"  ROE: {data.get('roe', 0):.2f}%")
print(f"  Profit Margin: {data.get('profit_margin', 0):.2f}%")
print(f"  Operating Margin: {data.get('operating_margin', 0):.2f}%")
print(f"  Revenue: ₹{data.get('revenue', 0)/10000000:.2f} Cr")
print(f"  Revenue Growth: {data.get('revenue_growth', 0):.2f}%")
print(f"  Company: {data.get('company_name', 'N/A')}")
print(f"  Sector: {data.get('sector', 'N/A')}")
print(f"  52W High: ₹{data.get('week_52_high', 0):.2f}")
print(f"  52W Low: ₹{data.get('week_52_low', 0):.2f}")
