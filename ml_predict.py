"""
Step 2: ML PREDICTION


Trains a simple classification model per ticker to predict whether
the NEXT trading day's close will go UP or DOWN, based on engineered
features from recent price history (moving averages, momentum, volume).

This is intentionally a simple, explainable model (Random Forest) —
the point for a portfolio project is demonstrating the full pipeline
(feature engineering -> train -> predict -> log to DB), not chasing
state-of-the-art accuracy. Stock prediction is inherently noisy;
treat the output as a directional signal, not financial advice.

Run standalone: python ml_predict.py
"""

import datetime
import warnings
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

from config import TICKERS
import db

warnings.filterwarnings("ignore")


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """Engineer simple technical-indicator features from OHLCV history."""
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)

    df["ma5"] = df["close"].rolling(5).mean()
    df["ma10"] = df["close"].rolling(10).mean()
    df["momentum"] = df["close"] - df["close"].shift(5)
    df["volatility"] = df["close"].rolling(5).std()
    df["volume_change"] = df["volume"].pct_change() * 100

    # Target: did the NEXT day's close go up (1) or down (0)?
    df["target"] = (df["close"].shift(-1) > df["close"]).astype(int)

    feature_cols = ["pct_change", "ma5", "ma10", "momentum", "volatility", "volume_change"]
    df[feature_cols] = df[feature_cols].replace([float("inf"), float("-inf")], float("nan"))
    df = df.dropna(subset=feature_cols)  # drop early rows without enough history, or inf rows
    return df, feature_cols


def train_and_predict(ticker: str):
    history = db.get_history(ticker)
    if history.empty or len(history) < 30:
        print(f"  Skipping {ticker}: not enough history yet (need 30+ days).")
        return None

    df, feature_cols = build_features(history)

    # The most recent row has no target (we don't know tomorrow yet) — that's what we predict
    predict_row = df.iloc[[-1]]
    train_df = df.iloc[:-1].dropna(subset=["target"])

    if len(train_df) < 20:
        print(f"  Skipping {ticker}: not enough labeled rows to train yet.")
        return None

    X = train_df[feature_cols]
    y = train_df["target"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, shuffle=False  # no shuffle: preserve time order
    )

    model = RandomForestClassifier(n_estimators=200, max_depth=5, random_state=42)
    model.fit(X_train, y_train)

    acc = accuracy_score(y_test, model.predict(X_test)) if len(X_test) > 0 else float("nan")

    pred = model.predict(predict_row[feature_cols])[0]
    proba = model.predict_proba(predict_row[feature_cols])[0]
    confidence = round(max(proba) * 100, 1)
    direction = "UP" if pred == 1 else "DOWN"

    run_date = datetime.date.today().strftime("%Y-%m-%d")
    db.save_prediction(ticker, run_date, direction, confidence)

    print(f"  {ticker}: predicted {direction} tomorrow (confidence {confidence}%, backtest accuracy {acc:.1%})")
    return {"ticker": ticker, "direction": direction, "confidence": confidence, "backtest_accuracy": acc}


def run_all():
    print("Running ML predictions...")
    results = []
    for ticker in TICKERS:
        r = train_and_predict(ticker)
        if r:
            results.append(r)
    return results


if __name__ == "__main__":
    run_all()
