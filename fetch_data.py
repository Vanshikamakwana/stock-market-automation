"""
Step 1 of the pipeline: EXTRACT + TRANSFORM + LOAD

- Extract: pull OHLCV data for each ticker from Yahoo Finance (yfinance)
- Transform: clean column names, compute daily % change
- Load: upsert into SQLite (db.py)

Run standalone:  python fetch_data.py
"""

import sys
import pandas as pd
import yfinance as yf

from config import TICKERS, HISTORY_PERIOD, HISTORY_INTERVAL
import db


def fetch_ticker_data(ticker: str) -> pd.DataFrame:
    """Download historical OHLCV data for one ticker and clean it up."""
    print(f"  Fetching {ticker} ...")
    raw = yf.download(
        ticker,
        period=HISTORY_PERIOD,
        interval=HISTORY_INTERVAL,
        progress=False,
        auto_adjust=True,
    )

    if raw.empty:
        print(f"  WARNING: no data returned for {ticker} (check ticker symbol / network).")
        return pd.DataFrame()

    # yfinance sometimes returns MultiIndex columns for a single ticker download
    if isinstance(raw.columns, pd.MultiIndex):
        raw.columns = raw.columns.get_level_values(0)

    raw = raw.reset_index()
    raw.columns = [str(c).lower() for c in raw.columns]

    df = pd.DataFrame({
        "ticker": ticker,
        "date": raw["date"].dt.strftime("%Y-%m-%d"),
        "open": raw["open"].round(2),
        "high": raw["high"].round(2),
        "low": raw["low"].round(2),
        "close": raw["close"].round(2),
        "volume": raw["volume"].astype("int64"),
    })

    # Daily % change vs previous close — used for alerts + ML features
    df["pct_change"] = (df["close"].pct_change() * 100).round(2)
    df["pct_change"] = df["pct_change"].fillna(0.0)

    return df


def run_pipeline():
    print("Starting stock data pipeline...")
    db.init_db()

    all_frames = []
    for ticker in TICKERS:
        try:
            df = fetch_ticker_data(ticker)
            if not df.empty:
                all_frames.append(df)
        except Exception as e:
            print(f"  ERROR fetching {ticker}: {e}")

    if not all_frames:
        print("No data fetched for any ticker. Aborting.")
        sys.exit(1)

    combined = pd.concat(all_frames, ignore_index=True)
    db.upsert_prices(combined)
    print(f"Done. Stored {len(combined)} rows across {len(all_frames)} tickers in {db.DB_PATH if hasattr(db,'DB_PATH') else 'stock_data.db'}.")
    return combined


if __name__ == "__main__":
    run_pipeline()
