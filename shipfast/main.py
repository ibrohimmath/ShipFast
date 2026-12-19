"""T10: the pipeline.

python -m shipfast.main --data data --out out --api-url http://localhost:8000 --api-key dev-key [--dsn ...]
"""

from __future__ import annotations

import argparse
import sys

from .cleaning import run_cleaning
from .events import run_events, delivery_metrics
from .api import ApiClient
import asyncio
import datetime as dt


async def main(argv=None) -> int:
    # ap = argparse.ArgumentParser()
    # ap.add_argument("--data", required=True)
    # ap.add_argument("--out", required=True)
    # ap.add_argument("--api-url", required=True)
    # ap.add_argument("--api-key", required=True)
    # ap.add_argument("--dsn", help="optional: also load the clean shipments into PostgreSQL")
    # a = ap.parse_args(argv)
    # raise NotImplementedError("T10: read, clean, read events, metrics, report, customers; write the 5 output files")

    # clean, rejects = run_cleaning()
    # events, stats = run_events()
    # delivery_metrics(clean, events)

    client = ApiClient("http://localhost:8000", api_key="dev-key", timeout=2000)
    # requests = [
    #     asyncio.to_thread(client.get_json("/customers?page='1'")) for _ in range(1)
    # ]
    # await asyncio.gather(*requests)

    # client.get_json("/customers?page=1")
    # client.get_json("/rates?date=2026-12-11")

    # client.get_rates(dt.date(2027, 12, 1))
    # client.get_rate(dt.date(2026, 12, 11), "UZS")
    client.get_all_customers()

    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
