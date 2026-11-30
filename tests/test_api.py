"""Tests for the Frank Energy API client."""

from datetime import date, datetime, timedelta, timezone
import unittest
from unittest.mock import AsyncMock, patch

from custom_components.frankenergy.api import (
    FrankEnergyApi,
    FrankEnergyApiError,
    FrankEnergyAuthenticationError,
    _get_auth_code,
    _iter_date_windows,
)


class _FakeResponse:
    def __init__(self, data, status=200):
        self.data = data
        self.status = status
        self.reason = "OK"

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_args):
        return None

    async def json(self):
        return self.data

    async def text(self, **_kwargs):
        return ""


class _FakeSession:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.calls = []

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_args):
        return None

    def post(self, url, **kwargs):
        self.calls.append((url, kwargs))
        return next(self.responses)


class FrankEnergyApiTests(unittest.IsolatedAsyncioTestCase):
    """Cover authentication handling and usage request behavior."""

    def test_auth_code_parsing(self):
        """Accept authorization codes and reject error or empty redirects."""
        self.assertEqual(
            _get_auth_code("eol://oauth/redirect?code=authorization-code"),
            "authorization-code",
        )
        with self.assertRaises(FrankEnergyAuthenticationError):
            _get_auth_code("eol://oauth/redirect?error=access_denied")
        with self.assertRaises(FrankEnergyAuthenticationError):
            _get_auth_code("eol://oauth/redirect")

    def test_date_windows_are_bounded_and_share_boundaries(self):
        """Keep date requests below the provider limit with deduplicable edges."""
        windows = list(_iter_date_windows(date(2026, 10, 31), date(2026, 11, 30)))

        self.assertEqual(len(windows), 10)
        self.assertTrue(all((end - start).days <= 3 for start, end in windows))
        self.assertTrue(
            all(windows[index][1] == windows[index + 1][0] for index in range(9))
        )

    async def test_refresh_token_rejection_raises(self):
        """Do not continue after the provider rejects a refresh token."""
        api = FrankEnergyApi("user@example.com", "password")
        api._refresh_token = "refresh-token"
        session = _FakeSession([_FakeResponse({}, status=401)])

        with (
            patch(
                "custom_components.frankenergy.api.aiohttp.ClientSession",
                return_value=session,
            ),
            self.assertRaises(FrankEnergyAuthenticationError),
        ):
            await api.get_api_token()

    async def test_usage_fetch_merges_deduplicates_and_sorts(self):
        """Merge overlapping provider ranges into chronological unique records."""
        api = FrankEnergyApi("user@example.com", "password")
        api._async_ensure_access_token = AsyncMock()
        start = datetime(2026, 11, 30, 12, tzinfo=timezone(timedelta(hours=13)))
        first = {
            "startDate": "2026-11-03T00:00:00+13:00",
            "kw": 3.0,
            "costNZD": 0.3,
        }
        earlier = {
            "startDate": "2026-11-01T00:00:00+13:00",
            "kw": 1.0,
            "costNZD": 0.1,
        }
        duplicate = {**earlier, "kw": 99.0}
        middle = {
            "startDate": "2026-11-02T00:00:00+13:00",
            "kw": 2.0,
            "costNZD": 0.2,
        }
        responses = [
            _FakeResponse({"usage": [first, earlier]}),
            _FakeResponse({"usage": [duplicate, middle]}),
            *[_FakeResponse({"usage": []}) for _ in range(8)],
        ]
        session = _FakeSession(responses)

        with (
            patch(
                "custom_components.frankenergy.api.aiohttp.ClientSession",
                return_value=session,
            ),
            patch(
                "custom_components.frankenergy.api.dt_util.now",
                return_value=start,
            ),
        ):
            result = await api.get_data()

        self.assertEqual(len(session.calls), 10)
        self.assertEqual(
            [entry["startDate"] for entry in result["usage"]],
            [
                "2026-11-01T00:00:00+13:00",
                "2026-11-02T00:00:00+13:00",
                "2026-11-03T00:00:00+13:00",
            ],
        )
        self.assertEqual(result["usage"][0]["kw"], 1.0)
        self.assertTrue(
            all(
                "Correlation-ID" in call[1]["headers"]
                and "android" not in str(call[1]["headers"]).lower()
                for call in session.calls
            )
        )
        self.assertTrue(
            all(
                (
                    date.fromisoformat(call[1]["json"]["endDate"])
                    - date.fromisoformat(call[1]["json"]["startDate"])
                ).days
                <= 3
                for call in session.calls
            )
        )

    async def test_invalid_usage_response_raises(self):
        """Reject successful HTTP responses with an invalid JSON shape."""
        api = FrankEnergyApi("user@example.com", "password")
        api._async_ensure_access_token = AsyncMock()
        session = _FakeSession([_FakeResponse([])])

        with (
            patch(
                "custom_components.frankenergy.api.aiohttp.ClientSession",
                return_value=session,
            ),
            patch(
                "custom_components.frankenergy.api.dt_util.now",
                return_value=datetime(
                    2026, 11, 30, 12, tzinfo=timezone(timedelta(hours=13))
                ),
            ),
            self.assertRaises(FrankEnergyApiError),
        ):
            await api.get_data()


if __name__ == "__main__":
    unittest.main()
