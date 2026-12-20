"""T9: idempotent load into PostgreSQL."""

from __future__ import annotations

import math
import pandas as pd
import psycopg  # noqa: F401

DDL = """
CREATE SCHEMA IF NOT EXISTS shipfast;
CREATE TABLE IF NOT EXISTS shipfast.shipments (
    shipment_id    text PRIMARY KEY,
    customer_phone text,
    carrier_code   text NOT NULL,
    origin_city    text NOT NULL,
    dest_city      text NOT NULL,
    created_at     timestamp NOT NULL,
    promised_date  date,
    weight_kg      numeric(10,3) NOT NULL,
    cost           numeric(14,2) NOT NULL,
    currency       char(3) NOT NULL,
    status         text NOT NULL,
    updated_at     timestamp NOT NULL
);
"""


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

UPSERT = """
INSERT INTO shipfast.shipments
    (shipment_id, customer_phone, carrier_code, origin_city, dest_city,
     created_at, promised_date, weight_kg, cost, currency, status, updated_at)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (shipment_id) DO UPDATE SET
    customer_phone = EXCLUDED.customer_phone,
    carrier_code   = EXCLUDED.carrier_code,
    origin_city    = EXCLUDED.origin_city,
    dest_city      = EXCLUDED.dest_city,
    created_at     = EXCLUDED.created_at,
    promised_date  = EXCLUDED.promised_date,
    weight_kg      = EXCLUDED.weight_kg,
    cost           = EXCLUDED.cost,
    currency       = EXCLUDED.currency,
    status         = EXCLUDED.status,
    updated_at     = EXCLUDED.updated_at
WHERE shipfast.shipments.updated_at < EXCLUDED.updated_at
"""


def _to_py(value):
    """pandas/numpy scalar -> plain Python value psycopg can adapt; NaN/NaT/None -> None."""
    if value is None:
        return None
    if isinstance(value, pd.Timestamp):
        return None if pd.isna(value) else value.to_pydatetime()
    if isinstance(value, float) and math.isnan(value):
        return None
    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass
    return value


def load_shipments(clean: pd.DataFrame, dsn: str) -> None:
    """T9. Create the table if needed and upsert `clean` (re-running must not duplicate; older data never wins)."""
    rows = [
        tuple(_to_py(v) for v in row)
        for row in clean[CLEAN_COLUMNS].itertuples(index=False, name=None)
    ]

    with psycopg.connect(dsn) as conn:
        with conn.cursor() as cur:
            cur.execute(DDL)
            if rows:
                cur.executemany(UPSERT, rows)
        conn.commit()
