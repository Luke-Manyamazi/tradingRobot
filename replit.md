# MT5 AI Trading Robot

## Overview

This is a comprehensive AI-powered forex trading robot designed for MetaTrader 5 (MT5) integration. The system features a modern Streamlit web interface with AI market analysis, automated trading logic, and comprehensive position monitoring. Due to Linux environment limitations with the MetaTrader5 Python library, the current implementation provides a high-fidelity simulation using real market data that can be easily adapted for production MT5 use.

## User Preferences

Preferred communication style: Simple, everyday language.

## Key Features

### Trading Interface
- **Currency Pair Selection**: Dropdown with 10 major forex pairs (EUR/USD, GBP/USD, USD/JPY, etc.)
- **Lot Size Configuration**: Adjustable from 0.01 to 10.0 lots
- **Trading Mode Options**: Buy Only, Sell Only, or Both directions
- **Start/Stop Controls**: Easy toggle between active and inactive trading states

### AI-Powered Analysis
- **OpenAI GPT-5 Integration**: Advanced market analysis using the latest AI model
- **Multi-timeframe Analysis**: 1-hour, 4-hour, and daily chart evaluation
- **Technical Indicators**: RSI, MACD, Bollinger Bands, Moving Averages
- **Confidence Scoring**: AI provides confidence levels for trading recommendations
- **Risk Assessment**: Automatic risk level evaluation (LOW/MEDIUM/HIGH)

### Automated Trading Logic
- **Signal-based Execution**: Trades executed only with high AI confidence (>70%)
- **Position Management**: Automatic stop-loss and take-profit handling
- **Risk Controls**: Maximum 50% account balance exposure protection
- **Threading Architecture**: Non-blocking trading operations with 30-second analysis cycles

### Monitoring & Analytics
- **Real-time Account Summary**: Balance, equity, unrealized P&L tracking
- **Position Dashboard**: Live monitoring of open positions and performance
- **Trade History**: Comprehensive log of all trading activity
- **Performance Charts**: Cumulative P&L visualization over time
- **Market Charts**: Live candlestick charts with technical indicators

## System Architecture

### Component Structure
- **`app.py`**: Main Streamlit application with user interface and dashboard
- **`market_data.py`**: Real-time forex data fetching and technical analysis
- **`ai_analyzer.py`**: OpenAI integration for market analysis and trading signals
- **`trading_engine.py`**: Automated trading logic and position management

### Data Flow
1. **Market Data Acquisition**: Real-time price feeds via Yahoo Finance API
2. **Technical Analysis**: Calculation of multiple technical indicators
3. **AI Analysis**: GPT-5 processes market data and generates trading signals
4. **Trade Execution**: Automated position opening/closing based on AI recommendations
5. **Performance Tracking**: Real-time monitoring and historical analysis

### Risk Management
- **Confidence Gating**: Only high-confidence trades (>70%) are executed
- **Position Sizing**: Automatic lot size validation against account balance
- **Stop Loss/Take Profit**: AI-calculated risk management levels
- **Exposure Limits**: Maximum 50% account balance risk protection

## Technical Implementation

### Market Data Engine
- **Real-time Feeds**: 30-second cached updates from Yahoo Finance
- **Technical Indicators**: SMA, EMA, RSI, MACD, Bollinger Bands
- **Multi-timeframe Support**: 1h, 4h, 1d chart analysis
- **Volatility Calculation**: Dynamic market condition assessment

### AI Analysis System
- **Model**: OpenAI GPT-5 (latest available model)
- **Response Format**: Structured JSON with trading recommendations
- **Analysis Depth**: Technical signals, sentiment, risk assessment
- **Decision Framework**: BUY/SELL/HOLD with confidence scoring

### Trading Engine
- **Threading**: Background trading loop for continuous operation
- **Position Tracking**: Real-time unrealized P&L calculation
- **Trade History**: Comprehensive logging of all trading activity
- **Account Management**: Balance and equity tracking

## Deployment Notes

### Current Implementation
The system currently operates in simulation mode using real market data from Yahoo Finance. This provides:
- Full functionality testing and validation
- Risk-free strategy development and backtesting
- Complete UI and workflow verification

### Production MT5 Integration
For live trading with MT5, the following adaptations are needed:
1. **MetaTrader5 Library**: Install on Windows environment or use mt5linux bridge
2. **Broker Connection**: Replace simulated account with live MT5 login
3. **Order Execution**: Switch from simulated to actual trade placement
4. **Position Sync**: Replace internal tracking with MT5 position queries

### Environment Requirements
- **Python 3.11+**: Core runtime environment
- **OpenAI API Key**: Required for AI market analysis
- **Network Access**: For real-time market data feeds
- **Port 5000**: Streamlit web interface access

## Security & Compliance

### API Key Management
- Secure environment variable storage for OpenAI credentials
- No hardcoded secrets in source code
- Automatic key validation and error handling

### Trading Safety
- Simulation mode prevents accidental live trading
- Clear disclaimers about educational/testing purposes
- Built-in risk management and exposure controls

This implementation provides a complete foundation for MT5 trading robot development with professional-grade AI analysis, comprehensive monitoring, and robust risk management systems.