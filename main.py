"""
Main orchestrator — this is the agent loop.

Logic:
  For each stock in portfolio:
    1. Get current price
    2. Check hard rules (stop-loss / take-profit thresholds)
    3. Check ML signal (if enabled)
    4. If either triggers → alert + optionally execute trade

Run with: python main.py
"""
import time
from datetime import datetime
import config
from data_fetcher import get_current_price
from model import predict_drop_probability
from alerts import alert
from trader import execute_sell


def check_stock(ticker: str, settings: dict):
    price = get_current_price(ticker)
    buy_price = settings["buy_price"]
    pnl_pct = (price - buy_price) / buy_price

    reasons = []

    # Rule 1: Stop loss
    if pnl_pct <= -settings["stop_loss"]:
        reasons.append(f"stop-loss hit ({pnl_pct*100:+.1f}%)")

    # Rule 2: Take profit
    if pnl_pct >= settings["take_profit"]:
        reasons.append(f"take-profit hit ({pnl_pct*100:+.1f}%)")

    # Rule 3: ML signal
    if config.USE_ML_SIGNAL:
        drop_prob = predict_drop_probability(ticker)
        if drop_prob > config.ML_CONFIDENCE_THRESHOLD:
            reasons.append(f"ML model: {drop_prob*100:.0f}% chance of >3% drop")

    if reasons:
        msg = (f"🚨 SELL SIGNAL: {ticker} @ ${price:.2f} "
               f"(entry ${buy_price:.2f}, P&L {pnl_pct*100:+.1f}%)\n"
               f"Reasons: {'; '.join(reasons)}")
        alert(msg)
        execute_sell(ticker, settings["qty"])
    else:
        print(f"[{datetime.now():%H:%M:%S}] {ticker} ${price:.2f} ({pnl_pct*100:+.1f}%) — holding")


def run_agent():
    print("Starting AI portfolio agent...")
    print(f"Portfolio: {list(config.PORTFOLIO.keys())}")
    print(f"Auto-trade: {config.AUTO_TRADE} | ML signal: {config.USE_ML_SIGNAL}")
    print("-" * 60)

    while True:
        try:
            for ticker, settings in config.PORTFOLIO.items():
                check_stock(ticker, settings)
        except Exception as e:
            print(f"Error in loop: {e}")

        time.sleep(config.CHECK_INTERVAL)


if __name__ == "__main__":
    run_agent()
