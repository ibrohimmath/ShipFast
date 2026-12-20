"""T8: carrier report."""

from __future__ import annotations

import pandas as pd
import numpy as np

REPORT_COLUMNS = [
    "carrier_code",
    "carrier_name",
    "shipments",
    "delivered",
    "on_time_rate",
    "avg_transit_hours",
    "revenue_usd",
]


def carrier_report(clean, metrics, carriers, get_rate) -> pd.DataFrame:
    # Index(['shipment_id', 'customer_phone', 'carrier_code', 'origin_city',
    #     'dest_city', 'created_at', 'promised_date', 'weight_kg', 'cost',
    #     'currency', 'status', 'updated_at'],
    #     dtype='object')

    # Index(['shipment_id', 'delivered_at', 'transit_hours', 'on_time'], dtype='object')

    # [{'code': 'SWF', 'name': 'Swift Cargo', 'active': True, 'contact': {'phone': '+998712000101', 'email': 'ops@swift.example'}, 'service_levels': [{'name': 'express', 'promised_days': 1}, {'name': 'standard', 'promised_days': 3}]}, {'code': 'ORZ', 'name': 'Orzu Express', 'active': True, 'contact': {'phone': '+998712000202', 'email': 'help@orzu.example'}, 'service_levels': [{'name': 'standard', 'promised_days': 2}]}, {'code': 'KRV', 'name': 'Karvon Logistics', 'active': True, 'contact': {'phone': '+998712000303', 'email': None}, 'service_levels': [{'name': 'economy', 'promised_days': 5}, {'name': 'standard', 'promised_days': 3}]}, {'code': 'TEZ', 'name': 'Tezkor Post', 'active': True, 'contact': {'phone': None, 'email': 'info@tezkor.example'}, 'service_levels': [{'name': 'express', 'promised_days': 1}]}, {'code': 'BRQ', 'name': 'Barq Delivery', 'active': False, 'contact': {'phone': '+998712000505', 'email': 'barq@barq.example'}, 'service_levels': [{'name': 'standard', 'promised_days': 2}]}, {'code': 'YLD', 'name': "Yo'ldosh Freight", 'active': True, 'contact': {'phone': '+998712000606', 'email': None}, 'service_levels': [{'name': 'freight', 'promised_days': 7}]}]

    merged = pd.merge(
        clean[
            ["shipment_id", "carrier_code", "created_at", "cost", "currency", "status"]
        ],
        metrics[["shipment_id", "delivered_at", "transit_hours", "on_time"]],
        on="shipment_id",
        how="left",
    )
    active = merged[merged["status"] != "cancelled"].copy()

    rows = []
    for c in carriers:
        code = c["code"]
        carrier_active = active[active["carrier_code"] == code]
        delivered = carrier_active[carrier_active["delivered_at"].notna()]

        on_time_total = carrier_active["on_time"].notna().sum()
        on_time_rate = (
            round((carrier_active["on_time"] == True).sum() / on_time_total, 4)
            if on_time_total > 0
            else None
        )

        avg_transit_hours = (
            round(float(np.nanmean(delivered["transit_hours"])), 2)
            if len(delivered) > 0
            else None
        )

        if len(carrier_active) > 0:
            rates = carrier_active.apply(
                lambda r: get_rate(r["created_at"].date(), r["currency"]), axis=1
            )
            revenue_usd = round(
                float((carrier_active["cost"].astype(float) / rates).sum()), 2
            )
        else:
            revenue_usd = 0.0

        rows.append(
            {
                "carrier_code": code,
                "carrier_name": c["name"],
                "shipments": len(carrier_active),
                "delivered": len(delivered),
                "on_time_rate": on_time_rate,
                "avg_transit_hours": avg_transit_hours,
                "revenue_usd": revenue_usd,
            }
        )

    report = pd.DataFrame(rows, columns=REPORT_COLUMNS)
    # print(report.dtypes)
    # print(report.head())
    return report.sort_values("carrier_code").reset_index(drop=True)
