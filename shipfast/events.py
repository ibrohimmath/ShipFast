"""T5–T6: tracking events and delivery metrics."""

from __future__ import annotations

import pathlib
import json
import csv

import pandas as pd
import numpy as np

from .parsing import parse_datetime

file_path = pathlib.Path(__file__).resolve()


def valid_type(type) -> bool:
    if not isinstance(type, str):
        return False
    return type in (
        "picked_up",
        "in_transit",
        "out_for_delivery",
        "failed_attempt",
        "delivered",
    )


def read_events(folder) -> tuple[pd.DataFrame, dict]:
    """T5. Read every *.jsonl file in folder -> (events DataFrame, stats dict)."""
    eventsHashmap: dict[str, dict] = dict()
    files_cnt = 0
    lines_cnt = 0
    bad_lines_cnt = 0
    duplicates_cnt = 0

    for file in sorted(folder.glob("*.jsonl")):
        files_cnt += 1

        with open(file, "r") as f:
            for line in f:
                if line.strip() == "":
                    continue
                lines_cnt += 1
                # print(line)
                try:
                    record = json.loads(line)

                    invalid = False
                    for col in ("event_id", "shipment_id", "type", "ts"):
                        if (
                            col not in record
                            or record[col] == ""
                            or record[col] is None
                        ):
                            invalid = True
                            break

                    if invalid:
                        bad_lines_cnt += 1
                        continue

                    ts = parse_datetime(record["ts"])
                    record["ts"] = ts
                    # print(record["ts"], ts)

                    if record["event_id"] in eventsHashmap:
                        duplicates_cnt += 1
                        continue

                    eventsHashmap[record["event_id"]] = record

                except Exception as e:
                    # print(e)
                    bad_lines_cnt += 1
                    continue

    events = pd.json_normalize(eventsHashmap.values())
    stats = {
        "files": files_cnt,
        "lines": lines_cnt,
        "bad_lines": bad_lines_cnt,
        "duplicates": duplicates_cnt,
        "events": lines_cnt - duplicates_cnt,
    }

    # print(len(events), ((events["ts"] == "") | (events["ts"] is None)).sum())

    # print(events.head(n=5))
    # events.to_csv(file_path.parent / "events.csv", index=False)

    return events, stats


def delivery_metrics(clean: pd.DataFrame, events: pd.DataFrame) -> pd.DataFrame:
    delivered = events.query("type == 'delivered'")[["shipment_id", "ts"]]

    candidates = clean[["shipment_id", "created_at"]].merge(delivered, on="shipment_id")
    valid = candidates[candidates["ts"] >= candidates["created_at"]]
    earliest = (
        valid.groupby("shipment_id", as_index=False)["ts"]
        .min()
        .rename(columns={"ts": "delivered_at"})
    )

    result = clean[["shipment_id", "created_at", "promised_date", "status"]].merge(
        earliest, on="shipment_id", how="left"
    )
    result.loc[result["status"] == "cancelled", "delivered_at"] = None

    result["created_at"] = pd.to_datetime(result["created_at"])
    result["delivered_at"] = pd.to_datetime(result["delivered_at"])
    result["promised_date"] = pd.to_datetime(result["promised_date"])

    result["transit_hours"] = np.where(
        result["delivered_at"].notna(),
        np.round(
            (result["delivered_at"] - result["created_at"]) / pd.Timedelta(hours=1), 2
        ),
        None,
    )
    result["on_time"] = np.where(
        result["delivered_at"].notna() & result["promised_date"].notna(),
        result["delivered_at"].dt.normalize() <= result["promised_date"],
        None,
    )

    res = (
        result[["shipment_id", "delivered_at", "transit_hours", "on_time"]]
        .sort_values("shipment_id")
        .reset_index(drop=True)
    )

    # print(len(res), (res["delivered_at"].notna()).sum())
    # assert res["shipment_id"].nunique() == len(
    #     res
    # ), "shipments are not unique in res"
    # print(res.isna().sum())

    return res


def run_events():
    events_path = file_path.parent.parent / "data" / "events"
    return read_events(events_path)
