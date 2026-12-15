"""T1–T3: parsing helpers. Rules: TASKS.md and DATASET.md."""
from __future__ import annotations
import re

import datetime as dt
from decimal import Decimal


def parse_amount(value) -> Decimal | int | None:
    """T1. A money string (or int/Decimal) -> Decimal with exactly 2 decimals, None if empty, ValueError if invalid."""
    if isinstance(value, int): return value
    if isinstance(value, Decimal): return value
    if not isinstance(value, str): raise ValueError

    value = str(value).lower()
    # if value in ('None', '', 'n/a', 'na', 'null', 'none') or value.strip() == '': return None

    value = re.sub(r"[\u00a0\u202f\u2009]", "", value)
    value = re.sub(r"\s", "", value)
    for excludeWords in ("so'm", "som", "uzs", "usd", "kzt", "$"):
        value = value.replace(excludeWords, "")

    value = value.replace(",", ".")

    firstDot = value.find(".")
    if firstDot > -1 and firstDot > 3:
        raise ValueError
    value = re.sub(r"[.](\d{3,})", r"\1", value)

    lastDot = value.rfind(".")
    if lastDot > -1 and lastDot < len(value) - 3:
        raise ValueError

    dots = value.count('.')
    if dots > 1:
        raise ValueError

    if value in ("none", "", "-", "n/a", "na", "null", "none"): return None

    length = len(value)
    dotPos = value.index('.')
    if dotPos == -1: value += ".00"
    elif dotPos == length - 2: value += "0"

    return Decimal(value)

def parse_datetime(value) -> dt.datetime | None:
    """T2. Any supported timestamp -> NAIVE datetime in Tashkent local time (UTC+5). None if empty."""
    raise NotImplementedError


def parse_date(value) -> dt.date | None:
    """T2. YYYY-MM-DD, DD.MM.YYYY or MM/DD/YYYY -> date. None if empty."""
    raise NotImplementedError


def parse_weight(value) -> float | None:
    """T3. '1.5', '1,5', '2.25 kg', '1500g' -> kilograms rounded to 3 decimals. None if empty."""
    raise NotImplementedError


def normalize_phone(value) -> str | None:
    """T3. Any Uzbek phone spelling -> '+998XXXXXXXXX', or None if it isn't a valid Uzbek number."""
    raise NotImplementedError
