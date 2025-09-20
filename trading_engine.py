import time
import threading
from datetime import datetime
import pandas as pd


class TradingEngine:
    """Simulated trading engine for automated forex trading"""
    
    def __init__(self, market_data_provider, ai_analyzer, mt5_connector=None):
        self.market_data = market_data_provider
        self.ai_analyzer = ai_analyzer
        self.mt5_connector = mt5_connector
        self.is_running = False
        self.current_positions = {}
        self.trade_history = []
        self.account_balance = 10000.0  # Starting balance
        self.current_pair = None
        self.lot_size = 0.1
        self.trading_mode = "BOTH"
        self.trading_thread = None
        self.last_analysis = None
        self.max_positions = 5  # Maximum number of open positions
        self.max_trades_per_session = 50  # Maximum trades per session
        self.trades_this_session = 0
        
    def start_trading(self, pair, lot_size, trading_mode, max_positions=5, max_trades=50):
        """Start automated trading"""
        if self.is_running:
            return False, "Trading is already running"
        
        self.current_pair = pair
        self.lot_size = lot_size
        self.trading_mode = trading_mode
        self.max_positions = max_positions
        self.max_trades_per_session = max_trades
        self.trades_this_session = 0
        self.is_running = True
        
        # Start trading in a separate thread
        self.trading_thread = threading.Thread(target=self._trading_loop, daemon=True)
        self.trading_thread.start()
        
        return True, f"Started trading {pair} with {lot_size} lot size in {trading_mode} mode (Max positions: {max_positions}, Max trades: {max_trades})"
    
    def stop_trading(self):
        """Stop automated trading"""
        if not self.is_running:
            return False, "Trading is not running"
        
        self.is_running = False
        if self.trading_thread:
            self.trading_thread.join(timeout=5)
        
        return True, "Trading stopped successfully"
    
    def _trading_loop(self):
        """Main trading loop"""
        while self.is_running:
            try:
                # Get market data
                market_data = self.market_data.get_market_analysis_data(self.current_pair)
                
                if market_data:
                    # Get AI analysis
                    analysis = self.ai_analyzer.analyze_market_conditions(
                        self.current_pair, market_data, self.trading_mode
                    )
                    self.last_analysis = analysis
                    
                    # Execute trading logic
                    self._execute_trading_decision(analysis)
                
                # Check existing positions
                self._check_positions()
                
                # Wait before next analysis (30 seconds)
                time.sleep(30)
                
            except Exception as e:
                print(f"Error in trading loop: {e}")
                time.sleep(10)
    
    def _execute_trading_decision(self, analysis):
        """Execute trading decision based on AI analysis"""
        try:
            action = analysis['action']
            confidence = analysis['confidence']
            current_price = analysis.get('entry_price', 0)
            
            # Only trade with high confidence
            if confidence < 0.7:
                return
            
            # Check if we already have a position in this pair
            if self.current_pair in self.current_positions:
                # Manage existing position
                self._manage_existing_position(analysis)
            else:
                # Open new position
                if action in ['BUY', 'SELL']:
                    self._open_position(action, analysis)
                    
        except Exception as e:
            print(f"Error executing trading decision: {e}")
    
    def _open_position(self, action, analysis):
        """Open a new trading position"""
        try:
            # Check position limits
            if len(self.current_positions) >= self.max_positions:
                print(f"Cannot open position: Maximum positions ({self.max_positions}) reached")
                return
            
            if self.trades_this_session >= self.max_trades_per_session:
                print(f"Cannot open position: Maximum trades per session ({self.max_trades_per_session}) reached")
                return
            
            current_price = analysis.get('entry_price', 0)
            if current_price <= 0:
                current_price = self.market_data.get_current_price(self.current_pair)
            
            if not current_price:
                return
            
            # Calculate position value
            position_value = self.lot_size * 100000 * current_price  # Standard lot size
            
            # Check if we have enough balance
            required_margin = position_value * 0.01  # 1% margin requirement
            if required_margin > self.account_balance * 0.5:  # Don't use more than 50% of balance
                return
            
            # Create position
            position = {
                'pair': self.current_pair,
                'action': action,
                'lot_size': self.lot_size,
                'entry_price': current_price,
                'entry_time': datetime.now(),
                'stop_loss': analysis.get('stop_loss', 0),
                'take_profit': analysis.get('take_profit', 0),
                'confidence': analysis['confidence'],
                'reasoning': analysis['reasoning']
            }
            
            self.current_positions[self.current_pair] = position
            
            # Add to trade history
            trade_record = position.copy()
            trade_record['status'] = 'OPEN'
            self.trade_history.append(trade_record)
            
            # Increment trade counter
            self.trades_this_session += 1
            
            print(f"Opened {action} position for {self.current_pair} at {current_price} (Trade #{self.trades_this_session}/{self.max_trades_per_session})")
            
        except Exception as e:
            print(f"Error opening position: {e}")
    
    def _manage_existing_position(self, analysis):
        """Manage existing trading position"""
        try:
            position = self.current_positions[self.current_pair]
            current_price = self.market_data.get_current_price(self.current_pair)
            
            if not current_price:
                return
            
            # Check stop loss and take profit
            should_close = False
            close_reason = ""
            
            if position['action'] == 'BUY':
                # Check profit/loss for BUY position
                if position['stop_loss'] > 0 and current_price <= position['stop_loss']:
                    should_close = True
                    close_reason = "Stop loss hit"
                elif position['take_profit'] > 0 and current_price >= position['take_profit']:
                    should_close = True
                    close_reason = "Take profit hit"
            else:  # SELL position
                # Check profit/loss for SELL position
                if position['stop_loss'] > 0 and current_price >= position['stop_loss']:
                    should_close = True
                    close_reason = "Stop loss hit"
                elif position['take_profit'] > 0 and current_price <= position['take_profit']:
                    should_close = True
                    close_reason = "Take profit hit"
            
            # Also check if AI suggests closing
            if analysis['action'] == 'HOLD' and analysis['confidence'] > 0.8:
                should_close = True
                close_reason = "AI suggests closing position"
            
            if should_close:
                self._close_position(close_reason, current_price)
                
        except Exception as e:
            print(f"Error managing position: {e}")
    
    def _close_position(self, reason, close_price):
        """Close an existing position"""
        try:
            position = self.current_positions[self.current_pair]
            
            # Calculate profit/loss
            if position['action'] == 'BUY':
                pnl = (close_price - position['entry_price']) * position['lot_size'] * 100000
            else:  # SELL
                pnl = (position['entry_price'] - close_price) * position['lot_size'] * 100000
            
            # Update account balance
            self.account_balance += pnl
            
            # Update trade history
            for trade in self.trade_history:
                if (trade['pair'] == self.current_pair and 
                    trade['entry_time'] == position['entry_time'] and
                    trade['status'] == 'OPEN'):
                    trade['status'] = 'CLOSED'
                    trade['close_price'] = close_price
                    trade['close_time'] = datetime.now()
                    trade['pnl'] = pnl
                    trade['close_reason'] = reason
                    break
            
            # Remove from current positions
            del self.current_positions[self.current_pair]
            
            print(f"Closed position for {self.current_pair} at {close_price}. P&L: {pnl:.2f}. Reason: {reason}")
            
        except Exception as e:
            print(f"Error closing position: {e}")
    
    def _check_positions(self):
        """Check and update all positions"""
        for pair in list(self.current_positions.keys()):
            try:
                current_price = self.market_data.get_current_price(pair)
                if current_price:
                    # Update unrealized P&L
                    position = self.current_positions[pair]
                    if position['action'] == 'BUY':
                        unrealized_pnl = (current_price - position['entry_price']) * position['lot_size'] * 100000
                    else:  # SELL
                        unrealized_pnl = (position['entry_price'] - current_price) * position['lot_size'] * 100000
                    
                    position['current_price'] = current_price
                    position['unrealized_pnl'] = unrealized_pnl
            except Exception as e:
                print(f"Error checking position for {pair}: {e}")
    
    def get_account_summary(self):
        """Get current account summary"""
        total_unrealized_pnl = sum([pos.get('unrealized_pnl', 0) for pos in self.current_positions.values()])
        
        return {
            'balance': self.account_balance,
            'unrealized_pnl': total_unrealized_pnl,
            'equity': self.account_balance + total_unrealized_pnl,
            'open_positions': len(self.current_positions),
            'total_trades': len(self.trade_history)
        }
    
    def get_trade_history(self, limit=50):
        """Get recent trade history"""
        return self.trade_history[-limit:] if self.trade_history else []
    
    def get_current_positions(self):
        """Get current open positions"""
        return dict(self.current_positions)
    
    def get_last_analysis(self):
        """Get the last AI analysis result"""
        return self.last_analysis