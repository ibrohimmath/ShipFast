"""T4: shipment cleaning."""

from __future__ import annotations

import re
import json
import pathlib

import pandas as pd

from .parsing import (
    normalize_phone,
    parse_amount,
    parse_date,
    parse_datetime,
    parse_weight,
    normalize_status,
    normalize_phone,
)  # noqa: F401

CLEAN_COLUMNS = [
    "shipment_id",
    "customer_phone",
    "carrier_code",
    "origin_city",
    "dest_city",
    "created_at",
    "promised_date",
    "weight_kg",
    "cost",
    "currency",
    "status",
    "updated_at",
]

PACKAGE_DIR = pathlib.Path(__file__).resolve().parent


def load_reference(data_dir) -> tuple[list[dict], dict]:
    """Given: returns (carriers, cities) from carriers.json and cities.json."""
    d = pathlib.Path(data_dir)
    carriers = json.loads((d / "carriers.json").read_text(encoding="utf-8"))["carriers"]
    cities = json.loads((d / "cities.json").read_text(encoding="utf-8"))
    return carriers, cities


def read_shipments(path) -> pd.DataFrame:
    """Given: every column as a string, empty cells as "" (not NaN)."""
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8")


def clean_shipments(
    raw: pd.DataFrame, carriers: list[dict], cities: dict
):  # -> tuple[pd.DataFrame, pd.DataFrame]:
    """T4. Returns (clean, rejects). See TASKS.md for the exact rules, columns and order."""
    carrier_codes = {c["code"].strip().upper() for c in carriers}

    raw["row"] = raw.index + 1

    raw_shipments_last = (
        raw
        # raw[~raw_empty_shipments]
        .sort_values(by=["updated_at", "row"], ascending=[False, False])[
            ["shipment_id", "updated_at", "row"]
        ]
        .groupby(by=("shipment_id"), as_index=False)
        .first()
    )

    raw = pd.merge(raw, raw_shipments_last, on=("shipment_id", "updated_at", "row"))
    raw_empty_shipments = raw["shipment_id"].str.strip() == ""
    raw["reason"] = ""
    raw.loc[raw_empty_shipments, "reason"] = "MISSING_ID"

    def resolve_carrier_code(code, carriers):
        normalized_code = code.strip().upper()
        for c in carriers:
            if c["code"].strip().upper() == normalized_code:
                return True
        return False

    def resolve_city(city, cities):
        normalized_city = city.strip().upper()
        for canonical_city, aliases in cities.items():
            if normalized_city == canonical_city.strip().upper() or normalized_city in [
                a.strip().upper() for a in aliases
            ]:
                return True
        return False

    def parse_columns(r):
        try:
            r["created_at"] = parse_datetime(r["created_at"])
        except Exception:
            # print(r['created_at'])
            r["reason"] = "BAD_DATE"
            return r

        try:
            if r["promised_date"] is None or r["promised_date"] == "":
                r["promised_date"] = None
            else:
                r["promised_date"] = parse_date(r["promised_date"])
        except Exception:
            # print(r['promised_date'])
            r["reason"] = "BAD_DATE"
            return r

        try:
            r["weight_kg"] = parse_weight(r["weight_kg"])
            if r["weight_kg"] <= 0:
                r["reason"] = "BAD_WEIGHT"
                return r
        except Exception:
            # print(r['weight_kg'], 'weight parsing error')
            r["reason"] = "BAD_WEIGHT"
            return r

        try:
            r["cost"] = parse_amount(r["cost"])
            if r["cost"] <= 0:
                r["reason"] = "BAD_COST"
                return r
        except Exception:
            # print(r['cost'], 'cost parsing error')
            r["reason"] = "BAD_COST"
            return r

        if not resolve_carrier_code(r["carrier_code"], carriers):
            r["reason"] = "UNKNOWN_CARRIER"
            return r

        if not resolve_city(r["origin_city"], cities):
            r["reason"] = "UNKNOWN_CITY"
            return r

        try:
            r["status"] = normalize_status(r["status"])
        except Exception:
            # print(r['status'], 'status parsing error')
            r["reason"] = "BAD_STATUS"
            return r

        r["currency"] = r["currency"].strip().upper()

        try:
            r["customer_phone"] = normalize_phone(r["customer_phone"])
        except Exception:
            # print(r['customer_phone'])
            return r

        try:
            r["updated_at"] = parse_datetime(r["updated_at"])
            # print(r["updated_at"])
        except Exception:
            # print(r['updated_at'], 'updated_at')
            return r

        return r

    # print(raw.columns)
    raw = raw.apply(parse_columns, axis=1)

    is_clean = raw["reason"] == ""
    cleaned_raw = raw[is_clean]
    cleaned_raw.sort_values(by="shipment_id")
    clean = cleaned_raw[
        [
            "shipment_id",
            "customer_phone",
            "carrier_code",
            "origin_city",
            "dest_city",
            "created_at",
            "promised_date",
            "weight_kg",
            "cost",
            "currency",
            "status",
            "updated_at",
        ]
    ]

    rejects = raw[~is_clean][["row", "shipment_id", "reason"]]
    rejects["shipment_id"] = rejects["shipment_id"].str.strip()
    rejects.sort_values(by="row")

    return clean, rejects


def run_cleaning():
    data_path = PACKAGE_DIR.parent / "data"
    carriers, cities = load_reference(data_path)

    shipments = read_shipments(data_path / "shipments.csv")
    clean_shipments(shipments, carriers, cities)
