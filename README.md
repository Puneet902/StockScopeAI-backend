<div align="center">

![StockScopeAI Backend Banner](.github-banner.png)

# StockScopeAI Backend 🚀

**AI-Driven Stock Analysis API with Machine Learning**

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Latest-009688?logo=fastapi&logoColor=white)
![ML](https://img.shields.io/badge/Machine_Learning-Enabled-FF6F00?logo=tensorflow&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Status](https://img.shields.io/badge/Status-Active-success)

</div>

---


A powerful AI-driven stock analysis backend API built with FastAPI, providing real-time NSE stock data analysis, technical indicators, support/resistance levels, and AI-powered chat assistance.

## 🌟 Features

- **Real-time NSE Stock Data**: Fetch live stock data from the National Stock Exchange (NSE) of India
- **ML-Based Technical Analysis**: Advanced machine learning algorithms for support and resistance level detection
- **Breakout Probability Analysis**: Predict potential breakouts using ML models
- **Fundamental Analysis**: Comprehensive fundamental data including ratios, peer comparison, and financial metrics
- **AI Chat Assistant**: Powered by Google Gemini AI for intelligent stock analysis conversations
- **CORS Enabled**: Ready for cross-origin requests from frontend applications

## 🛠️ Tech Stack

- **Framework**: FastAPI (Python web framework)
- **AI/ML**: 
  - Google Gemini API for AI chat
  - Custom ML algorithms for technical analysis
- **Data Processing**: Pandas, NumPy
- **API Communication**: Requests, Axios-like functionality
- **Stock Data Sources**: NSE India, Multiple financial APIs

## 📦 Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. **Clone the repository**
```bash
git clone https://github.com/Puneet902/StockScopeAI-backend.git
cd StockScopeAI-backend
```

2. **Create a virtual environment** (recommended)
```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**

Create a `.env` file in the root directory with the following keys:
```env
GOOGLE_API_KEY=your_google_gemini_api_key
UPSTOX_API_KEY=your_upstox_api_key (optional)
UPSTOX_API_SECRET=your_upstox_api_secret (optional)
ALPHAVANTAGE_API_KEY=your_alphavantage_key (optional)
FINNHUB_API_KEY=your_finnhub_key (optional)
TWELVE_API_KEY=your_twelve_data_key (optional)
```

> **Note**: Only `GOOGLE_API_KEY` is required for the AI chat feature. Other keys are optional for enhanced data sources.

5. **Run the server**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

## 🔌 API Endpoints

### 1. Health Check
```http
GET /
```
**Response**: 
```json
{
  "message": "✅ NSE StockAI API running successfully 🚀"
}
```

### 2. Stock Analysis
```http
GET /analyze?symbol=RELIANCE
```
**Parameters**:
- `symbol` (string): NSE stock symbol (e.g., RELIANCE, TCS, INFY)

**Response**:
```json
{
  "symbol": "RELIANCE",
  "current_price": 2456.80,
  "previous_close": 2443.50,
  "price_change_percent": 0.54,
  "day_high": 2465.20,
  "day_low": 2442.10,
  "support": [2442.10, 2430.50, 2418.20],
  "resistance": [2465.20, 2478.30, 2490.50],
  "pivot_point": 2456.80,
  "signal": "bullish_breakout",
  "confidence": 0.75,
  "level_strength": 0.82,
  "breakout_probability": 0.68,
  "volume_surge": false,
  "timeframe": "1d"
}
```

### 3. Fundamental Analysis
```http
GET /fundamentals?symbol=RELIANCE
```
**Parameters**:
- `symbol` (string): NSE stock symbol

**Response**: Comprehensive fundamental data including:
- Market Cap, P/E Ratio, ROE, ROCE
- Debt to Equity, Current Ratio
- Revenue, Profit, EPS
- Peer comparison data

### 4. AI Chat
```http
POST /chat
```
**Request Body**:
```json
{
  "message": "Should I buy RELIANCE stock?",
  "stock_data": {
    "symbol": "RELIANCE",
    "current_price": 2456.80,
    "signal": "bullish_breakout",
    "confidence": 0.75
  }
}
```

**Response**:
```json
{
  "response": "Based on the analysis...",
  "symbol": "RELIANCE"
}
```

## 🧠 How It Works

### 1. **Data Fetching** (`data_fetch.py`)
- Fetches real-time stock data from NSE India
- Processes historical price data, volume, and market depth

### 2. **ML-Based Support/Resistance** (`ml_support_resistance.py`)
- Uses machine learning algorithms to identify key price levels
- Calculates support and resistance zones with strength indicators
- Analyzes breakout probability based on price action and volume

### 3. **Fundamental Analysis** (`fundamentals_fetch.py`)
- Retrieves comprehensive fundamental metrics
- Performs peer comparison within the same sector
- Evaluates financial health ratios

### 4. **AI Chat Assistant** (`ai_chat.py`)
- Powered by Google Gemini Pro
- Provides context-aware stock analysis insights
- Answers questions based on current market data

### 5. **Technical Indicators** (`indicators.py`)
- Calculates various technical indicators (RSI, MACD, Moving Averages, etc.)
- Supports custom timeframes and parameters

## 📁 Project Structure

```
backend/
├── main.py                          # FastAPI application entry point
├── data_fetch.py                    # NSE data fetching logic
├── ml_support_resistance.py         # ML-based S/R detection
├── fundamentals_fetch.py            # Fundamental analysis
├── ai_chat.py                       # Google Gemini AI integration
├── indicators.py                    # Technical indicators
├── model.py                         # ML model definitions
├── support_resistance.py            # Traditional S/R calculations
├── utils/                           # Utility functions
├── requirements.txt                 # Python dependencies
├── .env                             # Environment variables (not in repo)
└── README.md                        # This file
```

## 🔐 Security Notes

- Never commit your `.env` file to version control
- Keep your API keys secure
- Use environment variables for sensitive data
- The API is configured to accept all origins (`allow_origins=["*"]`) - modify this in production

## 🚀 Deployment

### Deploy on Render

1. Create a new Web Service on [Render](https://render.com)
2. Connect your GitHub repository
3. Set the following:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Add environment variables in the Render dashboard
5. Deploy!

### Deploy on Railway

1. Create a new project on [Railway](https://railway.app)
2. Connect your GitHub repository
3. Add environment variables
4. Railway will auto-detect and deploy your FastAPI app

### Deploy on AWS/GCP/Azure

Use Docker for containerized deployment:
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 📊 Sample Usage

```python
import requests

# Analyze a stock
response = requests.get("http://localhost:8000/analyze?symbol=TCS")
data = response.json()
print(f"Signal: {data['signal']}, Confidence: {data['confidence']}")

# Get fundamentals
fundamentals = requests.get("http://localhost:8000/fundamentals?symbol=TCS")
print(fundamentals.json())

# Chat with AI
chat_response = requests.post(
    "http://localhost:8000/chat",
    json={
        "message": "Is TCS a good buy?",
        "stock_data": data
    }
)
print(chat_response.json()["response"])
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License

This project is open source and available under the MIT License.

## 👨‍💻 Author

**Puneet** - [GitHub Profile](https://github.com/Puneet902)

## 🙏 Acknowledgments

- NSE India for stock data
- Google Gemini for AI capabilities
- FastAPI community for the excellent framework

---

**⭐ If you find this project useful, please consider giving it a star on GitHub!**
