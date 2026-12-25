"""
Lightweight SQLite helper for storing OHLCV stock data.
Using SQLite keeps this project zero-setup (no database server needed),
while still demonstrating real SQL skills (schema design, upserts, queries).
"""

import sqlite3
import pandas as pd
from config import DB_PATH


SCHEMA = """
CREATE TABLE IF NOT EXISTS prices (
    ticker      TEXT NOT NULL,
    date        TEXT NOT NULL,
    open        REAL,
    high        REAL,
    low         REAL,
    close       REAL,
    volume      INTEGER,
    pct_change  REAL,
    PRIMARY KEY (ticker, date)
);

CREATE TABLE IF NOT EXISTS predictions (
    ticker      TEXT NOT NULL,
    run_date    TEXT NOT NULL,
    prediction  TEXT,       -- 'UP' or 'DOWN'
    confidence  REAL,
    PRIMARY KEY (ticker, run_date)
);

CREATE TABLE IF NOT EXISTS alerts_log (
    ticker      TEXT NOT NULL,
    date        TEXT NOT NULL,
    pct_change  REAL,
    message     TEXT,
    PRIMARY KEY (ticker, date)
);
"""


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    return conn


def init_db():
    conn = get_connection()
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()


def upsert_prices(df: pd.DataFrame):
    """
    df must have columns: ticker, date, open, high, low, close, volume, pct_change
    Uses INSERT OR REPLACE so re-running the pipeline is safe (idempotent).
    """
    conn = get_connection()
    cur = conn.cursor()
    rows = df[["ticker", "date", "open", "high", "low", "close", "volume", "pct_change"]].values.tolist()
    cur.executemany(
        """
        INSERT OR REPLACE INTO prices (ticker, date, open, high, low, close, volume, pct_change)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )
    conn.commit()
    conn.close()


def get_history(ticker: str, limit_days: int = None) -> pd.DataFrame:
    conn = get_connection()
    query = "SELECT * FROM prices WHERE ticker = ? ORDER BY date ASC"
    df = pd.read_sql_query(query, conn, params=(ticker,))
    conn.close()
    if limit_days:
        df = df.tail(limit_days)
    return df


def get_latest_row(ticker: str) -> pd.Series:
    df = get_history(ticker)
    if df.empty:
        return None
    return df.iloc[-1]


def save_prediction(ticker: str, run_date: str, prediction: str, confidence: float):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT OR REPLACE INTO predictions (ticker, run_date, prediction, confidence)
        VALUES (?, ?, ?, ?)
        """,
        (ticker, run_date, prediction, confidence),
    )
    conn.commit()
    conn.close()


def save_alert(ticker: str, date: str, pct_change: float, message: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT OR REPLACE INTO alerts_log (ticker, date, pct_change, message)
        VALUES (?, ?, ?, ?)
        """,
        (ticker, date, pct_change, message),
    )
    conn.commit()
    conn.close()


def get_all_tickers_latest() -> pd.DataFrame:
    conn = get_connection()
    query = """
        SELECT p.* FROM prices p
        INNER JOIN (
            SELECT ticker, MAX(date) as max_date FROM prices GROUP BY ticker
        ) latest
        ON p.ticker = latest.ticker AND p.date = latest.max_date
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df
