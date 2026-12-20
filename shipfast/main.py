"""T10: the pipeline.

python -m shipfast.main --data DATA_DIR --out OUT_DIR --api-url URL --api-key KEY [--dsn DSN]
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

import pandas as pd

from .cleaning import load_reference, read_shipments, clean_shipments
from .events import read_events, delivery_metrics
from .api import ApiClient
from .report import carrier_report
from .load import load_shipments


def _cell(v, fmt=None):
    """None/NaN/NaT -> "", else fmt(v) if given, else v as-is."""
    if v is None:
        return ""
    try:
        if pd.isna(v):
            return ""
    except (TypeError, ValueError):
        pass
    return fmt(v) if fmt else v


def _dt(v):
    return _cell(v, lambda x: x.strftime("%Y-%m-%d %H:%M:%S"))


def _date(v):
    return _cell(v, lambda x: x.strftime("%Y-%m-%d"))


def _dec(v, places):
    return _cell(v, lambda x: format(x, f".{places}f"))


def _bool(v):
    return _cell(v, lambda x: "true" if bool(x) else "false")


def write_clean_csv(clean: pd.DataFrame, path):
    out = pd.DataFrame(
        {
            "shipment_id": clean["shipment_id"],
            "customer_phone": clean["customer_phone"].apply(_cell),
            "carrier_code": clean["carrier_code"],
            "origin_city": clean["origin_city"],
            "dest_city": clean["dest_city"],
            "created_at": clean["created_at"].apply(_dt),
            "promised_date": clean["promised_date"].apply(_date),
            "weight_kg": clean["weight_kg"].apply(lambda v: _dec(v, 3)),
            "cost": clean["cost"].apply(lambda v: _dec(v, 2)),
            "currency": clean["currency"],
            "status": clean["status"],
            "updated_at": clean["updated_at"].apply(_dt),
        }
    )
    out.to_csv(path, index=False)


def write_metrics_csv(metrics: pd.DataFrame, path):
    out = pd.DataFrame(
        {
            "shipment_id": metrics["shipment_id"],
            "delivered_at": metrics["delivered_at"].apply(_dt),
            "transit_hours": metrics["transit_hours"].apply(lambda v: _dec(v, 2)),
            "on_time": metrics["on_time"].apply(_bool),
        }
    )
    out.to_csv(path, index=False)


def write_carrier_report_csv(report: pd.DataFrame, path):
    out = pd.DataFrame(
        {
            "carrier_code": report["carrier_code"],
            "carrier_name": report["carrier_name"],
            "shipments": report["shipments"],
            "delivered": report["delivered"],
            "on_time_rate": report["on_time_rate"].apply(lambda v: _dec(v, 4)),
            "avg_transit_hours": report["avg_transit_hours"].apply(
                lambda v: _dec(v, 2)
            ),
            "revenue_usd": report["revenue_usd"].apply(lambda v: _dec(v, 2)),
        }
    )
    out.to_csv(path, index=False)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--api-url", required=True)
    ap.add_argument("--api-key", required=True)
    ap.add_argument(
        "--dsn",
        default=None,
        help="optional: also load the clean shipments into PostgreSQL",
    )
    args = ap.parse_args(argv)

    data_dir = pathlib.Path(args.data)
    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    carriers, cities = load_reference(data_dir)
    raw = read_shipments(data_dir / "shipments.csv")
    rows_read = len(raw)

    clean, rejects = clean_shipments(raw, carriers, cities)

    events_df, events_stats = read_events(data_dir / "events")
    events_stats = dict(events_stats)
    events_stats["events"] = int(
        len(events_df)
    )  # guard against events_stats["events"] being a list

    metrics = delivery_metrics(clean, events_df)

    client = ApiClient(args.api_url, args.api_key)
    report = carrier_report(clean, metrics, carriers, client.get_rate)
    customers = client.get_all_customers()

    if args.dsn:
        load_shipments(clean, args.dsn)

    write_clean_csv(clean, out_dir / "clean_shipments.csv")
    rejects[["row", "shipment_id", "reason"]].to_csv(
        out_dir / "rejects.csv", index=False
    )
    write_metrics_csv(metrics, out_dir / "delivery_metrics.csv")
    write_carrier_report_csv(report, out_dir / "carrier_report.csv")

    # reasons = rejects["reason"].value_counts()
    reasons = rejects["reason"].astype(str).value_counts()
    summary = {
        "rows_read": int(rows_read),
        "clean": int(len(clean)),
        "rejected": int(len(rejects)),
        "rejects_by_reason": {str(k): int(v) for k, v in reasons.items() if v > 0},
        "events": events_stats,
        "customers": int(len(customers)),
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2))

    return 0


if __name__ == "__main__":
    sys.exit(main())
