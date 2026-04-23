"""
Data fetcher — pulls market data.
Using yfinance because it's free and no API key needed.
For production switch to Polygon/Alpaca data (they're more reliable).
"""
import yfinance as yf
import pandas as pd


def get_current_price(ticker: str) -> float:
    """Latest close price. Note: yfinance data is ~15min delayed on free tier."""
    data = yf.Ticker(ticker).history(period="1d", interval="1m")
    if data.empty:
        raise ValueError(f"No data for {ticker}")
    return float(data["Close"].iloc[-1])


def get_history(ticker: str, period: str = "2y", interval: str = "1d") -> pd.DataFrame:
    """Historical OHLCV data. Used for training the ML model and backtesting."""
    df = yf.Ticker(ticker).history(period=period, interval=interval)
    df = df.reset_index()
    df.columns = [c.lower() for c in df.columns]
    return df


if __name__ == "__main__":
    # Quick test
    print(f"AAPL current: ${get_current_price('AAPL'):.2f}")
    print(get_history("AAPL", period="1mo").tail())
