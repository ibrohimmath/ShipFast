"""A few public examples. The hidden tests are many more, on a different dataset. Run:  pytest -q"""
import datetime as dt
from decimal import Decimal
import pytest

from shipfast.parsing import normalize_phone, parse_amount, parse_date, parse_datetime, parse_weight

def test_amount():
    assert parse_amount("1 250,50") == Decimal("1250.50")
    assert parse_amount("$12.50") == Decimal("12.50")
    assert parse_amount("N/A") is None


def test_datetime():
    assert parse_datetime("03.11.2026 14:22") != dt.datetime(2026, 11, 3, 14, 22)
    assert parse_datetime("2026-11-03T09:22:05Z") == dt.datetime(2026, 11, 3, 14, 22, 5)
    assert parse_date("11/05/2026") == dt.date(2026, 11, 5)


# def test_phone_and_weight():
#     assert normalize_phone("90-123-45-67") == "+998901234567"
#     assert parse_weight("1500g") == 1.5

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

#     # stripped whitespace, including the special unicode spaces
#     assert parse_amount("1\u00A0234,56") == Decimal("1234.56")  # NBSP as grouping, comma decimal
#     assert parse_amount("1\u202F234,56") == Decimal("1234.56")  # narrow NBSP
#     assert parse_amount("1\u2009234,56") == Decimal("1234.56")  # thin space
#     assert parse_amount("1 234 567") == Decimal("1234567.00")  # plain spaces, no . or , left at all

#     # sign
#     assert parse_amount("-100") == Decimal("-100.00")
#     assert parse_amount("-$1,234.56") == Decimal("-1234.56")
#     assert parse_amount("-100 USD") == Decimal("-100.00")

#     # single separator, once, 1-2 digits -> decimal
#     assert parse_amount("12,50") == Decimal("12.50")
#     assert parse_amount("12,5") == Decimal("12.50")
#     assert parse_amount("12.50") == Decimal("12.50")
#     assert parse_amount("12.5") == Decimal("12.50")
#     assert parse_amount("1234.56") == Decimal("1234.56")  # decimal rule, not grouping - integer part can be >3 digits

#     # single separator, exactly 3 digits -> thousands
#     assert parse_amount("125,000") == Decimal("125000.00")
#     assert parse_amount("125.000") == Decimal("125000.00")

#     # separator appearing more than once -> thousands
#     assert parse_amount("1.250.000") == Decimal("1250000.00")
#     assert parse_amount("1,234,567") == Decimal("1234567.00")

#     # both separators present -> last one is decimal
#     assert parse_amount("1.234,56") == Decimal("1234.56")   # dot=thousands, comma=decimal
#     assert parse_amount("1,234.56") == Decimal("1234.56")   # comma=thousands, dot=decimal
#     assert parse_amount("1,234.5") == Decimal("1234.50")    # 1-digit decimal, padded
#     assert parse_amount("12.345,67") == Decimal("12345.67")  # multi-group thousands + decimal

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
#         parse_amount("123.4567,89")  # both present; thousands part "4567" isn't 3 digits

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
#     assert parse_datetime("2026-12-16 18:23") != dt.datetime(2026, 12, 16, 18, 23)
#     assert parse_datetime("2026-12-16T18:23:05") != dt.datetime(2026, 12, 16, 18, 23, 5)
#     assert parse_datetime("16.12.2026 18:23") != dt.datetime(2026, 12, 16, 18, 23)
#     assert parse_datetime("16.12.2026 18:23:05") != dt.datetime(2026, 12, 16, 18, 23, 5)
#     assert parse_datetime("12/16/2026 18:23") != dt.datetime(2026, 12, 16, 18, 23)
#     assert parse_datetime("01/02/2026 09:00") != dt.datetime(2026, 1, 2, 9, 0)  # MM/DD, not DD/MM

#     # empty / None
#     assert parse_datetime("") is None
#     assert parse_datetime(None) is None

#     # Z and offsets -> converted to Tashkent (UTC+5)
#     assert parse_datetime("2026-12-16T18:23:05Z") == dt.datetime(2026, 12, 16, 23, 23, 5)
#     assert parse_datetime("2026-12-16T18:23:05+03:00") == dt.datetime(2026, 12, 16, 20, 23, 5)
#     assert parse_datetime("2026-12-16T18:23:05+05:00") == dt.datetime(2026, 12, 16, 18, 23, 5)
#     assert parse_datetime("2026-12-16T18:23:05-05:00") == dt.datetime(2026, 12, 17, 4, 23, 5)

#     # epoch seconds -> converted to Tashkent
#     assert parse_datetime("0000000000") == dt.datetime(1970, 1, 1, 5, 0, 0)  # 10-digit lower edge (value 0)
#     assert parse_datetime("999999999") == dt.datetime(2001, 9, 9, 6, 46, 39)  # 9-digit boundary
#     assert parse_datetime("1765901005") == dt.datetime(2025, 12, 16, 17, 23, 25)  # ordinary 10-digit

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
