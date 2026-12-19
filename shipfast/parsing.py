"""T1–T3: parsing helpers. Rules: TASKS.md and DATASET.md."""

from __future__ import annotations
import re

import datetime as dt
from decimal import Decimal
from zoneinfo import ZoneInfo


def parse_amount(value) -> Decimal | None:
    """T1. A money string (or int/Decimal) -> Decimal with exactly 2 decimals, None if empty, ValueError if invalid."""
    try:
        if value is None:
            return None
        if isinstance(value, int):
            return Decimal(value).quantize(Decimal("0.01"))
        if isinstance(value, Decimal):
            value = str(value)
            dot = value.find(".")
            if dot == -1 or dot >= len(value) - 3:
                return Decimal(value).quantize(Decimal("0.01"))
            raise ValueError

        if not isinstance(value, str):
            raise ValueError

        value = str(value).lower()

        value = re.sub(r"[\u00a0\u202f\u2009]", "", value)
        value = re.sub(r"\s", "", value)
        for excludeWords in ("so'm", "som", "uzs", "usd", "kzt", "$"):
            value = value.replace(excludeWords, "")

        thousands = ""
        decimalSep = ""
        earliestThousand = -1
        last = len(value)
        for i in range(len(value) - 1, -1, -1):
            if i >= len(value) - 3 and value[i] in ".,":
                if decimalSep == "":
                    last = i
                    decimalSep = value[i]
                else:
                    raise ValueError
            elif i == last - 4 and value[i] in ".,":
                thousands = value[i]
                earliestThousand = i
                if thousands == decimalSep:
                    raise ValueError
            elif (last - i) % 4 == 0:
                if thousands != "" and thousands != value[i]:
                    raise ValueError
                else:
                    continue
            elif value[i] in ".,":
                raise ValueError

        if earliestThousand != -1 and earliestThousand > last - 3:
            raise ValueError

        if thousands == ".":
            value = value.replace(".", "")
        elif thousands == ",":
            value = value.replace(".", "|")
            value = value.replace(",", "")
            value = value.replace("|", ".")

        if decimalSep == ",":
            decimalSep = "."
            value = value.replace(",", ".")

        if value in ("", "-", "n/a", "na", "null", "none"):
            return None

        length = len(value)
        dotPos = value.find(decimalSep)
        if decimalSep == "" or dotPos == -1:
            value += ".00"
        elif dotPos == length - 2:
            value += "0"

        # print(value, decimalSep)
        # print(value)

        return Decimal(value)
    except Exception:
        raise ValueError


def parse_datetime(value) -> dt.datetime | None:
    """T2. Any supported timestamp -> NAIVE datetime in Tashkent local time (UTC+5). None if empty."""
    TASHKENT_TIMEZONE = "Asia/Tashkent"

    if isinstance(value, str):
        value = value.strip()

    if value is None or value == "" or value == "None":
        return None

    if not isinstance(value, int) and not isinstance(value, str):
        raise ValueError

    if isinstance(value, int) or isinstance(value, str) and value.isdigit():
        if isinstance(value, int):
            value = str(value)

        length = len(value)

        if length < 9 or length > 11:
            raise ValueError

        datetime_utc = dt.datetime.fromtimestamp(int(value), tz=ZoneInfo("UTC"))
        datetime_tash = datetime_utc.astimezone(ZoneInfo(TASHKENT_TIMEZONE))

        # print(datetime_utc, datetime_tash, datetime_tash.replace(tzinfo=None))
        return datetime_tash.replace(tzinfo=None)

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
                datetime_parsed = datetime_parsed.replace(
                    tzinfo=ZoneInfo(TASHKENT_TIMEZONE)
                )
            else:
                datetime_parsed = datetime_parsed.astimezone(
                    ZoneInfo(TASHKENT_TIMEZONE)
                )

            res = datetime_parsed.replace(tzinfo=None)
            # print(res, res.tzname(), res.tzinfo)
            return res
        except Exception as e:
            # print(value, e)
            continue
    raise ValueError("Failed parsing datetime")


def parse_date(value) -> dt.date | None:
    """T2. YYYY-MM-DD, DD.MM.YYYY or MM/DD/YYYY -> date. None if empty."""
    if isinstance(value, str):
        value = value.strip()

    if value is None or value == "":
        return None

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

    def round_with_precision(x: float, decimal_digits: int) -> float:
        return int(x * 10**decimal_digits + 0.5) / 10**decimal_digits

    if value == "" or value is None:
        return None

    match = re.match(r"^\s*(\d+)([,.]?)(\d*)\s*(kg|g)?\s*$", value, flags=re.IGNORECASE)
    if not match:
        raise ValueError

    value = "".join(match.groups()[:-1])
    value = value.replace(",", ".")

    value = float(value)

    unit = match.group(4)
    if unit is not None and unit.lower() == "g":
        value /= 1000

    # print(value, "parsed")
    return round_with_precision(float(value), 3)


def normalize_phone(value) -> str | None:
    """T3. Any Uzbek phone spelling -> '+998XXXXXXXXX', or None if it isn't a valid Uzbek number."""
    if value is None or not isinstance(value, str):
        return None

    value = re.sub(r"\D", "", value)
    if value == "":
        return None

    if not isinstance(value, str):
        raise ValueError

    # print(value, "phone parse")

    if len(value) == 9:
        return "+998" + value
    if len(value) == 12 and value.startswith("998"):
        return "+" + value
    if len(value) == 10 and value.startswith("8"):
        return "+998" + value[1:]

    return None


def normalize_status(val):
    if not isinstance(val, str):
        raise ValueError

    val = val.strip().lower()
    val = re.sub(r"[-\s]", "_", val)

    if val == "canceled":
        val = "cancelled"
    if val in ("created", "in_transit", "delivered", "cancelled", "lost"):
        return val

    raise ValueError
