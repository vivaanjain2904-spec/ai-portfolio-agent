"""
Feature engineering — turns raw OHLCV into features the ML model can learn from.
These are standard technical indicators traders have used for decades.
"""
import pandas as pd
import numpy as np


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Moving averages
    df["sma_10"] = df["close"].rolling(10).mean()
    df["sma_50"] = df["close"].rolling(50).mean()
    df["ema_12"] = df["close"].ewm(span=12).mean()
    df["ema_26"] = df["close"].ewm(span=26).mean()

    # MACD
    df["macd"] = df["ema_12"] - df["ema_26"]
    df["macd_signal"] = df["macd"].ewm(span=9).mean()

    # RSI (14-period)
    delta = df["close"].diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = -delta.clip(upper=0).rolling(14).mean()
    rs = gain / loss.replace(0, np.nan)
    df["rsi"] = 100 - (100 / (1 + rs))

    # Volatility & returns
    df["return_1d"] = df["close"].pct_change()
    df["return_5d"] = df["close"].pct_change(5)
    df["volatility_20d"] = df["return_1d"].rolling(20).std()

    # Volume
    df["volume_ratio"] = df["volume"] / df["volume"].rolling(20).mean()

    # Bollinger Bands
    mid = df["close"].rolling(20).mean()
    std = df["close"].rolling(20).std()
    df["bb_upper"] = mid + 2 * std
    df["bb_lower"] = mid - 2 * std
    df["bb_position"] = (df["close"] - df["bb_lower"]) / (df["bb_upper"] - df["bb_lower"])

    return df


FEATURE_COLS = [
    "sma_10", "sma_50", "ema_12", "ema_26",
    "macd", "macd_signal", "rsi",
    "return_1d", "return_5d", "volatility_20d",
    "volume_ratio", "bb_position",
]
