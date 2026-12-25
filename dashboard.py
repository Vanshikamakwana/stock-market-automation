"""
Step 5: DASHBOARD

An interactive Streamlit dashboard that reads directly from the
SQLite database — since the pipeline runs on a schedule and keeps
writing new data, this dashboard always shows the latest state
without any manual refresh work.

Run with:  streamlit run dashboard.py
"""

import pandas as pd
import streamlit as st

import db
from config import TICKERS

st.set_page_config(page_title="Stock Automation Dashboard", layout="wide")

st.title("📈 Stock Automation Dashboard")
st.caption("Auto-updated by the scheduled data pipeline. Refresh the page after a scheduled run to see new data.")

# --- Latest snapshot table ---
st.subheader("Latest Snapshot")
latest_df = db.get_all_tickers_latest()

if latest_df.empty:
    st.warning("No data yet. Run `python fetch_data.py` first to populate the database.")
else:
    conn = db.get_connection()
    pred_df = pd.read_sql_query("""
        SELECT p1.ticker, p1.prediction, p1.confidence
        FROM predictions p1
        INNER JOIN (SELECT ticker, MAX(run_date) as max_date FROM predictions GROUP BY ticker) p2
        ON p1.ticker = p2.ticker AND p1.run_date = p2.max_date
    """, conn)
    conn.close()

    merged = latest_df.merge(pred_df, on="ticker", how="left")
    display_df = merged[["ticker", "date", "close", "pct_change", "prediction", "confidence"]]
    display_df.columns = ["Ticker", "Date", "Close", "% Change", "Prediction", "Confidence"]
    st.dataframe(display_df, use_container_width=True)

# --- Per-ticker chart ---
st.subheader("Price History")
selected = st.selectbox("Choose a stock", TICKERS)

history = db.get_history(selected)
if not history.empty:
    history["date"] = pd.to_datetime(history["date"])
    col1, col2 = st.columns([3, 1])

    with col1:
        st.line_chart(history.set_index("date")["close"], use_container_width=True)

    with col2:
        latest_row = history.iloc[-1]
        st.metric(
            label=f"{selected} latest close",
            value=f"{latest_row['close']}",
            delta=f"{latest_row['pct_change']:+.2f}%",
        )
else:
    st.info("No history for this ticker yet.")

# --- Alerts log ---
st.subheader("Recent Alerts")
conn = db.get_connection()
alerts_df = pd.read_sql_query("SELECT * FROM alerts_log ORDER BY date DESC LIMIT 20", conn)
conn.close()

if alerts_df.empty:
    st.write("No alerts triggered yet.")
else:
    st.dataframe(alerts_df, use_container_width=True)
