"""
ML model — predicts whether a stock will drop >3% in the next 5 days.
Random Forest classifier. Start simple, iterate from there.

Why binary classification (not regression): predicting direction is easier than
predicting exact price, and that's what you care about for sell signals anyway.
"""
import pandas as pd
import numpy as np
import joblib
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import classification_report, roc_auc_score

from features import add_features, FEATURE_COLS
from data_fetcher import get_history

MODEL_DIR = Path("models")
MODEL_DIR.mkdir(exist_ok=True)


def make_labels(df: pd.DataFrame, horizon: int = 5, drop_threshold: float = -0.03) -> pd.DataFrame:
    """Label = 1 if the stock drops more than `drop_threshold` over the next `horizon` days."""
    df = df.copy()
    df["future_return"] = df["close"].shift(-horizon) / df["close"] - 1
    df["label"] = (df["future_return"] < drop_threshold).astype(int)
    return df


def train_model(ticker: str, save: bool = True):
    df = get_history(ticker, period="5y")
    df = add_features(df)
    df = make_labels(df)
    df = df.dropna()

    X = df[FEATURE_COLS]
    y = df["label"]

    # Time-series split — NEVER use regular train/test split on financial data
    # (causes look-ahead bias, your model will look great and fail live)
    tscv = TimeSeriesSplit(n_splits=5)
    scores = []
    model = RandomForestClassifier(n_estimators=200, max_depth=6, random_state=42)

    for train_idx, test_idx in tscv.split(X):
        X_tr, X_te = X.iloc[train_idx], X.iloc[test_idx]
        y_tr, y_te = y.iloc[train_idx], y.iloc[test_idx]
        model.fit(X_tr, y_tr)
        preds_proba = model.predict_proba(X_te)[:, 1]
        if len(set(y_te)) > 1:  # roc_auc needs both classes present
            scores.append(roc_auc_score(y_te, preds_proba))

    print(f"[{ticker}] ROC-AUC across folds: {np.mean(scores):.3f} ± {np.std(scores):.3f}")

    # Final fit on all data
    model.fit(X, y)

    if save:
        joblib.dump(model, MODEL_DIR / f"{ticker}.pkl")

    return model


def predict_drop_probability(ticker: str) -> float:
    """Returns probability that the stock will drop >3% in next 5 days."""
    model_path = MODEL_DIR / f"{ticker}.pkl"
    if not model_path.exists():
        print(f"No model for {ticker}, training now...")
        train_model(ticker)

    model = joblib.load(model_path)
    df = get_history(ticker, period="6mo")
    df = add_features(df).dropna()
    latest = df[FEATURE_COLS].iloc[[-1]]
    return float(model.predict_proba(latest)[0, 1])


if __name__ == "__main__":
    for ticker in ["AAPL", "MSFT", "NVDA"]:
        train_model(ticker)
        p = predict_drop_probability(ticker)
        print(f"{ticker}: {p*100:.1f}% chance of >3% drop in next 5 days")
