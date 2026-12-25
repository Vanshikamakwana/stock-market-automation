"""
Central configuration for the Stock Automation Project.
Edit the values below to customize which stocks are tracked,
alert thresholds, and email settings.
"""

import os

# ---------------------------------------------------------------
# STOCKS TO TRACK
# Use Yahoo Finance ticker symbols.
# Indian stocks (NSE) need a ".NS" suffix, e.g. "RELIANCE.NS", "TCS.NS"
# US stocks use plain tickers, e.g. "AAPL", "MSFT", "GOOGL"
# ---------------------------------------------------------------
TICKERS = [
    "RELIANCE.NS",
    "TCS.NS",
    "INFY.NS",
    "HDFCBANK.NS",
    "TATAMOTORS.NS",
]

# How many days of historical data to pull each run (used for ML features)
HISTORY_PERIOD = "6mo"      # yfinance period string: 1mo, 3mo, 6mo, 1y, 2y, 5y, max
HISTORY_INTERVAL = "1d"     # 1d = daily candles

# ---------------------------------------------------------------
# DATABASE
# ---------------------------------------------------------------
DB_PATH = os.path.join(os.path.dirname(__file__), "stock_data.db")

# ---------------------------------------------------------------
# ALERTS
# Trigger an alert if a stock's daily % change exceeds this value
# (positive or negative), e.g. 3.0 means +/-3%
# ---------------------------------------------------------------
PRICE_CHANGE_ALERT_THRESHOLD = 3.0

# ---------------------------------------------------------------
# EMAIL (used by alerts.py and report_generator.py)
# For Gmail: enable 2FA, then create an "App Password" and use that
# here instead of your normal password. Never commit real credentials.
# Set these as environment variables instead of hardcoding them:
#   export STOCK_BOT_EMAIL="you@gmail.com"
#   export STOCK_BOT_EMAIL_PASSWORD="your_app_password"
#   export STOCK_BOT_RECIPIENT="you@gmail.com"
# ---------------------------------------------------------------
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = os.environ.get("STOCK_BOT_EMAIL", "")
SENDER_PASSWORD = os.environ.get("STOCK_BOT_EMAIL_PASSWORD", "")
RECIPIENT_EMAIL = os.environ.get("STOCK_BOT_RECIPIENT", "")

# If no email credentials are set, the project still runs fully —
# alerts/reports will just print to console and save a local HTML file
# instead of emailing, so you can demo it without setting up SMTP.
EMAIL_ENABLED = bool(SENDER_EMAIL and SENDER_PASSWORD and RECIPIENT_EMAIL)

# ---------------------------------------------------------------
# ML MODEL
# ---------------------------------------------------------------
MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.joblib")
