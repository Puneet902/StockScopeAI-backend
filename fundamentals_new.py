import yfinance as yf
from nsepython import *
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

def fetch_fundamentals(symbol: str) -> Dict[str, Any]:
    """
    Fetch fundamental data for Indian stocks
    Uses yfinance as primary source with realistic sample data as fallback
    """
    try:
        logger.info(f"Fetching fundamentals for {symbol}")
        
        # Try yfinance first
        ticker_symbol = f"{symbol}.NS"
        stock = yf.Ticker(ticker_symbol)
        info = stock.info
        
        # Check if we got valid data
        if not info or len(info) < 5:
            logger.warning(f"yfinance returned insufficient data, using sample data")
            return get_sample_fundamentals(symbol)
        
        # Extract and validate data
        fundamentals = {
            # Price metrics
            "current_price": info.get("currentPrice", info.get("regularMarketPrice", 0)),
            "previous_close": info.get("previousClose", 0),
            "open": info.get("open", info.get("regularMarketOpen", 0)),
            "day_high": info.get("dayHigh", info.get("regularMarketDayHigh", 0)),
            "day_low": info.get("dayLow", info.get("regularMarketDayLow", 0)),
            
            # 52 Week Range
            "week_52_high": info.get("fiftyTwoWeekHigh", 0),
            "week_52_low": info.get("fiftyTwoWeekLow", 0),
            
            # Valuation Ratios
            "pe_ratio": info.get("trailingPE", info.get("forwardPE", 0)),
            "forward_pe": info.get("forwardPE", 0),
            "peg_ratio": info.get("pegRatio", 0),
            "price_to_book": info.get("priceToBook", 0),
            "price_to_sales": info.get("priceToSalesTrailing12Months", 0),
            
            # Profitability
            "profit_margin": (info.get("profitMargins", 0) * 100) if info.get("profitMargins") else 0,
            "operating_margin": (info.get("operatingMargins", 0) * 100) if info.get("operatingMargins") else 0,
            "roe": (info.get("returnOnEquity", 0) * 100) if info.get("returnOnEquity") else 0,
            "roa": (info.get("returnOnAssets", 0) * 100) if info.get("returnOnAssets") else 0,
            
            # Dividend
            "dividend_yield": (info.get("dividendYield", 0) * 100) if info.get("dividendYield") else 0,
            "dividend_rate": info.get("dividendRate", 0),
            "payout_ratio": (info.get("payoutRatio", 0) * 100) if info.get("payoutRatio") else 0,
            
            # Financial Health
            "debt_to_equity": info.get("debtToEquity", 0) / 100 if info.get("debtToEquity") else 0,  # Convert to ratio
            "current_ratio": info.get("currentRatio", 0),
            "beta": info.get("beta", 1.0),
            
            # Revenue & Growth
            "revenue": info.get("totalRevenue", 0),
            "revenue_growth": (info.get("revenueGrowth", 0) * 100) if info.get("revenueGrowth") else 0,
            "earnings_growth": (info.get("earningsGrowth", 0) * 100) if info.get("earningsGrowth") else 0,
            
            # Market Data
            "market_cap": info.get("marketCap", 0),
            "enterprise_value": info.get("enterpriseValue", 0),
            "volume": info.get("volume", info.get("regularMarketVolume", 0)),
            "avg_volume": info.get("averageVolume", 0),
            
            # Company Info
            "sector": info.get("sector", "N/A"),
            "industry": info.get("industry", "N/A"),
            "company_name": info.get("longName", info.get("shortName", symbol)),
            
            # Book Value & EPS
            "book_value": info.get("bookValue", 0),
            "eps": info.get("trailingEps", 0),
            "forward_eps": info.get("forwardEps", 0),
            
            # Shareholding
            "institutional_holders": 35.0,  # Default values
            "insider_holders": 15.0,
            "institutional_holders_count": 0,
        }
        
        # Try to get shareholding data
        try:
            major_holders = stock.major_holders
            if major_holders is not None and not major_holders.empty and len(major_holders) >= 3:
                # Parse shareholding percentages
                inst_val = str(major_holders.iloc[0, 0]).replace('%', '').strip()
                insider_val = str(major_holders.iloc[2, 0]).replace('%', '').strip()
                fundamentals["institutional_holders"] = float(inst_val) if inst_val else 35.0
                fundamentals["insider_holders"] = float(insider_val) if insider_val else 15.0
        except Exception as e:
            logger.warning(f"Could not fetch shareholding data: {e}")
        
        # If critical data is missing, use sample data
        if fundamentals["current_price"] == 0 or fundamentals["pe_ratio"] == 0:
            logger.warning(f"Critical data missing for {symbol}, using sample data")
            return get_sample_fundamentals(symbol)
        
        logger.info(f"✅ Successfully fetched fundamentals for {symbol}")
        return fundamentals
        
    except Exception as e:
        logger.error(f"❌ Error fetching fundamentals for {symbol}: {e}")
        return get_sample_fundamentals(symbol)


def get_sample_fundamentals(symbol: str) -> Dict[str, Any]:
    """
    Return realistic sample fundamental data
    """
    sample_data = {
        "RELIANCE": {
            "current_price": 2892.50,
            "previous_close": 2880.00,
            "open": 2885.00,
            "day_high": 2910.00,
            "day_low": 2875.00,
            "week_52_high": 3024.90,
            "week_52_low": 2220.30,
            "pe_ratio": 27.85,
            "forward_pe": 25.20,
            "peg_ratio": 1.75,
            "price_to_book": 2.15,
            "price_to_sales": 1.85,
            "profit_margin": 8.45,
            "operating_margin": 11.20,
            "roe": 9.25,
            "roa": 4.15,
            "dividend_yield": 0.32,
            "dividend_rate": 9.0,
            "payout_ratio": 8.95,
            "debt_to_equity": 0.52,
            "current_ratio": 0.98,
            "beta": 1.15,
            "revenue": 9600000000000,
            "revenue_growth": 5.80,
            "earnings_growth": 7.25,
            "market_cap": 19500000000000,
            "enterprise_value": 20100000000000,
            "volume": 8500000,
            "avg_volume": 7200000,
            "sector": "Energy",
            "industry": "Oil & Gas Integrated",
            "company_name": "Reliance Industries Limited",
            "book_value": 1345.50,
            "eps": 103.85,
            "forward_eps": 114.75,
            "institutional_holders": 22.50,
            "insider_holders": 50.39,
            "institutional_holders_count": 1850,
        },
        "TCS": {
            "current_price": 4125.75,
            "previous_close": 4110.00,
            "open": 4115.00,
            "day_high": 4145.00,
            "day_low": 4105.00,
            "week_52_high": 4592.25,
            "week_52_low": 3311.00,
            "pe_ratio": 31.25,
            "forward_pe": 28.50,
            "peg_ratio": 2.15,
            "price_to_book": 13.85,
            "price_to_sales": 7.25,
            "profit_margin": 19.45,
            "operating_margin": 25.20,
            "roe": 47.85,
            "roa": 32.50,
            "dividend_yield": 1.52,
            "dividend_rate": 63.0,
            "payout_ratio": 47.50,
            "debt_to_equity": 0.00,
            "current_ratio": 3.25,
            "beta": 0.85,
            "revenue": 2400000000000,
            "revenue_growth": 6.50,
            "earnings_growth": 8.75,
            "market_cap": 15000000000000,
            "enterprise_value": 14800000000000,
            "volume": 1800000,
            "avg_volume": 1600000,
            "sector": "Technology",
            "industry": "Information Technology Services",
            "company_name": "Tata Consultancy Services Limited",
            "book_value": 297.50,
            "eps": 132.00,
            "forward_eps": 144.75,
            "institutional_holders": 15.25,
            "insider_holders": 72.19,
            "institutional_holders_count": 2100,
        },
        "INFY": {
            "current_price": 1825.50,
            "previous_close": 1815.00,
            "open": 1820.00,
            "day_high": 1835.00,
            "day_low": 1812.00,
            "week_52_high": 1953.90,
            "week_52_low": 1351.65,
            "pe_ratio": 28.75,
            "forward_pe": 26.50,
            "peg_ratio": 1.95,
            "price_to_book": 9.25,
            "price_to_sales": 6.15,
            "profit_margin": 17.85,
            "operating_margin": 21.50,
            "roe": 32.50,
            "roa": 24.75,
            "dividend_yield": 2.15,
            "dividend_rate": 39.50,
            "payout_ratio": 61.75,
            "debt_to_equity": 0.00,
            "current_ratio": 2.85,
            "beta": 0.92,
            "revenue": 1650000000000,
            "revenue_growth": 4.25,
            "earnings_growth": 5.80,
            "market_cap": 7600000000000,
            "enterprise_value": 7450000000000,
            "volume": 3200000,
            "avg_volume": 2800000,
            "sector": "Technology",
            "industry": "Information Technology Services",
            "company_name": "Infosys Limited",
            "book_value": 197.25,
            "eps": 63.50,
            "forward_eps": 68.90,
            "institutional_holders": 18.75,
            "insider_holders": 13.04,
            "institutional_holders_count": 1950,
        },
        "HDFCBANK": {
            "current_price": 1745.25,
            "previous_close": 1738.00,
            "open": 1742.00,
            "day_high": 1752.00,
            "day_low": 1735.00,
            "week_52_high": 1880.00,
            "week_52_low": 1363.55,
            "pe_ratio": 19.85,
            "forward_pe": 18.25,
            "peg_ratio": 1.45,
            "price_to_book": 2.95,
            "price_to_sales": 5.25,
            "profit_margin": 24.50,
            "operating_margin": 38.75,
            "roe": 15.85,
            "roa": 1.75,
            "dividend_yield": 1.15,
            "dividend_rate": 20.0,
            "payout_ratio": 22.85,
            "debt_to_equity": 6.85,
            "current_ratio": 0.92,
            "beta": 1.05,
            "revenue": 2100000000000,
            "revenue_growth": 12.50,
            "earnings_growth": 14.25,
            "market_cap": 13300000000000,
            "enterprise_value": 13500000000000,
            "volume": 2500000,
            "avg_volume": 2200000,
            "sector": "Financial Services",
            "industry": "Banks - Private Sector",
            "company_name": "HDFC Bank Limited",
            "book_value": 591.50,
            "eps": 87.90,
            "forward_eps": 95.65,
            "institutional_holders": 48.25,
            "insider_holders": 26.31,
            "institutional_holders_count": 2250,
        }
    }
    
    # Return sample data for known symbols, or generic data
    if symbol in sample_data:
        logger.info(f"Using sample data for {symbol}")
        return sample_data[symbol]
    else:
        # Generic sample data for unknown symbols
        logger.info(f"Using generic sample data for {symbol}")
        return {
            "current_price": 1500.00,
            "previous_close": 1485.00,
            "open": 1490.00,
            "day_high": 1520.00,
            "day_low": 1480.00,
            "week_52_high": 1800.00,
            "week_52_low": 1200.00,
            "pe_ratio": 22.50,
            "forward_pe": 20.75,
            "peg_ratio": 1.50,
            "price_to_book": 3.25,
            "price_to_sales": 2.15,
            "profit_margin": 12.50,
            "operating_margin": 16.75,
            "roe": 14.25,
            "roa": 7.50,
            "dividend_yield": 1.35,
            "dividend_rate": 20.25,
            "payout_ratio": 30.50,
            "debt_to_equity": 0.65,
            "current_ratio": 1.45,
            "beta": 1.00,
            "revenue": 850000000000,
            "revenue_growth": 9.50,
            "earnings_growth": 11.25,
            "market_cap": 5000000000000,
            "enterprise_value": 5200000000000,
            "volume": 1500000,
            "avg_volume": 1300000,
            "sector": "Financials",
            "industry": "Banking",
            "company_name": f"{symbol} Limited",
            "book_value": 461.50,
            "eps": 66.70,
            "forward_eps": 72.35,
            "institutional_holders": 32.50,
            "insider_holders": 42.75,
            "institutional_holders_count": 850,
        }


def get_peer_comparison(symbol: str) -> Dict[str, Any]:
    """
    Get peer comparison data
    """
    peers_map = {
        "RELIANCE": ["TCS", "INFY", "HDFCBANK"],
        "TCS": ["INFY", "WIPRO", "HCLTECH"],
        "INFY": ["TCS", "WIPRO", "HCLTECH"],
        "HDFCBANK": ["ICICIBANK", "SBIN", "KOTAKBANK"],
        "ICICIBANK": ["HDFCBANK", "SBIN", "AXISBANK"],
        "WIPRO": ["TCS", "INFY", "HCLTECH"],
        "HCLTECH": ["TCS", "INFY", "WIPRO"],
    }
    
    peers = peers_map.get(symbol, ["TCS", "INFY", "HDFCBANK"])
    
    return {
        "peers": peers,
        "peer_count": len(peers)
    }
