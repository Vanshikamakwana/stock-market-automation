# 📈 Stock Market Automation Pipeline

An end-to-end automated pipeline that fetches daily stock data, stores it in a
database, predicts next-day price direction with machine learning, sends
alerts on big price moves, emails a daily summary report, and visualizes
everything on a live dashboard — all on a schedule, with no manual work.

Built for a data analyst portfolio: it demonstrates ETL, SQL, ML, automation,
and dashboarding in one project.

## What it does

| Component | File | What it does |
|---|---|---|
| **Data pipeline (ETL)** | `fetch_data.py` | Pulls OHLCV data from Yahoo Finance, cleans it, loads it into SQLite |
| **ML prediction** | `ml_predict.py` | Trains a Random Forest per stock to predict next-day UP/DOWN |
| **Alert system** | `alerts.py` | Emails you when a stock moves beyond a % threshold |
| **Report generator** | `report_generator.py` | Emails a daily HTML summary with prices + predictions |
| **Dashboard** | `dashboard.py` | Live Streamlit dashboard — charts, latest snapshot, alert log |
| **Orchestrator** | `main.py` | Runs steps 1–4 in order — this is what you schedule |

## Setup

```bash
pip install -r requirements.txt
```

Edit `config.py` to set:
- `TICKERS` — which stocks to track (Indian NSE stocks need a `.NS` suffix, e.g. `RELIANCE.NS`)
- `PRICE_CHANGE_ALERT_THRESHOLD` — % move that triggers an alert

### Email (optional)

Alerts and reports work without email setup — they'll print to console /
save an HTML file locally so you can demo the project immediately.

To enable real emails (Gmail example):
1. Turn on 2-Factor Authentication on your Google account
2. Generate an **App Password**: Google Account → Security → App Passwords
3. Set environment variables before running:

```bash
export STOCK_BOT_EMAIL="youraddress@gmail.com"
export STOCK_BOT_EMAIL_PASSWORD="your_16_char_app_password"
export STOCK_BOT_RECIPIENT="youraddress@gmail.com"
```

## Running it manually

```bash
python main.py
```

This runs fetch → predict → alert → report in sequence. First run will be
slow-ish (training the model); later runs are fast since data just appends.

## Running the dashboard

```bash
streamlit run dashboard.py
```

Opens a browser tab with live charts, the latest snapshot table, and the
alert log — reading straight from the SQLite database the pipeline fills.

## Automating it (the whole point!)

### Linux / macOS — cron

```bash
crontab -e
```

Add a line to run every weekday at 6 PM (after market close):

```
0 18 * * 1-5 cd /full/path/to/stock_automation && /usr/bin/python3 main.py >> pipeline.log 2>&1
```

### Windows — Task Scheduler

1. Open **Task Scheduler** → Create Basic Task
2. Trigger: Daily, set your preferred time
3. Action: **Start a program**
   - Program: `python.exe` (or full path, e.g. `C:\Python311\python.exe`)
   - Arguments: `main.py`
   - Start in: `C:\full\path\to\stock_automation`
4. Finish — it'll now run automatically every day

### Cloud option (looks great on a resume)

Instead of a local scheduler, you can run this as a **GitHub Actions**
workflow (`.github/workflows/daily.yml`) on a cron schedule, storing
`STOCK_BOT_EMAIL` etc. as GitHub Secrets — this way it runs even when your
laptop is off, and shows cloud/CI automation experience.

## Project structure

```
stock_automation/
├── config.py             # tickers, thresholds, email settings
├── db.py                 # SQLite schema + helper functions
├── fetch_data.py         # ETL: pull + clean + load stock data
├── ml_predict.py         # feature engineering + Random Forest prediction
├── alerts.py             # threshold checks + email alerts
├── report_generator.py   # daily HTML report + email
├── dashboard.py          # Streamlit live dashboard
├── main.py               # orchestrator — schedule this one
└── requirements.txt
```

## Notes & honest caveats

- Stock price prediction is inherently noisy — the ML model here is meant to
  **demonstrate the pipeline**, not to be a trading signal you should act on.
  Report backtest accuracy honestly if you talk about this in an interview.
- The DB starts empty — predictions and backtest accuracy improve in quality
  as more days of data accumulate (30+ days recommended before the model
  output is meaningful).
- `yfinance` pulls free, unofficial data — fine for a portfolio project, not
  for production trading systems.

## Resume bullet point ideas

- *"Built an automated end-to-end stock data pipeline (Python, SQLite,
  scikit-learn) that fetches daily market data, trains a classification
  model for next-day price direction, and delivers alerts/reports via
  scheduled email — fully automated with cron/Task Scheduler."*
- *"Designed a live Streamlit dashboard reading from a SQL database populated
  by a scheduled ETL job, reducing manual reporting effort to zero."*
