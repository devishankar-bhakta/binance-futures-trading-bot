import streamlit as st
import pandas as pd
import os
from bot.client import BinanceTestnetClient
from bot.orders import place_futures_order, place_stop_limit_order

# Basic Layout Settings
st.set_page_config(page_title="Binance Bot Dashboard", page_icon="📈", layout="wide")

st.title("🔥 Binance Futures Testnet Dashboard")

# State Management for Client Instance
if 'connected' not in st.session_state:
    st.session_state.connected = False
if 'client_instance' not in st.session_state:
    st.session_state.client_instance = None
if 'usdt_balance' not in st.session_state:
    st.session_state.usdt_balance = "0.00"

# Sidebar: GUI Authentication
st.sidebar.header("🔐 Security & Authentication")
st.sidebar.write("If left blank, native `client.py` internal variables apply.")

api_key_input = st.sidebar.text_input("Binance API Key", type="password")
api_secret_input = st.sidebar.text_input("Binance API Secret", type="password")

if st.sidebar.button("Connect to Testnet"):
    with st.spinner("Connecting securely..."):
        try:
            ak = api_key_input.strip() if api_key_input else None
            sk = api_secret_input.strip() if api_secret_input else None
            
            bot_client = BinanceTestnetClient(api_key=ak, api_secret=sk)
            if bot_client.test_connection_and_balance():
                st.session_state.connected = True
                st.session_state.client_instance = bot_client.client
                
                # Fetch explicit balance for dashboard rendering
                balances = bot_client.client.futures_account_balance()
                usdt_balance = next((item for item in balances if item['asset'] == 'USDT'), None)
                if usdt_balance:
                    st.session_state.usdt_balance = usdt_balance['balance']
                st.sidebar.success("✅ Testnet Connection Authorized!")
            else:
                st.sidebar.error("❌ Handshake Failed: Invalid internal credentials.")
                st.session_state.connected = False
        except Exception as e:
            st.sidebar.error(f"Critical Backend Identity Provider Error: {e}")

# High-Visibility Balance Metric
st.header("📊 Live Target Account Status")
if st.session_state.connected:
    st.metric(label="USDT Accessible Testnet Balance", value=f"${float(st.session_state.usdt_balance):,.2f}")
else:
    st.warning("Gateway isolated. Please authorize your testnet payload inside the Security Sidebar first.")

st.divider()

# Order Generation Interface Form
st.header("🎯 Dispatch Execution Request")
with st.form("trade_form"):
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Payload Options")
        symbol = st.selectbox("Trading Symbol", ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT"])
        side = st.selectbox("Target Operation Mode (Side)", ["BUY", "SELL"])
        quantity = st.number_input("Quantity Configuration", min_value=0.001, step=0.01, format="%.3f")
        
    with col2:
        st.subheader("Execution Parameters")
        order_type = st.selectbox("System Execution Path (Type)", ["MARKET", "LIMIT", "STOP_LIMIT"])
        price = st.number_input("Limit Execution Target Price", min_value=0.0, format="%.2f", help="Must be defined for Limit/Stop commands")
        stop_price = st.number_input("Wake-up Trigger Stop Price", min_value=0.0, format="%.2f", help="Strictly required only for STOP_LIMIT triggers")
        
    st.write("Ensure your Stop Price logically correlates above/below Market valuation based on order geometry.")
    submit_button = st.form_submit_button("Launch Payload to Binance 🚀")

if submit_button:
    if not st.session_state.connected:
        st.error("System isolated. API Keys must be authorized first!")
    else:
        q = float(quantity)
        # Parse zero limits to None enforcing backend validation safety
        p = float(price) if price > 0 else None
        sp = float(stop_price) if stop_price > 0 else None
        
        with st.spinner("Compiling cryptographic payload natively to testnet API..."):
            try:
                if order_type == "STOP_LIMIT":
                    if not sp:
                        st.error("❌ 'Stop Trigger Price' must be functionally defined exactly above 0 for STOP protocols.")
                    else:
                        res = place_stop_limit_order(st.session_state.client_instance, symbol, side, q, p, sp)
                        if res and res.get('status') != 'FAILED':
                            st.success(f"✅ Success Protocol Activated! Remote Order Id: {res.get('orderId')}")
                        else:
                            st.error("Binance Rejected Layout Topology. Consult Error Stream Logs Below.")
                else: 
                    res = place_futures_order(st.session_state.client_instance, symbol, side, order_type, q, p)
                    if res and res.get('status') != 'FAILED':
                        st.success(f"✅ Executed Successfully! Remote Order Id: {res.get('orderId')}")
                    else:
                        st.error("Binance API Parameter Exception Filtered Block. See Diagnostics.")
            except Exception as e:
                st.error(f"Execution Disintegrated Natively: {e}")

st.divider()

# Natively read from existing Python logging configurations built in `bot/logging_config.py`
st.header("📋 Technical Internal Diagnostics Stream")
st.caption("Pulling tail lines natively directly from disk array block file: /logs/bot.log")

def fetch_tail_logs():
    log_path = os.path.join(os.getcwd(), "logs", "bot.log")
    if os.path.exists(log_path):
        with open(log_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
        recent = lines[-12:] if len(lines) >= 12 else lines
        
        parsed = []
        for line in recent:
            parts = line.split(" - ", 3)
            # Match conventional structure: Time - module - LEVEL - msg
            if len(parts) >= 4:
                parsed.append({
                    "Timestamp": parts[0],
                    "Target Module": parts[1],
                    "Gravity Node": parts[2],
                    "Payload Message": parts[3].strip()
                })
            else:
                parsed.append({"Timestamp": "-", "Target Module": "-", "Gravity Node": "-", "Payload Message": line.strip()})
        return parsed
    return []

log_matrix = fetch_tail_logs()

# Construct pandas array table representing exact state sequence mapped to interface
if log_matrix:
    df = pd.DataFrame(log_matrix)
    # Highlight failures physically in red across visual nodes exclusively using Streamlit functions
    st.dataframe(df, use_container_width=True, hide_index=True)
else:
    st.info("Diagnostic trace arrays currently structurally empty waiting for payload initialization.")
