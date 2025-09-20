import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time
import requests


class MarketDataProvider:
    """Handles real-time forex data fetching and processing"""
    
    def __init__(self):
        self.currency_pairs = {
            # Forex pairs
            'EUR/USD': 'EURUSD=X',
            'GBP/USD': 'GBPUSD=X', 
            'USD/JPY': 'USDJPY=X',
            'USD/CHF': 'USDCHF=X',
            'AUD/USD': 'AUDUSD=X',
            'USD/CAD': 'USDCAD=X',
            'NZD/USD': 'NZDUSD=X',
            'EUR/GBP': 'EURGBP=X',
            'EUR/JPY': 'EURJPY=X',
            'GBP/JPY': 'GBPJPY=X',
            # Cryptocurrencies
            'Bitcoin': 'BTC-USD',
            # Commodities
            'Gold': 'GC=F',
            # Indices
            'US30': '^DJI'
        }
        self.cache = {}
        self.last_update = {}
        
    def get_currency_pairs(self):
        """Return available currency pairs"""
        return list(self.currency_pairs.keys())
    
    def get_current_price(self, pair):
        """Get current price for a currency pair"""
        try:
            symbol = self.currency_pairs.get(pair)
            if not symbol:
                return None
                
            # Use cache if data is fresh (less than 30 seconds old)
            now = datetime.now()
            if pair in self.cache and pair in self.last_update:
                if (now - self.last_update[pair]).seconds < 30:
                    return self.cache[pair]
            
            ticker = yf.Ticker(symbol)
            data = ticker.history(period="1d", interval="1m")
            
            if not data.empty:
                current_price = float(data['Close'].iloc[-1])
                self.cache[pair] = current_price
                self.last_update[pair] = now
                return current_price
            return None
        except Exception as e:
            print(f"Error fetching price for {pair}: {e}")
            return None
    
    def get_historical_data(self, pair, period="1d", interval="5m"):
        """Get historical data for technical analysis"""
        try:
            symbol = self.currency_pairs.get(pair)
            if not symbol:
                return None
                
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=period, interval=interval)
            
            if not data.empty:
                return data
            return None
        except Exception as e:
            print(f"Error fetching historical data for {pair}: {e}")
            return None
    
    def calculate_technical_indicators(self, data):
        """Calculate technical indicators for market analysis"""
        if data is None or data.empty:
            return {}
        
        try:
            # Simple Moving Averages
            data['SMA_20'] = data['Close'].rolling(window=20).mean()
            data['SMA_50'] = data['Close'].rolling(window=50).mean()
            
            # Exponential Moving Average
            data['EMA_12'] = data['Close'].ewm(span=12).mean()
            data['EMA_26'] = data['Close'].ewm(span=26).mean()
            
            # MACD
            data['MACD'] = data['EMA_12'] - data['EMA_26']
            data['MACD_Signal'] = data['MACD'].ewm(span=9).mean()
            data['MACD_Histogram'] = data['MACD'] - data['MACD_Signal']
            
            # RSI
            delta = data['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            data['RSI'] = 100 - (100 / (1 + rs))
            
            # Bollinger Bands
            data['BB_Middle'] = data['Close'].rolling(window=20).mean()
            bb_std = data['Close'].rolling(window=20).std()
            data['BB_Upper'] = data['BB_Middle'] + (bb_std * 2)
            data['BB_Lower'] = data['BB_Middle'] - (bb_std * 2)
            
            # Price change and volatility
            data['Price_Change'] = data['Close'].pct_change()
            data['Volatility'] = data['Price_Change'].rolling(window=20).std()
            
            return {
                'current_price': float(data['Close'].iloc[-1]),
                'sma_20': float(data['SMA_20'].iloc[-1]) if not pd.isna(data['SMA_20'].iloc[-1]) else None,
                'sma_50': float(data['SMA_50'].iloc[-1]) if not pd.isna(data['SMA_50'].iloc[-1]) else None,
                'rsi': float(data['RSI'].iloc[-1]) if not pd.isna(data['RSI'].iloc[-1]) else None,
                'macd': float(data['MACD'].iloc[-1]) if not pd.isna(data['MACD'].iloc[-1]) else None,
                'macd_signal': float(data['MACD_Signal'].iloc[-1]) if not pd.isna(data['MACD_Signal'].iloc[-1]) else None,
                'bb_upper': float(data['BB_Upper'].iloc[-1]) if not pd.isna(data['BB_Upper'].iloc[-1]) else None,
                'bb_lower': float(data['BB_Lower'].iloc[-1]) if not pd.isna(data['BB_Lower'].iloc[-1]) else None,
                'volatility': float(data['Volatility'].iloc[-1]) if not pd.isna(data['Volatility'].iloc[-1]) else None,
                'volume': float(data['Volume'].iloc[-1]) if 'Volume' in data.columns else 0
            }
        except Exception as e:
            print(f"Error calculating technical indicators: {e}")
            return {}
    
    def get_market_analysis_data(self, pair):
        """Get comprehensive market data for AI analysis"""
        try:
            # Get multiple timeframes
            data_1h = self.get_historical_data(pair, period="5d", interval="1h")
            data_4h = self.get_historical_data(pair, period="30d", interval="4h") 
            data_1d = self.get_historical_data(pair, period="90d", interval="1d")
            
            analysis = {}
            
            if data_1h is not None:
                analysis['1h'] = self.calculate_technical_indicators(data_1h)
            if data_4h is not None:
                analysis['4h'] = self.calculate_technical_indicators(data_4h)
            if data_1d is not None:
                analysis['1d'] = self.calculate_technical_indicators(data_1d)
                
            return analysis
        except Exception as e:
            print(f"Error getting market analysis data: {e}")
            return {}