import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import time
import threading

from market_data import MarketDataProvider
from ai_analyzer import AIMarketAnalyzer
from trading_engine import TradingEngine
from mt5_connector import MT5Connector

# Page configuration
st.set_page_config(
    page_title="MT5 AI Trading Robot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'market_data' not in st.session_state:
    st.session_state.market_data = MarketDataProvider()
if 'ai_analyzer' not in st.session_state:
    st.session_state.ai_analyzer = AIMarketAnalyzer()
if 'mt5_connector' not in st.session_state:
    st.session_state.mt5_connector = MT5Connector()
if 'trading_engine' not in st.session_state:
    st.session_state.trading_engine = TradingEngine(
        st.session_state.market_data,
        st.session_state.ai_analyzer,
        st.session_state.mt5_connector
    )

# Main title
st.title("🤖 MT5 AI Trading Robot")
st.markdown("---")

# Sidebar controls
st.sidebar.header("Trading Controls")

# MT4/MT5 Connection Section  
st.sidebar.markdown("---")
st.sidebar.subheader("🔗 MT4/MT5 Connection")

connection_status = st.session_state.mt5_connector.get_connection_status()

if connection_status['connected']:
    st.sidebar.success("✅ Connected to MT5")
    if st.sidebar.button("🔌 Disconnect", key="disconnect_mt5"):
        success, message = st.session_state.mt5_connector.disconnect()
        if success:
            st.sidebar.success(message)
        else:
            st.sidebar.error(message)
else:
    st.sidebar.error("❌ Not Connected")
    
    with st.sidebar.expander("Connect to MT4/MT5", expanded=not connection_status['mt5_available']):
        if not connection_status['mt5_available']:
            st.warning("⚠️ MetaTrader5 library not available on Linux. Running in simulation mode with real market data.")
            st.info("💡 For live MT5 trading, deploy on Windows environment or use mt5linux bridge.")
        
        mt5_login = st.number_input("Login", value=0, key="mt5_login", help="Your MT5 account login number")
        mt5_password = st.text_input("Password", type="password", key="mt5_password", help="Your MT5 account password")
        mt5_server = st.text_input("Server", placeholder="e.g., MetaQuotes-Demo", key="mt5_server", help="Your broker's server name")
        mt5_path = st.text_input("MT5 Path (Optional)", placeholder="C:\\Program Files\\MetaTrader 5\\terminal64.exe", key="mt5_path", help="Path to MT5 installation")
        
        if st.button("🚀 Connect to MT5", key="connect_mt5"):
            if mt5_login and mt5_password and mt5_server:
                if mt5_path:
                    success, message = st.session_state.mt5_connector.connect(
                        login=int(mt5_login), 
                        password=mt5_password, 
                        server=mt5_server,
                        path=mt5_path
                    )
                else:
                    success, message = st.session_state.mt5_connector.connect(
                        login=int(mt5_login), 
                        password=mt5_password, 
                        server=mt5_server
                    )
                if success:
                    st.success(message)
                else:
                    st.error(message)
            else:
                st.error("Please fill in login, password, and server")

# Currency pair selection
currency_pairs = st.session_state.market_data.get_currency_pairs()
selected_pair = st.sidebar.selectbox(
    "Select Currency Pair",
    currency_pairs,
    index=0
)

# Lot size input
lot_size = st.sidebar.number_input(
    "Lot Size",
    min_value=0.01,
    max_value=10.0,
    value=0.1,
    step=0.01,
    format="%.2f"
)

# Trading mode selection
trading_mode_options = {
    "Both (Buy & Sell)": "BOTH",
    "Buy Only": "BUY_ONLY", 
    "Sell Only": "SELL_ONLY"
}
trading_mode_display = st.sidebar.selectbox(
    "Trading Mode",
    list(trading_mode_options.keys()),
    index=0
)
trading_mode = trading_mode_options[trading_mode_display]

# Position controls
st.sidebar.markdown("---")
st.sidebar.subheader("Position Settings")

max_positions = st.sidebar.number_input(
    "Max Open Positions",
    min_value=1,
    max_value=20,
    value=5,
    step=1,
    help="Maximum number of positions that can be open simultaneously"
)

max_trades = st.sidebar.number_input(
    "Max Trades per Session",
    min_value=1,
    max_value=200,
    value=50,
    step=1,
    help="Maximum number of trades allowed in one trading session"
)

# Start/Stop button
col1, col2 = st.sidebar.columns(2)
with col1:
    if st.button("🚀 START", type="primary", use_container_width=True):
        if not st.session_state.trading_engine.is_running:
            success, message = st.session_state.trading_engine.start_trading(
                selected_pair, lot_size, trading_mode, max_positions, max_trades
            )
            if success:
                st.success(message)
            else:
                st.error(message)
        else:
            st.warning("Trading is already running!")

with col2:
    if st.button("⏹️ STOP", type="secondary", use_container_width=True):
        if st.session_state.trading_engine.is_running:
            success, message = st.session_state.trading_engine.stop_trading()
            if success:
                st.success(message)
            else:
                st.error(message)
        else:
            st.warning("Trading is not running!")

# Trading status
st.sidebar.markdown("---")
st.sidebar.subheader("Status")
if st.session_state.trading_engine.is_running:
    st.sidebar.success("🟢 Trading Active")
    st.sidebar.write(f"**Pair:** {st.session_state.trading_engine.current_pair}")
    st.sidebar.write(f"**Lot Size:** {st.session_state.trading_engine.lot_size}")
    st.sidebar.write(f"**Mode:** {st.session_state.trading_engine.trading_mode}")
    st.sidebar.write(f"**Max Positions:** {st.session_state.trading_engine.max_positions}")
    st.sidebar.write(f"**Trades:** {st.session_state.trading_engine.trades_this_session}/{st.session_state.trading_engine.max_trades_per_session}")
else:
    st.sidebar.error("🔴 Trading Stopped")

# Main dashboard layout
col1, col2, col3 = st.columns([2, 1, 1])

with col1:
    st.subheader(f"📈 {selected_pair} Market Analysis")
    
    # Get current price and market data
    current_price = st.session_state.market_data.get_current_price(selected_pair)
    
    if current_price:
        # Display current price
        st.metric(
            label="Current Price",
            value=f"{current_price:.5f}",
            delta=None
        )
        
        # Add real-time chart controls
        col_chart1, col_chart2, col_chart3 = st.columns(3)
        with col_chart1:
            timeframe = st.selectbox("Timeframe", ["1m", "5m", "15m", "1h", "4h", "1d"], index=1, key="chart_timeframe")
        with col_chart2:
            chart_type = st.selectbox("Chart Type", ["Candlestick", "Line", "OHLC"], index=0, key="chart_type")
        with col_chart3:
            auto_refresh = st.checkbox("Auto Refresh", value=True, key="auto_refresh")
        
        # Map timeframe to yfinance parameters
        timeframe_map = {
            "1m": ("1d", "1m"),
            "5m": ("1d", "5m"), 
            "15m": ("5d", "15m"),
            "1h": ("5d", "1h"),
            "4h": ("30d", "4h"),
            "1d": ("90d", "1d")
        }
        period, interval = timeframe_map.get(timeframe, ("1d", "5m"))
        
        # Get historical data for chart
        historical_data = st.session_state.market_data.get_historical_data(
            selected_pair, period=period, interval=interval
        )
        
        if historical_data is not None and not historical_data.empty:
            # Create price chart based on selected type
            fig = go.Figure()
            
            if chart_type == "Candlestick":
                fig.add_trace(go.Candlestick(
                    x=historical_data.index,
                    open=historical_data['Open'],
                    high=historical_data['High'],
                    low=historical_data['Low'],
                    close=historical_data['Close'],
                    name=selected_pair
                ))
            elif chart_type == "Line":
                fig.add_trace(go.Scatter(
                    x=historical_data.index,
                    y=historical_data['Close'],
                    mode='lines',
                    name=f"{selected_pair} Close",
                    line=dict(color='blue', width=2)
                ))
            elif chart_type == "OHLC":
                fig.add_trace(go.Ohlc(
                    x=historical_data.index,
                    open=historical_data['Open'],
                    high=historical_data['High'],
                    low=historical_data['Low'],
                    close=historical_data['Close'],
                    name=selected_pair
                ))
            
            # Enhanced chart with indicators
            if st.checkbox("Show Technical Indicators", key="show_indicators"):
                # Calculate and display technical indicators
                indicators_data = st.session_state.market_data.calculate_technical_indicators(historical_data.copy())
                
                # Add moving averages to chart
                if indicators_data.get('sma_20'):
                    sma_data = historical_data.copy()
                    sma_data['SMA_20'] = sma_data['Close'].rolling(window=20).mean()
                    fig.add_trace(go.Scatter(
                        x=sma_data.index,
                        y=sma_data['SMA_20'],
                        mode='lines',
                        name='SMA 20',
                        line=dict(color='orange', width=1)
                    ))
                
                # Display indicator metrics
                col_ind1, col_ind2, col_ind3, col_ind4 = st.columns(4)
                with col_ind1:
                    st.metric("RSI", f"{indicators_data.get('rsi', 0):.1f}" if indicators_data.get('rsi') else "N/A")
                with col_ind2:
                    st.metric("MACD", f"{indicators_data.get('macd', 0):.5f}" if indicators_data.get('macd') else "N/A")
                with col_ind3:
                    st.metric("BB Upper", f"{indicators_data.get('bb_upper', 0):.5f}" if indicators_data.get('bb_upper') else "N/A")
                with col_ind4:
                    st.metric("Volatility", f"{indicators_data.get('volatility', 0):.5f}" if indicators_data.get('volatility') else "N/A")
            
            fig.update_layout(
                title=f"{selected_pair} {chart_type} Chart ({timeframe} intervals)",
                yaxis_title="Price",
                xaxis_title="Time",
                height=500,
                xaxis_rangeslider_visible=False,
                showlegend=True
            )
            
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.error("Unable to fetch current price data")

with col2:
    st.subheader("💰 Account Summary")
    
    # Use MT5 account info if connected, otherwise use trading engine
    if st.session_state.mt5_connector.is_connected:
        mt5_account = st.session_state.mt5_connector.get_account_info()
        st.metric("Balance", f"${mt5_account['balance']:,.2f}")
        st.metric("Equity", f"${mt5_account['equity']:,.2f}")
        st.metric("Free Margin", f"${mt5_account['free_margin']:,.2f}")
        st.metric("Login", mt5_account['login'])
        st.metric("Server", mt5_account['server'])
    else:
        account_summary = st.session_state.trading_engine.get_account_summary()
        st.metric("Balance", f"${account_summary['balance']:,.2f}")
        st.metric("Unrealized P&L", f"${account_summary['unrealized_pnl']:,.2f}")
        st.metric("Equity", f"${account_summary['equity']:,.2f}")
        st.metric("Open Positions", account_summary['open_positions'])
        st.metric("Total Trades", account_summary['total_trades'])

with col3:
    st.subheader("🤖 AI Analysis")
    
    last_analysis = st.session_state.trading_engine.get_last_analysis()
    
    if last_analysis:
        # Action recommendation
        action_color = {
            "BUY": "🟢",
            "SELL": "🔴", 
            "HOLD": "🟡"
        }
        
        st.metric(
            "Recommendation",
            f"{action_color.get(last_analysis['action'], '⚪')} {last_analysis['action']}"
        )
        
        st.metric("Confidence", f"{last_analysis['confidence']:.0%}")
        st.metric("Risk Level", last_analysis['risk_level'])
        st.metric("Sentiment", last_analysis['market_sentiment'])
        
        # Analysis reasoning
        with st.expander("Analysis Details"):
            st.write("**Reasoning:**")
            st.write(last_analysis['reasoning'])
            
            if last_analysis['technical_signals']:
                st.write("**Technical Signals:**")
                for signal in last_analysis['technical_signals']:
                    st.write(f"• {signal}")
    else:
        st.info("No analysis available yet. Start trading to see AI recommendations.")

# Current positions section
st.markdown("---")
st.subheader("📊 Current Positions")

current_positions = st.session_state.trading_engine.get_current_positions()

if current_positions:
    positions_data = []
    for pair, position in current_positions.items():
        positions_data.append({
            "Pair": position['pair'],
            "Action": position['action'],
            "Lot Size": position['lot_size'],
            "Entry Price": f"{position['entry_price']:.5f}",
            "Current Price": f"{position.get('current_price', 0):.5f}",
            "Unrealized P&L": f"${position.get('unrealized_pnl', 0):,.2f}",
            "Entry Time": position['entry_time'].strftime("%Y-%m-%d %H:%M:%S")
        })
    
    positions_df = pd.DataFrame(positions_data)
    st.dataframe(positions_df, use_container_width=True)
else:
    st.info("No open positions")

# Trade history section
st.markdown("---")
st.subheader("📜 Recent Trade History")

trade_history = st.session_state.trading_engine.get_trade_history(limit=20)

if trade_history:
    history_data = []
    for trade in reversed(trade_history):  # Show most recent first
        history_data.append({
            "Pair": trade['pair'],
            "Action": trade['action'],
            "Lot Size": trade['lot_size'],
            "Entry Price": f"{trade['entry_price']:.5f}",
            "Close Price": f"{trade.get('close_price', 0):.5f}" if trade['status'] == 'CLOSED' else "N/A",
            "P&L": f"${trade.get('pnl', 0):,.2f}" if trade['status'] == 'CLOSED' else "N/A",
            "Status": trade['status'],
            "Entry Time": trade['entry_time'].strftime("%Y-%m-%d %H:%M:%S"),
            "Close Time": trade.get('close_time', {}).strftime("%Y-%m-%d %H:%M:%S") if trade.get('close_time') and trade['status'] == 'CLOSED' else "N/A"
        })
    
    history_df = pd.DataFrame(history_data)
    st.dataframe(history_df, use_container_width=True)
    
    # P&L chart
    closed_trades = [t for t in trade_history if t['status'] == 'CLOSED' and 'pnl' in t]
    if closed_trades:
        pnl_data = pd.DataFrame(closed_trades)
        pnl_data['cumulative_pnl'] = pnl_data['pnl'].cumsum()
        
        fig = px.line(
            pnl_data,
            x='close_time',
            y='cumulative_pnl',
            title="Cumulative P&L Over Time",
            labels={'close_time': 'Time', 'cumulative_pnl': 'Cumulative P&L ($)'}
        )
        
        st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No trade history available")

# Auto-refresh
if st.session_state.trading_engine.is_running:
    time.sleep(10)
    st.rerun()

# Footer
st.markdown("---")
st.markdown("**Disclaimer:** This is a simulated trading robot for educational purposes. Use at your own risk.")