"""A few public examples. The hidden tests are many more, on a different dataset. Run:  pytest -q"""

import datetime as dt
from decimal import Decimal
from zoneinfo import ZoneInfo
import pytest

from shipfast.parsing import (
    normalize_phone,
    parse_amount,
    parse_date,
    parse_datetime,
    parse_weight,
)


def test_amount():
    # assert parse_amount("1 250,50") == Decimal("1250.50")
    # assert parse_amount("$12.50") == Decimal("12.50")
    # assert parse_amount("N/A") is None
    assert parse_amount("12345") == Decimal("12345.00")
    assert parse_amount("12345") == Decimal("12345")
    assert parse_amount("12323.3") == Decimal("12323.3")
    assert parse_amount("12323,3") == Decimal("12323.30")
    assert parse_amount("12,323.3") == Decimal("12323.30")
    assert parse_amount("12.323,3") == Decimal("12323.30")

    with pytest.raises(ValueError):
        parse_amount("-123,456")
    with pytest.raises(ValueError):
        parse_amount("-1.234,564")
    with pytest.raises(ValueError):
        parse_amount("-1.234,567")
    parse_amount("-1.234,56") == Decimal("-1234.56")
    parse_amount("-1.234.567") == Decimal("-1234567")


# def test_datetime():
#     assert parse_datetime("03.11.2026 14:22") != dt.datetime(
#         2026, 11, 3, 14, 22, tzinfo=ZoneInfo("Asia/Tashkent")
#     )
#     assert parse_datetime("03.11.2026 14:22") == dt.datetime(2026, 11, 3, 14, 22)
#     assert parse_datetime("2026-11-03T09:22:05Z") == dt.datetime(2026, 11, 3, 14, 22, 5)

#     with pytest.raises(ValueError):
#         parse_datetime("2026-13-01 08:00")

#     assert parse_datetime("") == None

#     assert parse_date("11/05/2026") == dt.date(2026, 11, 5)


def test_phone_and_weight():
    assert normalize_phone("90-123-45-67") == "+998901234567"
    assert normalize_phone("90-123-45-67") == "+998901234567"

    # Invalid phone does not raise an exception
    assert normalize_phone("invalid phone") is None
    assert normalize_phone("") is None
    assert normalize_phone("n/a") is None
    assert normalize_phone("xyz") is None

    assert parse_weight("1500g") == 1.5
    assert parse_weight("11.4KG") == 11.4
    assert parse_weight("52.16") == 52.16
    assert parse_weight("2,93") == 2.93
    assert parse_weight("1,03") == 1.03
    assert parse_weight("1500g") == 1.5

    # Invalid weight raises an exception
    with pytest.raises(ValueError):
        parse_weight("invalid weight")

    # Empty values
    assert parse_weight("") is None
    assert parse_weight(None) is None


# def test_cost():
#     # empty values -> None
#     assert parse_amount(None) is None
#     assert parse_amount("") is None
#     assert parse_amount("   ") is None
#     assert parse_amount("-") is None
#     assert parse_amount("n/a") is None
#     assert parse_amount("N/A") is None
#     assert parse_amount("na") is None
#     assert parse_amount("NA") is None
#     assert parse_amount("null") is None
#     assert parse_amount("NULL") is None
#     assert parse_amount("none") is None
#     assert parse_amount("None") is None

#     # stripped tokens: currency symbols/words, case-insensitive
#     assert parse_amount("$100") == Decimal("100.00")
#     assert parse_amount("100 so'm") == Decimal("100.00")
#     assert parse_amount("100 som") == Decimal("100.00")
#     assert parse_amount("100 SOM") == Decimal("100.00")
#     assert parse_amount("100 UZS") == Decimal("100.00")
#     assert parse_amount("100 usd") == Decimal("100.00")
#     assert parse_amount("100 KZT") == Decimal("100.00")
#     assert parse_amount("$ 100") == Decimal("100.00")  # symbol + space both stripped
#     assert parse_amount("98 000 009 so'm") == Decimal("98000009.00")
#     assert parse_amount("10009") == Decimal("10009.00")

#     # stripped whitespace, including the special unicode spaces
#     assert parse_amount("1\u00a0234,56") == Decimal(
#         "1234.56"
#     )  # NBSP as grouping, comma decimal
#     assert parse_amount("1\u202f234,56") == Decimal("1234.56")  # narrow NBSP
#     assert parse_amount("1\u2009234,56") == Decimal("1234.56")  # thin space
#     assert parse_amount("1 234 567") == Decimal(
#         "1234567.00"
#     )  # plain spaces, no . or , left at all

#     # sign
#     assert parse_amount("-100") == Decimal("-100.00")
#     assert parse_amount("-$1,234.56") == Decimal("-1234.56")
#     assert parse_amount("-100 USD") == Decimal("-100.00")

#     # single separator, once, 1-2 digits -> decimal
#     assert parse_amount("12,50") == Decimal("12.50")
#     assert parse_amount("12,5") == Decimal("12.50")
#     assert parse_amount("12.50") == Decimal("12.50")
#     assert parse_amount("12.5") == Decimal("12.50")
#     assert parse_amount("1234.56") == Decimal(
#         "1234.56"
#     )  # decimal rule, not grouping - integer part can be >3 digits

#     # single separator, exactly 3 digits -> thousands
#     assert parse_amount("125,000") == Decimal("125000.00")
#     assert parse_amount("125.000") == Decimal("125000.00")

#     # separator appearing more than once -> thousands
#     assert parse_amount("1.250.000") == Decimal("1250000.00")
#     assert parse_amount("1,234,567") == Decimal("1234567.00")

#     # both separators present -> last one is decimal
#     assert parse_amount("1.234,56") == Decimal(
#         "1234.56"
#     )  # dot=thousands, comma=decimal
#     assert parse_amount("1,234.56") == Decimal(
#         "1234.56"
#     )  # comma=thousands, dot=decimal
#     assert parse_amount("1,234.5") == Decimal("1234.50")  # 1-digit decimal, padded
#     assert parse_amount("12.345,67") == Decimal(
#         "12345.67"
#     )  # multi-group thousands + decimal

#     # no separators at all
#     assert parse_amount("100") == Decimal("100.00")
#     assert parse_amount("0") == Decimal("0.00")

#     # non-string inputs
#     assert parse_amount(100) == Decimal("100.00")
#     assert parse_amount(-50) == Decimal("-50.00")
#     assert parse_amount(Decimal("100.5")) == Decimal("100.50")
#     assert parse_amount(Decimal("100")) == Decimal("100.00")

#     # output contract: exactly 2 decimal places
#     assert parse_amount("100").as_tuple().exponent == -2
#     assert parse_amount("12,5").as_tuple().exponent == -2


# def test_cost_errors():
#     # grouping violations: first group must be 1-3 digits
#     with pytest.raises(ValueError):
#         parse_amount("1234,567")  # first group "1234" is 4 digits

#     with pytest.raises(ValueError):
#         parse_amount("12345.678")  # same, with dot

#     # grouping violations: later groups must be exactly 3 digits
#     with pytest.raises(ValueError):
#         parse_amount("12,34,567")  # Indian-style grouping: "34" is only 2 digits

#     with pytest.raises(ValueError):
#         parse_amount(
#             "123.4567,89"
#         )  # both present; thousands part "4567" isn't 3 digits

#     # decimal part with more than 2 digits -> ValueError
#     with pytest.raises(ValueError):
#         parse_amount("1.234,567")  # comma is decimal (last), but 3 digits after it

#     with pytest.raises(ValueError):
#         parse_amount(Decimal("100.555"))  # Decimal input, 3 decimal places

#     # single separator, once, followed by neither 1-2 nor exactly 3 digits
#     with pytest.raises(ValueError):
#         parse_amount("12.3456")  # 4 digits after a single dot - matches no defined rule

#     # garbage
#     with pytest.raises(ValueError):
#         parse_amount("abc")

#     with pytest.raises(ValueError):
#         parse_amount("12..50")


# def test_datetime():
#     # explicit formats
#     assert parse_datetime("2026-12-16 18:23") == dt.datetime(2026, 12, 16, 18, 23)
#     assert parse_datetime("2026-12-16T18:23:05") == dt.datetime(2026, 12, 16, 18, 23, 5)
#     assert parse_datetime("16.12.2026 18:23") == dt.datetime(2026, 12, 16, 18, 23)
#     assert parse_datetime("16.12.2026 18:23:05") == dt.datetime(2026, 12, 16, 18, 23, 5)
#     assert parse_datetime("12/16/2026 18:23") == dt.datetime(2026, 12, 16, 18, 23)
#     assert parse_datetime("01/02/2026 09:00") == dt.datetime(
#         2026, 1, 2, 9, 0
#     )  # MM/DD, not DD/MM

#     # empty / None
#     assert parse_datetime("") is None
#     assert parse_datetime(None) is None

#     # Z and offsets -> converted to Tashkent (UTC+5)
#     assert parse_datetime("2026-12-16T18:23:05Z") == dt.datetime(
#         2026, 12, 16, 23, 23, 5
#     )
#     assert parse_datetime("2026-12-16T18:23:05+03:00") == dt.datetime(
#         2026, 12, 16, 20, 23, 5
#     )
#     assert parse_datetime("2026-12-16T18:23:05+05:00") == dt.datetime(
#         2026, 12, 16, 18, 23, 5
#     )
#     assert parse_datetime("2026-12-16T18:23:05-05:00") == dt.datetime(
#         2026, 12, 17, 4, 23, 5
#     )

#     # epoch seconds -> converted to Tashkent
#     assert parse_datetime("0000000000") == dt.datetime(
#         1970, 1, 1, 6, 0, 0
#     )  # 10-digit lower edge (value 0)
#     assert parse_datetime("999999999") == dt.datetime(2001, 9, 9, 6, 46, 39)
#     # 9-digit boundary

#     # assert parse_datetime("1765901005") == dt.datetime(
#     #     2025, 12, 16, 17, 23, 25
#     # )
#     # ordinary 10-digit

#     # surrounding spaces ignored
#     assert parse_datetime("  2026-12-16 18:23  ") == dt.datetime(2026, 12, 16, 18, 23)

#     # leap year sanity check
#     assert parse_datetime("2024-02-29 10:00") == dt.datetime(2024, 2, 29, 10, 0)


# def test_datetime_errors():
#     with pytest.raises(ValueError):
#         parse_datetime("31.11.2026 10:00")  # November has 30 days

#     with pytest.raises(ValueError):
#         parse_datetime("2026-02-29 10:00")  # 2026 is not a leap year

#     with pytest.raises(ValueError):
#         parse_datetime("2026-13-01 10:00")  # month 13

#     with pytest.raises(ValueError):
#         parse_datetime("2026-12-16")  # date with no time

#     with pytest.raises(ValueError):
#         parse_datetime("12345678")  # 8 digits, below epoch range

#     with pytest.raises(ValueError):
#         parse_datetime("123456789012")  # 12 digits, above epoch range

#     with pytest.raises(ValueError):
#         parse_datetime("not a date")

#     with pytest.raises(ValueError):
#         parse_datetime("16-12-2026 18:23")  # dashes with DD-MM order, unsupported


# def test_date():
#     with pytest.raises(ValueError):
#         parse_datetime("2026-12-16")

#     # with pytest.raises(ValueError):
#     #     parse_date("  2026-12-16  ")

#     assert parse_date("2026-12-16") == dt.date(2026, 12, 16)
#     assert parse_date("16.12.2026") == dt.date(2026, 12, 16)
#     assert parse_date("12/16/2026") == dt.date(2026, 12, 16)
#     assert parse_date("02/03/2026") == dt.date(2026, 2, 3)  # MM/DD, not DD/MM
#     assert parse_date("11/05/2026") == dt.date(2026, 11, 5)

#     assert parse_date("  2026-12-16  ") == dt.date(2026, 12, 16)

#     assert parse_date("") is None
#     assert parse_date(None) is None


# def test_date_errors():
#     with pytest.raises(ValueError):
#         parse_date("31.11.2026")  # November has 30 days

#     with pytest.raises(ValueError):
#         parse_date("2026-02-30")  # no such date

#     with pytest.raises(ValueError):
#         parse_date("2026/12/16")  # slashes with YYYY-first order, unsupported

#     with pytest.raises(ValueError):
#         parse_date("abc")


# @pytest.mark.parametrize(
#     "value, expected",
#     [
#         # 12 digits starting with 998
#         ("998901234567", "+998901234567"),
#         ("+998901234567", "+998901234567"),
#         ("+998 90 123 45 67", "+998901234567"),
#         ("+998 (90) 123-45-67", "+998901234567"),
#         ("998-90-123-45-67", "+998901234567"),
#         # 9 digits
#         ("901234567", "+998901234567"),
#         ("90-123-45-67", "+998901234567"),
#         ("(90) 123 45 67", "+998901234567"),
#         ("90.123.45.67", "+998901234567"),
#         (" 901234567 ", "+998901234567"),
#         ("971234567", "+998971234567"),
#         # 10 digits starting with 8 (old format)
#         ("8901234567", "+998901234567"),
#         ("8 90 123 45 67", "+998901234567"),
#         ("8 (90) 123-45-67", "+998901234567"),
#         ("8971234567", "+998971234567"),
#         # Keep digits only, regardless of other characters
#         ("abc901234567", "+998901234567"),
#         ("phone: 90-123-45-67", "+998901234567"),
#         ("90abc123xyz4567", "+998901234567"),
#         # No additional operator or prefix validation required
#         ("000000000", "+998000000000"),
#         ("123456789", "+998123456789"),
#         # Invalid 12-digit prefix
#         ("997901234567", None),
#         ("999901234567", None),
#         # Invalid 10-digit prefix
#         ("7901234567", None),
#         ("9901234567", None),
#         # Invalid number of digits
#         ("90123456", None),
#         ("90123456789", None),
#         ("9989012345678", None),
#         ("123", None),
#         ("0", None),
#         # Empty or no digits
#         ("", None),
#         ("   ", None),
#         ("abc", None),
#         ("+-()", None),
#     ],
# )
# def test_normalize_phone(value, expected):
#     assert normalize_phone(value) == expected


# @pytest.mark.parametrize(
#     "value, expected",
#     [
#         # No unit (default kilograms)
#         ("1", 1.0),
#         ("1500", 1500.0),
#         ("1.5", 1.5),
#         ("1,5", 1.5),
#         ("0", 0.0),
#         ("0.001", 0.001),
#         # Kilograms
#         ("1kg", 1.0),
#         ("1 kg", 1.0),
#         ("1.5kg", 1.5),
#         ("1,5 kg", 1.5),
#         ("0.5kg", 0.5),
#         # Grams
#         ("1500g", 1.5),
#         ("1500 g", 1.5),
#         ("500g", 0.5),
#         ("1000g", 1.0),
#         ("1g", 0.001),
#         ("0g", 0.0),
#         ("1500.5g", 1.501),
#         ("1500,6g", 1.501),
#         # Case-insensitive units
#         ("2KG", 2.0),
#         ("2Kg", 2.0),
#         ("2kG", 2.0),
#         ("1500G", 1.5),
#         ("1,5 KG", 1.5),
#         # Rounding to 3 decimal places
#         ("1.2344kg", 1.234),
#         ("1.2346kg", 1.235),
#         ("1,2346", 1.235),
#         ("1234.4g", 1.234),
#         ("1234.6g", 1.235),
#         ("0.4g", 0.0),
#         ("0.6g", 0.001),
#         ("999.9g", 1.0),
#         ("9.9999kg", 10.0),
#         # Empty values
#         ("", None),
#     ],
# )
# def test_parse_weight_valid(value, expected):
#     assert parse_weight(value) == expected


# @pytest.mark.parametrize(
#     "value",
#     [
#         # Invalid units
#         "10lb",
#         "10lbs",
#         "10mg",
#         "10t",
#         "10oz",
#         "10kilograms",
#         "10grams",
#         "10k",
#         "10kgs",
#         # Missing number
#         "kg",
#         "g",
#         "KG",
#         ".",
#         ",",
#         # Invalid decimal format
#         "1.2.3",
#         "1,2,3",
#         "1.2,3",
#         "1,2.3",
#         "1..5kg",
#         "1,,5kg",
#         "1 2kg",
#         # Unexpected characters
#         "abc",
#         "abc123",
#         "123abc",
#         "weight: 10kg",
#         "10kgabc",
#         "10kg!",
#         "kg10",
#         "10kg20",
#         # Multiple numbers or units
#         "1kg 500g",
#         "10kgkg",
#         "10gg",
#         "10 20",
#         "10-20kg",
#         "10/2kg",
#         # Special numeric representations
#         "NaN",
#         "inf",
#         "Infinity",
#         "1e3",
#         "1e3kg",
#         "1_000kg",
#     ],
# )
# def test_parse_weight_invalid(value):
#     with pytest.raises(ValueError):
#         parse_weight(value)
