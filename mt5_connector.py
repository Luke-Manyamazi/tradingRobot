import os
import time
import threading
from datetime import datetime
from typing import Optional, Dict, List


class MT5Connector:
    """
    MT4/MT5 platform connector for live trading
    Handles connection, order management, and position tracking
    """
    
    def __init__(self):
        self.is_connected = False
        self.connection_status = "Disconnected"
        self.account_info = {}
        self.mt5_available = False
        self.simulation_mode = True
        
        # Try to import MetaTrader5 library
        try:
            import MetaTrader5 as mt5
            self.mt5 = mt5
            self.mt5_available = True
        except ImportError:
            print("MetaTrader5 library not available. Running in simulation mode.")
            self.mt5 = None
            self.mt5_available = False
    
    def connect(self, login: Optional[int] = None, password: Optional[str] = None, server: Optional[str] = None, path: Optional[str] = None):
        """
        Connect to MT4/MT5 platform
        """
        if not self.mt5_available:
            return False, "MetaTrader5 library not available. Install on Windows environment for live trading."
        
        try:
            # Initialize MT5 connection
            if path:
                if not self.mt5.initialize(path=path, login=login, password=password, server=server):
                    return False, f"MT5 initialization failed: {self.mt5.last_error()}"
            else:
                if not self.mt5.initialize(login=login, password=password, server=server):
                    return False, f"MT5 initialization failed: {self.mt5.last_error()}"
            
            # Get account info
            account_info = self.mt5.account_info()
            if account_info is None:
                return False, "Failed to get account information"
            
            self.account_info = account_info._asdict()
            self.is_connected = True
            self.connection_status = "Connected"
            self.simulation_mode = False
            
            return True, f"Successfully connected to MT5. Account: {self.account_info.get('login', 'Unknown')}"
            
        except Exception as e:
            return False, f"Connection error: {str(e)}"
    
    def disconnect(self):
        """Disconnect from MT5"""
        if self.mt5_available and self.is_connected:
            self.mt5.shutdown()
        
        self.is_connected = False
        self.connection_status = "Disconnected"
        self.simulation_mode = True
        return True, "Disconnected from MT5"
    
    def get_account_info(self):
        """Get current account information"""
        if not self.is_connected or not self.mt5_available:
            return {
                'balance': 10000.0,
                'equity': 10000.0,
                'margin': 0.0,
                'free_margin': 10000.0,
                'login': 'Demo',
                'server': 'Simulation',
                'currency': 'USD'
            }
        
        try:
            account_info = self.mt5.account_info()
            if account_info:
                return account_info._asdict()
            return self.account_info
        except Exception as e:
            print(f"Error getting account info: {e}")
            return self.account_info
    
    def get_symbol_info(self, symbol: str):
        """Get symbol information"""
        if not self.is_connected or not self.mt5_available:
            return None
        
        try:
            symbol_info = self.mt5.symbol_info(symbol)
            return symbol_info._asdict() if symbol_info else None
        except Exception as e:
            print(f"Error getting symbol info for {symbol}: {e}")
            return None
    
    def place_order(self, symbol: str, order_type: str, volume: float, price: float = None, 
                   sl: float = None, tp: float = None, comment: str = ""):
        """
        Place a trading order
        """
        if not self.is_connected or not self.mt5_available:
            return False, "Not connected to MT5. Running in simulation mode."
        
        try:
            # Import order types
            from MetaTrader5 import ORDER_TYPE_BUY, ORDER_TYPE_SELL, TRADE_ACTION_DEAL
            
            # Prepare order request
            order_type_map = {
                'BUY': ORDER_TYPE_BUY,
                'SELL': ORDER_TYPE_SELL
            }
            
            if order_type not in order_type_map:
                return False, f"Invalid order type: {order_type}"
            
            # Get current price if not provided
            if price is None:
                tick = self.mt5.symbol_info_tick(symbol)
                if not tick:
                    return False, f"Failed to get current price for {symbol}"
                price = tick.ask if order_type == 'BUY' else tick.bid
            
            request = {
                "action": TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": volume,
                "type": order_type_map[order_type],
                "price": price,
                "sl": sl,
                "tp": tp,
                "comment": comment,
                "type_time": self.mt5.ORDER_TIME_GTC,
                "type_filling": self.mt5.ORDER_FILLING_IOC,
            }
            
            # Send order
            result = self.mt5.order_send(request)
            
            if result.retcode != self.mt5.TRADE_RETCODE_DONE:
                return False, f"Order failed: {result.comment}"
            
            return True, f"Order executed successfully. Ticket: {result.order}"
            
        except Exception as e:
            return False, f"Order execution error: {str(e)}"
    
    def close_position(self, ticket: int):
        """Close a specific position"""
        if not self.is_connected or not self.mt5_available:
            return False, "Not connected to MT5"
        
        try:
            # Get position info
            position = self.mt5.positions_get(ticket=ticket)
            if not position:
                return False, f"Position {ticket} not found"
            
            pos = position[0]
            
            # Prepare close request
            close_type = self.mt5.ORDER_TYPE_SELL if pos.type == 0 else self.mt5.ORDER_TYPE_BUY
            price = self.mt5.symbol_info_tick(pos.symbol).bid if pos.type == 0 else self.mt5.symbol_info_tick(pos.symbol).ask
            
            request = {
                "action": self.mt5.TRADE_ACTION_DEAL,
                "symbol": pos.symbol,
                "volume": pos.volume,
                "type": close_type,
                "position": ticket,
                "price": price,
                "comment": "Position closed by robot",
                "type_time": self.mt5.ORDER_TIME_GTC,
                "type_filling": self.mt5.ORDER_FILLING_IOC,
            }
            
            result = self.mt5.order_send(request)
            
            if result.retcode != self.mt5.TRADE_RETCODE_DONE:
                return False, f"Failed to close position: {result.comment}"
            
            return True, f"Position {ticket} closed successfully"
            
        except Exception as e:
            return False, f"Error closing position: {str(e)}"
    
    def get_positions(self):
        """Get all open positions"""
        if not self.is_connected or not self.mt5_available:
            return []
        
        try:
            positions = self.mt5.positions_get()
            return [pos._asdict() for pos in positions] if positions else []
        except Exception as e:
            print(f"Error getting positions: {e}")
            return []
    
    def get_history(self, days: int = 30):
        """Get trading history"""
        if not self.is_connected or not self.mt5_available:
            return []
        
        try:
            from datetime import datetime, timedelta
            
            # Get history for the last N days
            date_from = datetime.now() - timedelta(days=days)
            date_to = datetime.now()
            
            deals = self.mt5.history_deals_get(date_from, date_to)
            return [deal._asdict() for deal in deals] if deals else []
        except Exception as e:
            print(f"Error getting history: {e}")
            return []
    
    def get_market_data(self, symbol: str, timeframe: int, count: int = 100):
        """Get market data from MT5"""
        if not self.is_connected or not self.mt5_available:
            return None
        
        try:
            rates = self.mt5.copy_rates_from_pos(symbol, timeframe, 0, count)
            if rates is not None:
                import pandas as pd
                df = pd.DataFrame(rates)
                df['time'] = pd.to_datetime(df['time'], unit='s')
                return df
            return None
        except Exception as e:
            print(f"Error getting market data: {e}")
            return None
    
    def is_market_open(self, symbol: str = None):
        """Check if market is open"""
        if not self.is_connected or not self.mt5_available:
            return True  # Assume open in simulation mode
        
        try:
            if symbol:
                symbol_info = self.mt5.symbol_info(symbol)
                return symbol_info.trade_mode == self.mt5.SYMBOL_TRADE_MODE_FULL if symbol_info else False
            return True
        except Exception as e:
            print(f"Error checking market status: {e}")
            return False
    
    def get_connection_status(self):
        """Get detailed connection status"""
        return {
            'connected': self.is_connected,
            'status': self.connection_status,
            'mt5_available': self.mt5_available,
            'simulation_mode': self.simulation_mode,
            'account_info': self.account_info if self.is_connected else None
        }