"""T5–T6: tracking events and delivery metrics."""

from __future__ import annotations

import csv
import pandas as pd
import pathlib
import json

file_path = pathlib.Path(__file__).resolve()


def read_events(folder) -> tuple[pd.DataFrame, dict]:
    """T5. Read every *.jsonl file in folder -> (events DataFrame, stats dict)."""
    for file in folder.glob("*.jsonl"):
        with open(file, "r") as f:
            for line in f:
                # print(line)
                try:
                    record = json.loads(line)
                    # print(record)
                    # events[record[]] = event
                except Exception:
                    continue
    return pd.DataFrame(), {}


def delivery_metrics(clean: pd.DataFrame, events: pd.DataFrame) -> pd.DataFrame:
    """T6. One row per clean shipment: shipment_id, delivered_at, transit_hours, on_time."""
    raise NotImplementedError


def read():
    events_path = file_path.parent.parent / "data" / "events"
    read_events(events_path)
