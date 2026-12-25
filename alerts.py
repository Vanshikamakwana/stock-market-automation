"""
Step 3: ALERT SYSTEM

Checks each ticker's latest daily % change against a threshold
(config.PRICE_CHANGE_ALERT_THRESHOLD). If breached, logs the alert
to the database and sends an email notification.

Run standalone: python alerts.py
"""

import datetime
import smtplib
from email.mime.text import MIMEText

from config import (
    TICKERS,
    PRICE_CHANGE_ALERT_THRESHOLD,
    SMTP_SERVER,
    SMTP_PORT,
    SENDER_EMAIL,
    SENDER_PASSWORD,
    RECIPIENT_EMAIL,
    EMAIL_ENABLED,
)
import db


def send_email(subject: str, body: str):
    if not EMAIL_ENABLED:
        print("  [EMAIL DISABLED] Would have sent:")
        print(f"  Subject: {subject}")
        print(f"  Body:\n{body}\n")
        return

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = SENDER_EMAIL
    msg["To"] = RECIPIENT_EMAIL

    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.sendmail(SENDER_EMAIL, [RECIPIENT_EMAIL], msg.as_string())
        print(f"  Email sent: {subject}")
    except Exception as e:
        print(f"  ERROR sending email: {e}")


def check_alerts():
    print("Checking price-change alerts...")
    today = datetime.date.today().strftime("%Y-%m-%d")
    triggered = []

    for ticker in TICKERS:
        latest = db.get_latest_row(ticker)
        if latest is None:
            continue

        pct = latest["pct_change"]
        if abs(pct) >= PRICE_CHANGE_ALERT_THRESHOLD:
            direction = "up" if pct > 0 else "down"
            message = f"{ticker} moved {direction} {abs(pct):.2f}% on {latest['date']} (close: {latest['close']})"
            db.save_alert(ticker, latest["date"], pct, message)
            triggered.append(message)
            print(f"  ALERT: {message}")

    if triggered:
        body = "The following stocks crossed your alert threshold today:\n\n" + "\n".join(triggered)
        send_email(f"Stock Alert: {len(triggered)} threshold(s) crossed ({today})", body)
    else:
        print("  No alerts triggered today.")

    return triggered


if __name__ == "__main__":
    check_alerts()
