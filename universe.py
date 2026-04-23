"""
Universe loader — fetches a large stock universe beyond just the S&P 500.

Sources:
  - S&P 500 (from Wikipedia, 503 tickers)
  - NASDAQ 100 (from Wikipedia, 100 tickers)
  - Popular Russell 1000 names (hardcoded list of high-interest stocks)
  - Custom tickers (your own additions)

Run this to refresh: python3 universe.py
"""
import pandas as pd
from pathlib import Path
from io import StringIO
import requests

UNIVERSE_FILE = Path("sp500_tickers.csv")  # kept same name for backward compat

# ===== Popular non-S&P 500 stocks worth tracking =====
# Recent IPOs, high-volume names, popular with retail/hedge funds
CUSTOM_TICKERS = [
    # Tech / AI
    "PLTR", "SNOW", "MDB", "DDOG", "CRWD", "NET", "ZS", "OKTA",
    "ARM", "SMCI", "ASTS", "IONQ", "RGTI",
    # Crypto-adjacent
    "COIN", "MSTR", "RIOT", "MARA", "HOOD",
    # Growth / Popular
    "RBLX", "U", "DKNG", "PINS", "ROKU", "SPOT", "AFRM", "SOFI",
    "RIVN", "LCID", "F", "GM",
    # Industrial / Defense
    "PATH", "GTLB", "S", "ZI", "TOST", "BILL",
    # Biotech / Specialty
    "MRNA", "BNTX", "REGN", "MRK",
    # International / ADRs
    "BABA", "NIO", "SE", "MELI", "TSM", "ASML",
]


def load_sp500_from_wiki() -> list[str]:
    url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
    headers = {"User-Agent": "Mozilla/5.0"}
    html = requests.get(url, headers=headers).text
    tables = pd.read_html(StringIO(html))
    tickers = tables[0]["Symbol"].tolist()
    return [t.replace(".", "-") for t in tickers]


def load_nasdaq100_from_wiki() -> list[str]:
    url = "https://en.wikipedia.org/wiki/Nasdaq-100"
    headers = {"User-Agent": "Mozilla/5.0"}
    html = requests.get(url, headers=headers).text
    tables = pd.read_html(StringIO(html))
    # NASDAQ-100 table layout varies; try common indices
    for i, t in enumerate(tables):
        cols = [c.lower() if isinstance(c, str) else str(c).lower() for c in t.columns]
        if "ticker" in cols or "symbol" in cols:
            col = "Ticker" if "Ticker" in t.columns else "Symbol"
            if col in t.columns:
                return [str(x).replace(".", "-") for x in t[col].tolist()]
    return []


def load_universe(refresh: bool = False) -> list[str]:
    """Returns merged, deduplicated list of all tickers."""
    if UNIVERSE_FILE.exists() and not refresh:
        return pd.read_csv(UNIVERSE_FILE)["ticker"].tolist()

    print("Building expanded universe...")

    all_tickers = set()

    # S&P 500
    try:
        sp = load_sp500_from_wiki()
        print(f"  S&P 500: +{len(sp)} tickers")
        all_tickers.update(sp)
    except Exception as e:
        print(f"  S&P 500 FAILED: {e}")

    # NASDAQ 100
    try:
        nq = load_nasdaq100_from_wiki()
        new_from_nq = [t for t in nq if t not in all_tickers]
        print(f"  NASDAQ 100: +{len(new_from_nq)} new tickers")
        all_tickers.update(nq)
    except Exception as e:
        print(f"  NASDAQ 100 FAILED: {e}")

    # Custom popular names
    new_custom = [t for t in CUSTOM_TICKERS if t not in all_tickers]
    print(f"  Custom (popular names): +{len(new_custom)} new tickers")
    all_tickers.update(CUSTOM_TICKERS)

    tickers = sorted(all_tickers)

    pd.DataFrame({"ticker": tickers}).to_csv(UNIVERSE_FILE, index=False)
    print(f"\n✓ Saved {len(tickers)} total tickers to {UNIVERSE_FILE}")
    return tickers


# Keep backward compat
def load_sp500(refresh: bool = False) -> list[str]:
    """Alias for load_universe — kept so older scripts keep working."""
    return load_universe(refresh=refresh)


if __name__ == "__main__":
    tickers = load_universe(refresh=True)
    print(f"\nFirst 20: {tickers[:20]}")
    print(f"Last 20: {tickers[-20:]}")
    print(f"\nTotal: {len(tickers)} tickers ready for screening")
