"""
Universe loader — fetches the current S&P 500 list from Wikipedia.
Saves it locally so we don't have to re-fetch every run.
"""
import pandas as pd
from pathlib import Path

UNIVERSE_FILE = Path("sp500_tickers.csv")


def load_sp500(refresh: bool = False) -> list[str]:
    """Returns a list of ~500 S&P 500 tickers."""
    if UNIVERSE_FILE.exists() and not refresh:
        return pd.read_csv(UNIVERSE_FILE)["ticker"].tolist()

    print("Fetching S&P 500 list from Wikipedia...")
    url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
    import requests
    from io import StringIO
    headers = {"User-Agent": "Mozilla/5.0"}
    html = requests.get(url, headers=headers).text
    tables = pd.read_html(StringIO(html))
    df = tables[0]
    tickers = df["Symbol"].tolist()

    # Clean tickers (some have dots like BRK.B which yfinance wants as BRK-B)
    tickers = [t.replace(".", "-") for t in tickers]

    pd.DataFrame({"ticker": tickers}).to_csv(UNIVERSE_FILE, index=False)
    print(f"Saved {len(tickers)} tickers to {UNIVERSE_FILE}")
    return tickers


if __name__ == "__main__":
    tickers = load_sp500(refresh=True)
    print(f"Loaded {len(tickers)} tickers")
    print(f"First 10: {tickers[:10]}")
