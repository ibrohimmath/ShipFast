"""T10: the pipeline.

python -m shipfast.main --data data --out out --api-url http://localhost:8000 --api-key dev-key [--dsn ...]
"""

from __future__ import annotations

import argparse
import sys

from .cleaning import run_cleaning, read_carrier_and_cities
from .events import run_events, delivery_metrics
from .report import carrier_report
from .api import ApiClient
import datetime as dt


def main(argv=None) -> int:
    # ap = argparse.ArgumentParser()
    # ap.add_argument("--data", required=True)
    # ap.add_argument("--out", required=True)
    # ap.add_argument("--api-url", required=True)
    # ap.add_argument("--api-key", required=True)
    # ap.add_argument("--dsn", help="optional: also load the clean shipments into PostgreSQL")
    # a = ap.parse_args(argv)
    # raise NotImplementedError("T10: read, clean, read events, metrics, report, customers; write the 5 output files")

    clean, rejects = run_cleaning()
    events, stats = run_events()
    metrics = delivery_metrics(clean, events)
    carriers, cities = read_carrier_and_cities()

    client = ApiClient("http://localhost:8000", api_key="dev-key", timeout=2000)

    # print(clean, metrics, carriers, client.get_rate)
    # print(clean.columns)
    # print(metrics.columns)
    # print(carriers)

    carrier_report(clean, metrics, carriers, get_rate=client.get_rate)

    # client.get_json("/customers?page=1")
    # client.get_json("/rates?date=2026-12-11")

    # client.get_rates(dt.date(2027, 12, 1))
    # client.get_rate(dt.date(2026, 12, 11), "UZS")
    # client.get_all_customers()

    return 0


if __name__ == "__main__":
    sys.exit(main())
