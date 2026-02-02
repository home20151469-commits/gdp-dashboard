import streamlit as st
import pandas as pd
import pandas_ta as ta
import requests
import plotly.graph_objects as go

# --- CONFIGURATION ---
st.set_page_config(page_title="CryptoTrade Mobile", layout="wide")

# CSS pour un look "App" sombre et compact
st.markdown("""
    <style>
    [data-testid="stMetricValue"] { font-size: 1.5rem !important; }
    .stSelectbox { margin-bottom: -20px; }
    </style>
    """, unsafe_allow_html=True)

# --- FONCTIONS ---
@st.cache_data(ttl=30)
def get_crypto_data(symbol):
    pair = "XBTUSDT" if symbol == "BTC" else f"{symbol}USDT"
    try:
        # Récupération OHLC (60 min)
        url = f"https://api.kraken.com/0/public/OHLC?pair={pair}&interval=60"
        res = requests.get(url).json()
        raw = list(res['result'].values())[0]
        
        df = pd.DataFrame(raw, columns=['ts', 'open', 'high', 'low', 'close', 'vw', 'v', 'count'])
        df['close'] = df['close'].astype(float)
        df['high'] = df['high'].astype(float)
        df['low'] = df['low'].astype(float)
        df['open'] = df['open'].astype(float)
        df['time'] = pd.to_datetime(df['ts'], unit='s')
        
        # Indicateurs
        df['RSI'] = ta.rsi(df['close'], length=14)
        return df.tail(50) # On garde les 50 dernières heures pour le mobile
    except:
        return None

# --- INTERFACE ---
st.title("📊 Crypto Dash")

# Sélection rapide
sym = st.selectbox("", ["BTC", "ETH", "SOL", "XRP"], label_visibility="collapsed")
df = get_crypto_data(sym)

if df is not None:
    last_price = df['close'].iloc[-1]
    prev_price = df['close'].iloc[-2]
    change = ((last_price - prev_price) / prev_price) * 100
    rsi_val = df['RSI'].iloc[-1]

    # Métriques en ligne
    c1, c2 = st.columns(2)
    c1.metric("Prix", f"${last_price:,.2f}", f"{change:.2f}%")
    c2.metric("RSI (14)", f"{rsi_val:.1f}", "Surachat" if rsi_val > 70 else "Survente" if rsi_val < 30 else "Neutre")

    # Graphique interactif
    fig = go.Figure(data=[go.Candlestick(
        x=df['time'],
        open=df['open'], high=df['high'],
        low=df['low'], close=df['close'],
        increasing_line_color='#00ffcc', decreasing_line_color='#ff4b4b'
    )])

    fig.update_layout(
        height=400,
        margin=dict(l=0, r=0, t=0, b=0),
        xaxis_rangeslider_visible=False,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color="white")
    )
    
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

else:
    st.error("Impossible de charger les données Kraken.")
