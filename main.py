"""
MAIN ORCHESTRATOR

Runs the full pipeline in order:
  1. Fetch latest stock data -> store in SQLite
  2. Train/update ML model -> predict next-day direction
  3. Check alert thresholds -> email if breached
  4. Generate + send daily report

This is the single entry point you schedule with cron / Task Scheduler
(see README.md for exact scheduling commands).

Run manually:  python main.py
"""

import datetime
import traceback

import fetch_data
import ml_predict
import alerts
import report_generator


def main():
    start = datetime.datetime.now()
    print("=" * 60)
    print(f"Stock Automation Pipeline — run started {start}")
    print("=" * 60)

    try:
        print("\n[1/4] Fetching data...")
        fetch_data.run_pipeline()

        print("\n[2/4] Running ML predictions...")
        ml_predict.run_all()

        print("\n[3/4] Checking alerts...")
        alerts.check_alerts()

        print("\n[4/4] Generating report...")
        report_generator.run_report()

        elapsed = (datetime.datetime.now() - start).total_seconds()
        print(f"\nPipeline completed successfully in {elapsed:.1f}s.")

    except Exception:
        print("\nPIPELINE FAILED:")
        traceback.print_exc()
        raise


if __name__ == "__main__":
    main()
