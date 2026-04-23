"""
Streamlit dashboard — web UI for the AI portfolio agent.

Run locally:
    streamlit run dashboard.py

Opens a browser tab at http://localhost:8501
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import joblib
from pathlib import Path
from datetime import datetime
import warnings
warnings.filterwarnings("ignore")

import config
from data_fetcher import get_current_price, get_history
from features import add_features, FEATURE_COLS
from model import MODEL_DIR, predict_drop_probability

# ===== Page config =====
st.set_page_config(
    page_title="AI Portfolio Agent",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ===== Custom CSS for a clean look =====
st.markdown("""
<style>
    .main {padding-top: 1rem;}
    .stMetric {background-color: #1e1e1e; padding: 15px; border-radius: 10px;}
    .metric-positive {color: #00c853;}
    .metric-negative {color: #ff5252;}
    h1 {color: #fafafa;}
    .stDataFrame {font-size: 14px;}
</style>
""", unsafe_allow_html=True)

# ===== Header =====
st.title("📈 AI Portfolio Agent")
st.caption("Real-time monitoring • ML-driven screening • Backtesting")

# ===== Sidebar =====
st.sidebar.header("⚙️ Settings")
st.sidebar.info(f"**Auto-trade:** {'ON ⚠️' if config.AUTO_TRADE else 'OFF (alerts only)'}")
st.sidebar.info(f"**ML signal:** {'ON' if config.USE_ML_SIGNAL else 'OFF'}")
st.sidebar.info(f"**Check interval:** {config.CHECK_INTERVAL}s")
st.sidebar.markdown("---")
st.sidebar.caption(f"Last refresh: {datetime.now().strftime('%H:%M:%S')}")
if st.sidebar.button("🔄 Refresh data"):
    st.cache_data.clear()
    st.rerun()


# ===== Cached data functions =====
@st.cache_data(ttl=60)
def load_portfolio_snapshot():
    rows = []
    for ticker, settings in config.PORTFOLIO.items():
        try:
            price = get_current_price(ticker)
            pnl = (price - settings["buy_price"]) / settings["buy_price"]
            pnl_dollar = (price - settings["buy_price"]) * settings["qty"]

            status = "🟢 Holding"
            if pnl <= -settings["stop_loss"]:
                status = "🔴 STOP-LOSS"
            elif pnl >= settings["take_profit"]:
                status = "🟡 TAKE-PROFIT"

            rows.append({
                "Ticker": ticker,
                "Qty": settings["qty"],
                "Buy Price": settings["buy_price"],
                "Current": price,
                "P&L %": pnl * 100,
                "P&L $": pnl_dollar,
                "Stop-loss": -settings["stop_loss"] * 100,
                "Take-profit": settings["take_profit"] * 100,
                "Status": status,
            })
        except Exception as e:
            rows.append({
                "Ticker": ticker, "Qty": settings["qty"],
                "Buy Price": settings["buy_price"], "Current": None,
                "P&L %": None, "P&L $": None,
                "Stop-loss": None, "Take-profit": None,
                "Status": f"Error: {str(e)[:30]}",
            })
    return pd.DataFrame(rows)


@st.cache_data(ttl=300)
def load_screener_results():
    results_dir = Path("screener_results")
    if not results_dir.exists():
        return None
    files = sorted(results_dir.glob("screen_*.csv"))
    if not files:
        return None
    df = pd.read_csv(files[-1])
    df["date"] = files[-1].stem.replace("screen_", "")
    return df


@st.cache_data(ttl=600)
def load_history_for_backtest(ticker: str):
    return get_history(ticker, period="2y")


# ===== Tabs =====
tab1, tab2, tab3 = st.tabs(["💼 Portfolio", "🔍 Screener", "📊 Backtest"])

# ================= TAB 1: PORTFOLIO =================
with tab1:
    st.subheader("Live Portfolio Monitor")

    portfolio_df = load_portfolio_snapshot()

    # Summary metrics up top
    valid = portfolio_df.dropna(subset=["P&L $"])
    if not valid.empty:
        total_value = (valid["Current"] * valid["Qty"]).sum()
        total_cost = (valid["Buy Price"] * valid["Qty"]).sum()
        total_pnl = total_value - total_cost
        total_pnl_pct = (total_pnl / total_cost) * 100 if total_cost else 0
        winners = (valid["P&L %"] > 0).sum()
        losers = (valid["P&L %"] < 0).sum()

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Portfolio Value", f"${total_value:,.2f}")
        c2.metric("Total P&L", f"${total_pnl:+,.2f}", f"{total_pnl_pct:+.2f}%")
        c3.metric("Winners", f"{winners}")
        c4.metric("Losers", f"{losers}")

    st.markdown("---")

    # Styled dataframe
    def color_pnl(val):
        if pd.isna(val):
            return ""
        color = "#00c853" if val > 0 else "#ff5252" if val < 0 else "#888"
        return f"color: {color}; font-weight: bold"

    styled = portfolio_df.style.format({
        "Buy Price": "${:.2f}",
        "Current": "${:.2f}",
        "P&L %": "{:+.2f}%",
        "P&L $": "${:+,.2f}",
        "Stop-loss": "{:.1f}%",
        "Take-profit": "{:.1f}%",
    }, na_rep="—").map(color_pnl, subset=["P&L %", "P&L $"])

    st.dataframe(styled, use_container_width=True, hide_index=True)

    st.caption("Prices auto-refresh every 60 seconds. Click 🔄 Refresh in the sidebar to force an update.")


# ================= TAB 2: SCREENER =================
with tab2:
    st.subheader("S&P 500 Screener")

    screener_df = load_screener_results()

    if screener_df is None:
        st.warning("No screener results found. Run `python3 screener.py` in Terminal to generate today's rankings.")
    else:
        st.caption(f"Results from: **{screener_df['date'].iloc[0]}** · {len(screener_df)} stocks scanned")

        # Convert to percentage display
        display_df = screener_df.copy()
        display_df["drop_probability"] = display_df["drop_probability"] * 100
        display_df["return_1m"] = display_df["return_1m"] * 100

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 🔴 Top 10 At-Risk")
            st.caption("Highest predicted drop probability")
            top_sells = display_df.nlargest(10, "drop_probability")[
                ["ticker", "price", "drop_probability", "return_1m", "rsi"]
            ].rename(columns={
                "ticker": "Ticker",
                "price": "Price",
                "drop_probability": "Drop Prob",
                "return_1m": "1M Return",
                "rsi": "RSI",
            })
            st.dataframe(
                top_sells.style.format({
                    "Price": "${:.2f}",
                    "Drop Prob": "{:.1f}%",
                    "1M Return": "{:+.1f}%",
                    "RSI": "{:.1f}",
                }).background_gradient(subset=["Drop Prob"], cmap="Reds"),
                use_container_width=True,
                hide_index=True,
            )

        with col2:
            st.markdown("### 🟢 Top 10 Opportunities")
            st.caption("Lowest predicted drop probability")
            top_buys = display_df.nsmallest(10, "drop_probability")[
                ["ticker", "price", "drop_probability", "return_1m", "rsi"]
            ].rename(columns={
                "ticker": "Ticker",
                "price": "Price",
                "drop_probability": "Drop Prob",
                "return_1m": "1M Return",
                "rsi": "RSI",
            })
            st.dataframe(
                top_buys.style.format({
                    "Price": "${:.2f}",
                    "Drop Prob": "{:.1f}%",
                    "1M Return": "{:+.1f}%",
                    "RSI": "{:.1f}",
                }).background_gradient(subset=["Drop Prob"], cmap="Greens_r"),
                use_container_width=True,
                hide_index=True,
            )

        st.markdown("---")
        st.markdown("### Full universe")
        search = st.text_input("Search ticker:", placeholder="e.g., AAPL")
        full_df = display_df[["ticker", "price", "drop_probability", "return_1m", "rsi"]].rename(
            columns={"ticker": "Ticker", "price": "Price",
                     "drop_probability": "Drop Prob", "return_1m": "1M Return", "rsi": "RSI"}
        ).sort_values("Drop Prob", ascending=False)
        if search:
            full_df = full_df[full_df["Ticker"].str.contains(search.upper(), na=False)]
        st.dataframe(
            full_df.style.format({
                "Price": "${:.2f}", "Drop Prob": "{:.1f}%",
                "1M Return": "{:+.1f}%", "RSI": "{:.1f}",
            }),
            use_container_width=True,
            hide_index=True,
            height=400,
        )


# ================= TAB 3: BACKTEST =================
with tab3:
    st.subheader("Strategy Backtest")
    st.caption("Compare the AI strategy vs buy-and-hold on any S&P 500 stock.")

    col_a, col_b = st.columns([1, 3])
    with col_a:
        default_tickers = list(config.PORTFOLIO.keys())[:5]
        ticker = st.selectbox("Pick a stock:", default_tickers + ["AAPL", "MSFT", "NVDA", "GOOGL", "AMZN"])
        ml_thresh = st.slider("ML sell threshold", 0.50, 0.90, 0.65, 0.05,
                              help="Model confidence needed to trigger a sell signal")
        run_bt = st.button("▶️ Run Backtest", type="primary")

    with col_b:
        if run_bt:
            with st.spinner(f"Backtesting {ticker}..."):
                model_path = MODEL_DIR / f"{ticker}.pkl"
                if not model_path.exists():
                    st.error(f"No trained model for {ticker}. Run `python3 train_all.py` first.")
                else:
                    model = joblib.load(model_path)
                    df = load_history_for_backtest(ticker)
                    df = add_features(df).dropna().reset_index(drop=True)
                    df["drop_prob"] = model.predict_proba(df[FEATURE_COLS])[:, 1]

                    # Simulate
                    initial = 10000
                    shares = initial / df["close"].iloc[0]
                    cash = 0
                    equity = []
                    for i in range(len(df)):
                        price = df["close"].iloc[i]
                        prob = df["drop_prob"].iloc[i]
                        if shares > 0 and prob > ml_thresh:
                            cash = shares * price; shares = 0
                        elif cash > 0 and prob < 0.40:
                            shares = cash / price; cash = 0
                        equity.append(cash + shares * price)

                    df["equity"] = equity
                    df["buyhold"] = initial * (df["close"] / df["close"].iloc[0])

                    strat_ret = (equity[-1] / initial - 1) * 100
                    bh_ret = (df["buyhold"].iloc[-1] / initial - 1) * 100
                    alpha = strat_ret - bh_ret

                    m1, m2, m3 = st.columns(3)
                    m1.metric("Strategy Return", f"{strat_ret:+.1f}%")
                    m2.metric("Buy & Hold", f"{bh_ret:+.1f}%")
                    m3.metric("Alpha", f"{alpha:+.1f}%",
                              delta_color="normal" if alpha >= 0 else "inverse")

                    fig = go.Figure()
                    fig.add_trace(go.Scatter(
                        x=df["date"], y=df["equity"],
                        name="AI Strategy", line=dict(color="#00c853", width=2),
                    ))
                    fig.add_trace(go.Scatter(
                        x=df["date"], y=df["buyhold"],
                        name="Buy & Hold", line=dict(color="#888", width=2, dash="dash"),
                    ))
                    fig.update_layout(
                        title=f"{ticker} — $10,000 initial, {len(df)} trading days",
                        xaxis_title="Date",
                        yaxis_title="Portfolio Value ($)",
                        template="plotly_dark",
                        height=500,
                        hovermode="x unified",
                    )
                    st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Pick a stock on the left and hit **Run Backtest**.")

# ===== Footer =====
st.markdown("---")
st.caption(
    "⚠️ **Disclaimer:** This is a research/educational project. "
    "Backtests have inherent biases (survivorship, look-ahead, no transaction costs). "
    "Not investment advice."
)
