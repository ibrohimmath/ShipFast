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
    # add row index
    raw["row"] = raw.index + 1
    raw["reason"] = ""
    raw["shipment_id"] = raw["shipment_id"].str.strip()

    raw_empty_shipments_mask = raw["shipment_id"] == ""
    raw_empty_shipments = raw[raw_empty_shipments_mask].copy()
    raw_empty_shipments.loc[raw_empty_shipments_mask, "reason"] = "MISSING_ID"

    # last discinct shipments by shipment ordered by updated_at, row
    raw_shipments_last = (
        raw[~raw_empty_shipments_mask]
        .sort_values(by=["updated_at", "row"], ascending=[False, False])[
            ["shipment_id", "updated_at", "row"]
        ]
        .groupby(by=("shipment_id"), as_index=False)
        .first()
    )

    # getting last rows
    raw = pd.merge(raw, raw_shipments_last, on=("shipment_id", "updated_at", "row"))

    # raw.loc[raw_empty_shipments_mask, "reason"] = "MISSING_ID"
    raw = pd.concat([raw, raw_empty_shipments], ignore_index=True)

    def resolve_carrier_code(code, carriers):
        normalized_code = code.strip().upper()
        for c in carriers:
            if c["code"].strip().upper() == normalized_code:
                return c["code"].strip().upper()
        return None

    def resolve_city(city, cities):
        normalized_city = city.strip().casefold()
        for canonical_city, aliases in cities.items():
            if (
                normalized_city == canonical_city.strip().casefold()
                or normalized_city in [a.strip().casefold() for a in aliases]
            ):
                return canonical_city
        return None

    def parse_columns(r):
        if r["reason"] != "":
            return r
        try:
            if r["created_at"] is None or r["created_at"].strip() == "":
                r["reason"] = "BAD_DATE"
                return r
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

        carrier_code_resolved = resolve_carrier_code(r["carrier_code"], carriers)
        if carrier_code_resolved is None:
            r["reason"] = "UNKNOWN_CARRIER"
            return r
        else:
            r["carrier_code"] = carrier_code_resolved

        origin_city_resolved = resolve_city(r["origin_city"], cities)
        if origin_city_resolved is None:
            r["reason"] = "UNKNOWN_CITY"
            return r
        else:
            r["origin_city"] = origin_city_resolved

        dest_city_resolved = resolve_city(r["dest_city"], cities)
        if dest_city_resolved is None:
            r["reason"] = "UNKNOWN_CITY"
            return r
        else:
            r["dest_city"] = dest_city_resolved

        try:
            r["status"] = normalize_status(r["status"])
        except Exception:
            # print(r['status'], 'status parsing error')
            r["reason"] = "BAD_STATUS"
            return r

        r["currency"] = r["currency"].strip().upper()
        r["customer_phone"] = normalize_phone(r["customer_phone"])

        try:
            r["updated_at"] = parse_datetime(r["updated_at"])
        except Exception:
            # print(r['updated_at'], 'updated_at')
            return r

        return r

    # print(raw.columns)
    raw = raw.apply(parse_columns, axis=1)

    is_clean = raw["reason"] == ""

    raw_cleaned = raw[is_clean]
    raw_cleaned = raw_cleaned.sort_values(by="shipment_id")
    clean = raw_cleaned[CLEAN_COLUMNS]
    # assert clean["shipment_id"].nunique() == len(
    #     clean
    # ), "shipments are not unique in clean"
    # print(clean.isna().sum())

    rejects = raw[~is_clean][["row", "shipment_id", "reason"]]
    rejects["shipment_id"] = rejects["shipment_id"].str.strip()
    rejects = rejects.sort_values(by="row")

    return clean, rejects


def read_carrier_and_cities():
    data_path = PACKAGE_DIR.parent / "data"
    return load_reference(data_path)


def run_cleaning():
    data_path = PACKAGE_DIR.parent / "data"
    carriers, cities = read_carrier_and_cities()
    shipments = read_shipments(data_path / "shipments.csv")
    return clean_shipments(shipments, carriers, cities)
