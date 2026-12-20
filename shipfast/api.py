"""T7: client for the ShipFast partner API (mock_api/server.py)."""

from __future__ import annotations

import datetime as dt
import time

import requests  # noqa: F401


class ApiError(Exception):
    """Raised for API failures. `status` is the HTTP status code, or None for a timeout/connection error."""

    def __init__(self, status, message=""):
        super().__init__(f"API error {status}: {message}")
        self.status = status


class ApiClient:
    def __init__(
        self,
        base_url,
        api_key,
        timeout=2.0,
        max_retries=4,
        backoff=0.5,
        sleep=time.sleep,
    ):
        """Keep every argument. Always wait with self.sleep (never time.sleep directly): tests replace it."""
        self.base_url = base_url
        self.api_key = api_key
        self.timeout = timeout
        self.max_retries = max_retries
        self.backoff = backoff
        self.sleep = sleep
        self.rates_cache = {}

    def get_json(self, path, params=None):
        """GET base_url + path with retries. Returns the parsed JSON body."""
        for attempt in range(self.max_retries + 1):
            try:
                res = requests.get(
                    self.base_url + path,
                    params=params,
                    headers={"X-API-Key": self.api_key},
                    timeout=self.timeout,
                )
            except (requests.Timeout, requests.ConnectionError):
                last_status = None
            else:
                if res.status_code == 200:
                    return res.json()
                if res.status_code not in (429, 500, 502, 503, 504):
                    raise ApiError(res.status_code)
                last_status = res.status_code
                retry_after = res.headers.get("Retry-After")
                if attempt < self.max_retries and retry_after is not None:
                    self.sleep(float(retry_after))
                    continue

            if attempt < self.max_retries:
                self.sleep(self.backoff * 2**attempt)

        # print(path)
        raise ApiError(last_status)

    def get_rates(self, day: dt.date) -> dict:
        """Rates for `day` (or the closest earlier day that has rates, at most 7 days back). Cached."""
        original_day = day
        if original_day in self.rates_cache:
            return self.rates_cache[original_day]
        for _ in range(8):
            if day in self.rates_cache:
                self.rates_cache[original_day] = self.rates_cache[day]
                return self.rates_cache[day]
            try:
                res = self.get_json(f"/rates?date={day.strftime('%Y-%m-%d')}")
                rates = res["rates"]
                self.rates_cache[day] = rates
                return rates
            except ApiError as e:
                if e.status != 404:
                    raise
                day = day - dt.timedelta(days=1)

        raise ApiError(404)

    def get_rate(self, day: dt.date, currency: str) -> float:
        """Units of `currency` per 1 USD on `day`. USD is always 1.0 (no request)."""
        if currency == "USD":
            return 1.0
        return self.get_rates(day).get(currency)

    def get_all_customers(self) -> list:
        """Every customer, following next_page until it is null."""
        page = 1
        total = []
        while page:
            res = self.get_json(f"/customers?page={page}")
            total += res["items"]
            page = res["next_page"]

        return total
