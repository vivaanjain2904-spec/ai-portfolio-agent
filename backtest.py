"""
Backtest — simulate the strategy on historical data.
RULE: never run a strategy live until it backtests profitably with realistic costs.

This is a simplified backtest. For production use `vectorbt` or `backtesting.py`
which handle slippage, commissions, and multi-asset portfolios properly.
"""
import pandas as pd
import numpy as np
from features import add_features, FEATURE_COLS
from model import make_labels, MODEL_DIR
from data_fetcher import get_history
import joblib


def backtest(ticker: str, initial_capital: float = 10000, ml_threshold: float = 0.65):
    df = get_history(ticker, period="5y")
    df = add_features(df).dropna().reset_index(drop=True)

    model_path = MODEL_DIR / f"{ticker}.pkl"
    if not model_path.exists():
        from model import train_model
        train_model(ticker)
    model = joblib.load(model_path)

    df["drop_prob"] = model.predict_proba(df[FEATURE_COLS])[:, 1]

    # Strategy: buy and hold, sell when ML says >65% drop probability, re-enter when <40%
    cash = initial_capital
    shares = initial_capital / df["close"].iloc[0]  # start fully invested
    cash = 0
    trades = []

    for i in range(1, len(df)):
        price = df["close"].iloc[i]
        prob = df["drop_prob"].iloc[i]

        # Sell signal
        if shares > 0 and prob > ml_threshold:
            cash = shares * price
            trades.append({"date": df["date"].iloc[i], "action": "SELL",
                          "price": price, "prob": prob})
            shares = 0

        # Re-entry signal
        elif cash > 0 and prob < 0.40:
            shares = cash / price
            trades.append({"date": df["date"].iloc[i], "action": "BUY",
                          "price": price, "prob": prob})
            cash = 0

    final_value = cash + shares * df["close"].iloc[-1]
    strategy_return = (final_value / initial_capital - 1) * 100
    buyhold_return = (df["close"].iloc[-1] / df["close"].iloc[0] - 1) * 100

    print(f"\n===== {ticker} Backtest =====")
    print(f"Period:         {df['date'].iloc[0].date()} → {df['date'].iloc[-1].date()}")
    print(f"Strategy:       {strategy_return:+.1f}%")
    print(f"Buy & Hold:     {buyhold_return:+.1f}%")
    print(f"Alpha:          {strategy_return - buyhold_return:+.1f}%")
    print(f"Trades:         {len(trades)}")

    return {"strategy": strategy_return, "buyhold": buyhold_return, "trades": trades}


if __name__ == "__main__":
    for ticker in ["AAPL", "MSFT", "NVDA"]:
        backtest(ticker)
