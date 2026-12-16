"""T1–T3: parsing helpers. Rules: TASKS.md and DATASET.md."""
from __future__ import annotations
import re

import datetime as dt
from decimal import Decimal
from zoneinfo import ZoneInfo

def parse_amount(value) -> Decimal | int | None:
    """T1. A money string (or int/Decimal) -> Decimal with exactly 2 decimals, None if empty, ValueError if invalid."""
    if isinstance(value, int): return value
    if isinstance(value, Decimal): return value
    if not isinstance(value, str): raise ValueError

    value = str(value).lower()

    value = re.sub(r"[\u00a0\u202f\u2009]", "", value)
    value = re.sub(r"\s", "", value)
    for excludeWords in ("so'm", "som", "uzs", "usd", "kzt", "$"):
        value = value.replace(excludeWords, "")

    thousands = ''
    decimalSep = ''
    last = len(value)
    for i in range(len(value) - 1, -1, -1):
        if i >= len(value) - 3 and value[i] in '.,':
            if decimalSep == '':
                last = i
                decimalSep = value[i]
            else:
                raise ValueError
        elif i == len(value) - 4 and value[i] in '.,':
            thousands = value[i]
            if thousands == decimalSep: raise ValueError
        elif (last - i) % 4 == 0:
            if thousands != '' and thousands != value[i]:
                raise ValueError
            else:
                continue
        elif value[i] in '.,':
            raise ValueError

    if thousands == '.':
        value = value.replace('.', '')
    elif thousands == ',':
        value = value.replace('.', '|')
        value = value.replace(',', '')
        value = value.replace('|', '.')

    if decimalSep == ',':
        decimalSep = '.'
        value = value.replace(',', '.')

    if value in ("none", "", "-", "n/a", "na", "null", "none"): return None

    length = len(value)
    dotPos = value.find(decimalSep)
    if decimalSep == '' or dotPos == -1: value += ".00"
    elif dotPos == length - 2: value += "0"

    print(value, decimalSep)
    return Decimal(value)

def parse_datetime(value) -> dt.datetime | None:
    """T2. Any supported timestamp -> NAIVE datetime in Tashkent local time (UTC+5). None if empty."""
    TASHKENT_TIMEZONE = "Asia/Tashkent"

    if isinstance(value, str): value = value.strip()

    if value is None or value == "" or value == "None":
        return None

    if not isinstance(value, int) and not isinstance(value, str): raise ValueError

    if isinstance(value, int) or isinstance(value, str) and value.isdigit():
        if isinstance(value, int): value = str(value)
        length = len(value)
        if length < 9 or length > 11: raise ValueError
        datetime_utc = dt.datetime.fromtimestamp(int(value), tz=ZoneInfo("UTC"))
        datetime_tash = datetime_utc.astimezone(ZoneInfo(TASHKENT_TIMEZONE))
        return datetime_tash

    FORMATS = (
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d %H:%M:%S",

        "%d.%m.%Y %H:%M",
        "%d.%m.%Y %H:%M:%S",

        "%Y-%m-%dT%H:%M",
        "%Y-%m-%dT%H:%M:%S",

        "%m/%d/%Y %H:%M",
        "%m/%d/%Y %H:%M:%S",

        "%Y-%m-%d %H:%M%z",
        "%Y-%m-%d %H:%M:%S%z",

        "%Y-%m-%dT%H:%M%z",
        "%Y-%m-%dT%H:%M:%S%z",

        "%d.%m.%Y %H:%M%z",
        "%d.%m.%Y %H:%M:%S%z",

        "%m/%d/%Y %H:%M%z",
        "%m/%d/%Y %H:%M:%S%z",
    )

    for format_string in FORMATS:
        try:
            datetime_parsed = dt.datetime.strptime(value, format_string)
            tzname = datetime_parsed.tzname()
            if tzname is None:
                datetime_parsed = datetime_parsed.replace(tzinfo=ZoneInfo(TASHKENT_TIMEZONE))
            else:
                datetime_parsed = datetime_parsed.astimezone(ZoneInfo(TASHKENT_TIMEZONE))
            return datetime_parsed.replace(tzinfo=None)
        except Exception as e:
            continue
    raise ValueError

def parse_date(value) -> dt.date | None:
    """T2. YYYY-MM-DD, DD.MM.YYYY or MM/DD/YYYY -> date. None if empty."""
    if value is None or value == "": return None
    FORMATS = ("%Y-%m-%d", "%d.%m.%Y", "%m/%d/%Y")
    for format_string in FORMATS:
        try:
            date_parsed = dt.datetime.strptime(value, format_string).date()
            return date_parsed
        except Exception as e:
            continue

    raise ValueError

def parse_weight(value) -> float | None:
    """T3. '1.5', '1,5', '2.25 kg', '1500g' -> kilograms rounded to 3 decimals. None if empty."""
    raise NotImplementedError


def normalize_phone(value) -> str | None:
    """T3. Any Uzbek phone spelling -> '+998XXXXXXXXX', or None if it isn't a valid Uzbek number."""
    raise NotImplementedError
