"""T5–T6: tracking events and delivery metrics."""

from __future__ import annotations

import pathlib
import json
import csv

import pandas as pd

from .parsing import parse_datetime

file_path = pathlib.Path(__file__).resolve()


def valid_type(type) -> bool:
    if not isinstance(type, str):
        return False
    return type in (
        "picked_up",
        "in_transit",
        "out_of_delivery",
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

    for file in folder.glob("*.jsonl"):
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
                        if col not in record:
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

    df = pd.json_normalize(eventsHashmap.values())

    # print(df.head(n=5))
    # df.to_csv(file_path.parent / "events.csv", index=False)

    return df, {
        "files": files_cnt,
        "lines": lines_cnt,
        "bad_lines": bad_lines_cnt,
        "duplicates": duplicates_cnt,
        "events": list(eventsHashmap.values()),
    }


def delivery_metrics(clean: pd.DataFrame, events: pd.DataFrame) -> pd.DataFrame:
    """T6. One row per clean shipment: shipment_id, delivered_at, transit_hours, on_time."""
    raise NotImplementedError


def run_events():
    events_path = file_path.parent.parent / "data" / "events"
    read_events(events_path)
