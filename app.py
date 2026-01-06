import datetime as dt
import requests
import pandas as pd
import plotly.graph_objs as go
import streamlit as st

# -----------------------------
# Config
# -----------------------------
DEFAULT_TICKERS = ["AAPL", "GOOGL", "MSFT"]

# -----------------------------
# Data fetch (Yahoo Finance demo)
# -----------------------------
def fetch_yahoo_chart(ticker: str, range_days: int = 5, interval: str = "1m"):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?range={range_days}d&interval={interval}"
    headers = {"User-Agent": "Mozilla/5.0"}
    resp = requests.get(url, headers=headers, timeout=10)
    if resp.status_code != 200:
        return None
    data = resp.json()
    result = data.get("chart", {}).get("result", [])
    if not result:
        return None
    r0 = result[0]
    ts = r0.get("timestamp", [])
    quote = r0.get("indicators", {}).get("quote", [{}])[0]
    df = pd.DataFrame({
        "Datetime": [dt.datetime.utcfromtimestamp(t) for t in ts],
        "Close": quote.get("close", [])
    })
    return df.dropna()

# -----------------------------
# Streamlit UI
# -----------------------------
st.set_page_config(page_title="Real-Time Stock Dashboard", layout="wide")
st.title("📈 Real-Time Stock Market Dashboard")

# Sidebar controls
with st.sidebar:
    tickers = st.text_input("Tickers (comma-separated)", value=",".join(DEFAULT_TICKERS)).upper().split(",")
    st.write("Click refresh button below to reload data.")

# Manual refresh button
if st.button("🔄 Refresh now"):
    st.rerun()

# Main layout
for t in tickers:
    st.subheader(f"{t} Price Chart")
    df = fetch_yahoo_chart(t, range_days=5, interval="1m")
    if df is None or df.empty:
        st.warning(f"No data for {t}")
        continue

    # Plot
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df["Datetime"], y=df["Close"], mode="lines", name="Close"))
    fig.update_layout(height=400, template="plotly_white", xaxis_title="Time (UTC)", yaxis_title="Price")
    st.plotly_chart(fig, use_container_width=True)

    # Latest price metric
    latest = df.iloc[-1]
    st.metric(label=f"{t} Last Price", value=f"{latest['Close']:.2f}")

st.caption(f"Last refresh: {dt.datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
