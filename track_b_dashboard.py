import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import time

# ── Page Config ──────────────────────────────────────────────────
st.set_page_config(
    page_title="Crypto Live Monitor",
    page_icon="₿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ───────────────────────────────────────────────────
st.markdown("""
<style>
    .main { 
        background-color: #0f0f1a; 
    }

    .stApp { 
        background-color: #0f0f1a; 
    }

    .metric-card {
        background: #1a1a2e;
        border-radius: 12px;
        padding: 20px;
        border: 1px solid #2d2d44;
        text-align: center;
    }

    .alert-card {
        background: #2d0a0a;
        border-radius: 12px;
        padding: 15px;
        border: 2px solid #E74C3C;
        text-align: center;
        animation: pulse 1s infinite;
    }

    .normal-card {
        background: #0a2d1a;
        border-radius: 12px;
        padding: 15px;
        border: 2px solid #2ECC71;
        text-align: center;
    }

    @keyframes pulse {
        0% {
            box-shadow: 0 0 0 0 rgba(231, 76, 60, 0.7);
        }
        70% {
            box-shadow: 0 0 0 10px rgba(231, 76, 60, 0);
        }
        100% {
            box-shadow: 0 0 0 0 rgba(231, 76, 60, 0);
        }
    }

    h1, h2, h3 { 
        color: #ffffff !important; 
    }

    .stMetric label { 
        color: #aaaaaa !important; 
    }
</style>
""", unsafe_allow_html=True)

# ── Session State ─────────────────────────────────────────────────
if "price_history" not in st.session_state:
    st.session_state.price_history = {
        "BTC": [],
        "ETH": [],
        "BNB": []
    }

if "timestamps" not in st.session_state:
    st.session_state.timestamps = []

if "alert_log" not in st.session_state:
    st.session_state.alert_log = []

# ── CoinGecko API Settings ────────────────────────────────────────
COINS = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "BNB": "binancecoin"
}

COIN_COLORS = {
    "BTC": "#F7931A",
    "ETH": "#627EEA",
    "BNB": "#F3BA2F"
}

ALERT_THRESHOLD = -2.0


def fetch_prices():
    """Fetch current prices from CoinGecko free API."""
    try:
        ids = ",".join(COINS.values())
        url = (
            "https://api.coingecko.com/api/v3/simple/price"
            f"?ids={ids}"
            "&vs_currencies=usd"
            "&include_24hr_change=true"
            "&include_market_cap=true"
        )

        response = requests.get(url, timeout=10)
        response.raise_for_status()

        return response.json(), None

    except requests.exceptions.RequestException as e:
        return None, str(e)


def update_history(data, refresh_rate):
    """
    Append new prices to rolling history.

    The dashboard keeps approximately the last 15 minutes of data.
    Example:
    - refresh_rate = 30 seconds  → 30 points
    - refresh_rate = 60 seconds  → 15 points
    - refresh_rate = 120 seconds → 7 points
    """
    now = datetime.now().strftime("%H:%M:%S")
    st.session_state.timestamps.append(now)

    for symbol, coin_id in COINS.items():
        price = data[coin_id]["usd"]
        st.session_state.price_history[symbol].append(price)

    # 15 minutes = 900 seconds
    max_points = max(2, int((15 * 60) / refresh_rate))

    if len(st.session_state.timestamps) > max_points:
        st.session_state.timestamps = st.session_state.timestamps[-max_points:]

        for symbol in COINS:
            st.session_state.price_history[symbol] = (
                st.session_state.price_history[symbol][-max_points:]
            )


def check_alerts(data, alert_threshold):
    """Check whether any coin crossed the alert threshold."""
    alerts = []

    for symbol, coin_id in COINS.items():
        change = data[coin_id].get("usd_24h_change", 0)

        if change <= alert_threshold:
            alerts.append({
                "symbol": symbol,
                "change": change,
                "price": data[coin_id]["usd"],
                "time": datetime.now().strftime("%H:%M:%S")
            })

    return alerts


# ── Sidebar ───────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Settings")

    refresh_rate = st.slider(
        "Refresh Rate (seconds)",
        min_value=30,
        max_value=120,
        value=60,
        step=10
    )

    st.markdown("---")
    st.markdown("## 🚨 Alert Config")

    alert_threshold = st.number_input(
        "Alert if 24h change below (%)",
        min_value=-10.0,
        max_value=0.0,
        value=-2.0,
        step=0.5
    )

    st.markdown("---")
    st.markdown("## 📡 Data Source")
    st.markdown("**API:** CoinGecko Free Tier")
    st.markdown("**Method:** REST Polling")
    st.markdown(f"**Frequency:** Every {refresh_rate} seconds")
    st.markdown("**No API key required**")
    st.markdown("**Window:** Approximately last 15 minutes")


# ── Main Header ───────────────────────────────────────────────────
st.markdown("# ₿ Crypto Live Monitor")
st.markdown("**Real-Time Bitcoin · Ethereum · BNB Dashboard**")
st.markdown("---")

# ── Fetch Data ────────────────────────────────────────────────────
data, error = fetch_prices()
last_updated = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

if error:
    st.error(f"❌ Connection Error: {error}")
    st.info("Last Updated: " + last_updated)
    st.stop()

# Update history with approximately last 15 minutes of data
update_history(data, refresh_rate)

# Check alerts
active_alerts = check_alerts(data, alert_threshold)

if active_alerts:
    for alert in active_alerts:
        log_entry = (
            f"[{alert['time']}] "
            f"{alert['symbol']} dropped {alert['change']:.2f}% "
            f"→ ${alert['price']:,.2f}"
        )

        if log_entry not in st.session_state.alert_log:
            st.session_state.alert_log.append(log_entry)


# ── Status Bar ────────────────────────────────────────────────────
col_status1, col_status2, col_status3 = st.columns([2, 2, 2])

with col_status1:
    st.success(f"🟢 Connected — Last Updated: {last_updated}")

with col_status2:
    st.info(f"🔄 Refresh every {refresh_rate} seconds")

with col_status3:
    if active_alerts:
        st.error(f"🚨 {len(active_alerts)} ALERT(S) ACTIVE")
    else:
        st.success("✅ All within normal range")

st.markdown("---")


# ── Current Price Cards ───────────────────────────────────────────
st.markdown("### 📊 Current Prices")

col1, col2, col3 = st.columns(3)
cols = [col1, col2, col3]

for i, (symbol, coin_id) in enumerate(COINS.items()):
    price = data[coin_id]["usd"]
    change_24 = data[coin_id].get("usd_24h_change", 0)

    is_alert = change_24 <= alert_threshold

    with cols[i]:
        if is_alert:
            st.markdown(f"""
            <div class="alert-card">
                <h3 style="color:#E74C3C;">🚨 {symbol}</h3>
                <h2 style="color:#E74C3C;">${price:,.2f}</h2>
                <p style="color:#E74C3C;">
                    24h: {change_24:.2f}% ⚠️ ALERT
                </p>
            </div>
            """, unsafe_allow_html=True)

        else:
            color = COIN_COLORS[symbol]
            change_color = "#2ECC71" if change_24 >= 0 else "#E74C3C"
            change_arrow = "▲" if change_24 >= 0 else "▼"

            st.markdown(f"""
            <div class="normal-card">
                <h3 style="color:{color};">● {symbol}</h3>
                <h2 style="color:#ffffff;">${price:,.2f}</h2>
                <p style="color:{change_color};">
                    24h: {change_arrow} {change_24:.2f}%
                </p>
            </div>
            """, unsafe_allow_html=True)

st.markdown("---")


# ── Rolling Line Chart ────────────────────────────────────────────
st.markdown("### 📈 Price History — Sliding Window: Approximately Last 15 Minutes")

if len(st.session_state.timestamps) >= 2:
    fig = go.Figure()

    for symbol in COINS:
        prices = st.session_state.price_history[symbol]
        times = st.session_state.timestamps[:len(prices)]

        fig.add_trace(go.Scatter(
            x=times,
            y=prices,
            mode="lines+markers",
            name=symbol,
            line=dict(
                color=COIN_COLORS[symbol],
                width=2.5
            ),
            marker=dict(size=5),
            hovertemplate=(
                f"<b>{symbol}</b><br>"
                "Time: %{x}<br>"
                "Price: $%{y:,.2f}"
                "<extra></extra>"
            )
        ))

    fig.update_layout(
        paper_bgcolor="#0f0f1a",
        plot_bgcolor="#1a1a2e",
        font=dict(color="white"),
        legend=dict(
            bgcolor="#1a1a2e",
            bordercolor="#2d2d44",
            font=dict(color="white")
        ),
        xaxis=dict(
            showgrid=True,
            gridcolor="#2d2d44",
            color="white",
            title="Time"
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#2d2d44",
            color="white",
            title="Price (USD)",
            tickformat="$,.0f"
        ),
        height=420,
        margin=dict(l=60, r=20, t=20, b=60),
        hovermode="x unified"
    )

    st.plotly_chart(fig, use_container_width=True)

else:
    st.info("⏳ Collecting data points... Chart will appear after 2+ refreshes.")


# ── Alert Log ─────────────────────────────────────────────────────
st.markdown("---")
st.markdown("### 🚨 Alert Log")

if st.session_state.alert_log:
    for entry in reversed(st.session_state.alert_log[-10:]):
        st.error(entry)
else:
    st.success("No alerts triggered yet.")


# ── Market Overview Table ─────────────────────────────────────────
st.markdown("---")
st.markdown("### 💰 Market Overview")

table_data = []

for symbol, coin_id in COINS.items():
    price = data[coin_id]["usd"]
    change_24 = data[coin_id].get("usd_24h_change", 0)
    market_cap = data[coin_id].get("usd_market_cap", 0)

    table_data.append({
        "Coin": symbol,
        "Price (USD)": f"${price:,.2f}",
        "24h Change": f"{change_24:+.2f}%",
        "Market Cap": f"${market_cap / 1e9:.1f}B",
        "Status": "🚨 ALERT" if change_24 <= alert_threshold else "✅ Normal"
    })

st.dataframe(
    pd.DataFrame(table_data),
    use_container_width=True,
    hide_index=True
)


# ── Auto Refresh ──────────────────────────────────────────────────
st.markdown("---")
st.caption(
    f"Dashboard auto-refreshes every {refresh_rate} seconds. "
    "The line chart keeps approximately the last 15 minutes of data."
)

time.sleep(refresh_rate)
st.rerun()