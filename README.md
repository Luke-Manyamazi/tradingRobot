# tradingRobot

An AI-assisted forex/crypto trading dashboard built with Streamlit. It pulls live market data, computes technical indicators, asks Google's Gemini model for a trading recommendation, and can simulate (or, if configured, execute) trades against a MetaTrader 5 (MT5) account.

## What it does

- **Dashboard UI** (`app.py`): a Streamlit app where you pick a currency pair/asset, lot size, and trading mode (Buy Only / Sell Only / Both), then start or stop an automated trading loop. Shows live candlestick/line/OHLC charts, account summary, current positions, trade history, and a cumulative P&L chart.
- **Market data** (`market_data.py`): fetches real-time and historical prices via `yfinance` for 10 forex pairs (EUR/USD, GBP/USD, USD/JPY, USD/CHF, AUD/USD, USD/CAD, NZD/USD, EUR/GBP, EUR/JPY, GBP/JPY), Bitcoin (BTC-USD), Gold (GC=F), and the US30 index (^DJI). Computes SMA(20/50), EMA(12/26), MACD, RSI, and Bollinger Bands.
- **AI analysis** (`ai_analyzer.py`): sends multi-timeframe (1h/4h/1d) indicator data to Google Gemini (`gemini-2.5-pro`) via the `google-genai` SDK, and gets back a structured recommendation (action, confidence, risk level, entry/stop-loss/take-profit, reasoning, sentiment). Trades are only acted on above a confidence threshold (~0.6-0.7), and low-confidence or mixed signals are forced to `HOLD`.
- **Trading engine** (`trading_engine.py`): runs the analysis loop on a background thread (30s interval), opens/manages/closes simulated positions based on the AI's recommended stop-loss/take-profit levels, enforces max open positions and max trades per session, and caps exposure at 50% of account balance. This is the piece that actually decides when to buy/sell/hold.
- **MT5 connector** (`mt5_connector.py`): wraps the `MetaTrader5` Python package for live account login, order placement, position/history queries. The `MetaTrader5` package only works on Windows, so on Linux/Replit the app falls back to simulation mode (real market data, no real orders) and reports "MetaTrader5 library not available" in the UI.

By default (e.g. on Linux/Replit) everything runs in **simulation mode**: a virtual $10,000 balance, no real orders placed, no real broker connection. Live trading only happens if you connect a real MT5 account from a Windows environment where the `MetaTrader5` package is installed.

## Tech stack

- Python 3.11+
- Streamlit (UI)
- yfinance (market data)
- pandas / numpy (indicators)
- plotly (charts)
- google-genai (Gemini API client)
- MetaTrader5 (optional, Windows-only, for live trading)

Dependencies are declared in `pyproject.toml` / `uv.lock` (uses [uv](https://github.com/astral-sh/uv) for dependency management).

## Setup

1. Install dependencies:
   ```
   uv sync
   ```
   or with pip:
   ```
   pip install streamlit pandas numpy plotly requests yfinance google-genai
   ```
2. Set the required environment variable for AI analysis:
   ```
   GEMINI_API_KEY=your_key_here
   ```
   Never commit your actual key — set it as an environment variable or secret in your deployment platform.
3. (Optional, Windows only, for live trading) Install the `MetaTrader5` package and have a running MT5 terminal. You'll enter your MT5 login, password, and server from within the app's UI to connect — these are not stored in the repo.

## Run

```
streamlit run app.py --server.port=5000 --server.address=0.0.0.0
```

Then open the app in your browser (default port 5000, configured in `.streamlit/config.toml`).

## Disclaimer

This project is for educational/experimental purposes. It defaults to a simulated account and does not place real trades unless you explicitly connect a live MT5 account. Trading forex/crypto carries real financial risk — use at your own risk.
