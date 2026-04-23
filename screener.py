"""
Screener — scans the S&P 500 universe, runs ML model on each stock,
produces ranked "Top Buy" and "Top Sell" lists.

This is what generates daily ideas for you. Run it once per day,
ideally before the market opens.
"""
import pandas as pd
import joblib
import warnings
warnings.filterwarnings("ignore")

from datetime import datetime
from pathlib import Path
from universe import load_sp500
from data_fetcher import get_history
from features import add_features, FEATURE_COLS
from model import MODEL_DIR

OUTPUT_DIR = Path("screener_results")
OUTPUT_DIR.mkdir(exist_ok=True)


def screen_stock(ticker: str) -> dict | None:
    """Run the model on one stock, return its signal or None if fails."""
    model_path = MODEL_DIR / f"{ticker}.pkl"
    if not model_path.exists():
        return None

    try:
        model = joblib.load(model_path)
        df = get_history(ticker, period="6mo")
        df = add_features(df).dropna()
        if df.empty:
            return None

        latest = df[FEATURE_COLS].iloc[[-1]]
        drop_prob = float(model.predict_proba(latest)[0, 1])

        # Also capture context
        price = float(df["close"].iloc[-1])
        return_1m = float(df["close"].iloc[-1] / df["close"].iloc[-21] - 1)
        rsi = float(df["rsi"].iloc[-1])

        return {
            "ticker": ticker,
            "price": price,
            "drop_probability": drop_prob,
            "upside_score": 1 - drop_prob,  # simple inverse
            "return_1m": return_1m,
            "rsi": rsi,
        }
    except Exception:
        return None


def run_screener(top_n: int = 10):
    tickers = load_sp500()
    print(f"Screening {len(tickers)} stocks...")

    results = []
    for i, ticker in enumerate(tickers, 1):
        r = screen_stock(ticker)
        if r:
            results.append(r)
        if i % 50 == 0:
            print(f"  Processed {i}/{len(tickers)} | Valid signals: {len(results)}")

    df = pd.DataFrame(results)
    if df.empty:
        print("No results. Run train_all.py first.")
        return

    # Rank
    sells = df.sort_values("drop_probability", ascending=False).head(top_n)
    buys = df.sort_values("upside_score", ascending=False).head(top_n)

    # Save
    date_str = datetime.now().strftime("%Y-%m-%d")
    df.to_csv(OUTPUT_DIR / f"screen_{date_str}.csv", index=False)

    # Print
    print("\n" + "=" * 70)
    print(f"SCREENING RESULTS — {date_str}")
    print("=" * 70)

    print(f"\n🔴 TOP {top_n} AT RISK (high drop probability)")
    print(f"{'Ticker':<8}{'Price':>10}{'DropProb':>12}{'1M Return':>12}{'RSI':>8}")
    print("-" * 60)
    for _, r in sells.iterrows():
        print(f"{r['ticker']:<8}${r['price']:>8.2f}"
              f"{r['drop_probability']*100:>10.1f}%"
              f"{r['return_1m']*100:>10.1f}%"
              f"{r['rsi']:>8.1f}")

    print(f"\n🟢 TOP {top_n} OPPORTUNITIES (low drop probability)")
    print(f"{'Ticker':<8}{'Price':>10}{'DropProb':>12}{'1M Return':>12}{'RSI':>8}")
    print("-" * 60)
    for _, r in buys.iterrows():
        print(f"{r['ticker']:<8}${r['price']:>8.2f}"
              f"{r['drop_probability']*100:>10.1f}%"
              f"{r['return_1m']*100:>10.1f}%"
              f"{r['rsi']:>8.1f}")

    print("\n" + "=" * 70)
    print(f"Full results saved to: screener_results/screen_{date_str}.csv")
    print("=" * 70)


if __name__ == "__main__":
    run_screener(top_n=10)
