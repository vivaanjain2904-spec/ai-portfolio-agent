"""
Batch trainer — trains an ML model for every stock in the S&P 500.
Run this ONCE (or weekly to keep models fresh).

Takes ~20-40 minutes the first time. Saves all models to models/ folder.
"""
import time
from pathlib import Path
import warnings
warnings.filterwarnings("ignore")

from universe import load_sp500
from model import train_model, MODEL_DIR


def train_all(skip_existing: bool = True):
    tickers = load_sp500()
    print(f"Training models for {len(tickers)} stocks...")
    print(f"Skip existing: {skip_existing}")
    print("-" * 60)

    start = time.time()
    succeeded, failed, skipped = 0, 0, 0

    for i, ticker in enumerate(tickers, 1):
        model_path = MODEL_DIR / f"{ticker}.pkl"
        if skip_existing and model_path.exists():
            skipped += 1
            continue

        try:
            train_model(ticker, save=True)
            succeeded += 1
        except Exception as e:
            print(f"  [{i}/{len(tickers)}] {ticker} FAILED: {str(e)[:60]}")
            failed += 1

        # Progress update every 25 stocks
        if i % 25 == 0:
            elapsed = time.time() - start
            rate = i / elapsed
            eta = (len(tickers) - i) / rate if rate > 0 else 0
            print(f"  Progress: {i}/{len(tickers)} | "
                  f"ETA: {eta/60:.1f} min | "
                  f"Success: {succeeded}, Failed: {failed}, Skipped: {skipped}")

    print("-" * 60)
    print(f"Done in {(time.time()-start)/60:.1f} min")
    print(f"Success: {succeeded} | Failed: {failed} | Skipped: {skipped}")


if __name__ == "__main__":
    train_all(skip_existing=True)
