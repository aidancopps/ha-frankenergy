"""Tests for the Frank Energy API client."""

from datetime import date, datetime, timedelta, timezone
import unittest
from unittest.mock import AsyncMock, patch

from custom_components.frankenergy.api import (
    FrankEnergyApi,
    FrankEnergyApiError,
    FrankEnergyAuthenticationError,
    _get_auth_code,
    _hold_back_copied_days,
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

    def test_date_windows_request_each_day_like_the_website(self):
        """Send each date, including the last, as both the start and end."""
        windows = list(_iter_date_windows(date(2026, 10, 31), date(2026, 11, 30)))

        self.assertEqual(len(windows), 31)
        self.assertTrue(all(start == end for start, end in windows))
        self.assertEqual(windows[0][0], date(2026, 10, 31))
        self.assertEqual(windows[-1][0], date(2026, 11, 30))

    def test_copied_newest_days_are_held_back(self):
        """Remove only recent full days that repeat an earlier day."""
        varied = [round(0.07 + hour / 100, 2) for hour in range(24)]
        other = [*varied[:-1], 9.0]
        flat = [0.0] * 24

        def days_kept(*days, today=date(2027, 1, 2), last=date(2027, 1, 1)):
            usage = [
                {
                    "startDate": f"{day.isoformat()}T{hour:02}:00:00+13:00",
                    "kw": kw,
                }
                for index, values in enumerate(days)
                for day in [last - timedelta(days=len(days) - 1 - index)]
                for hour, kw in enumerate(values)
            ]
            kept = _hold_back_copied_days(usage, today)
            self.assertEqual(kept, usage[: len(kept)])
            return len({entry["startDate"][:10] for entry in kept})

        with self.assertLogs(
            "custom_components.frankenergy.api", level="DEBUG"
        ) as logs:
            self.assertEqual(days_kept(varied, other, varied), 2)
        self.assertIn("2027-01-01 because it is a copy of 2026-12-30", logs.output[0])
        self.assertEqual(days_kept(varied, other, varied, other), 2)
        self.assertEqual(days_kept(varied, other), 2)
        self.assertEqual(days_kept(varied, varied, other), 3)
        self.assertEqual(days_kept(flat, flat), 2)
        self.assertEqual(days_kept(varied, varied[:10]), 2)
        self.assertEqual(days_kept(varied, varied, today=date(2027, 1, 4)), 2)
        self.assertEqual(days_kept(), 0)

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

    async def test_access_token_refresh_logs_process_without_tokens(self):
        """Log token refresh progress without exposing token values."""
        api = FrankEnergyApi("user@example.com", "password")
        api._refresh_token = "secret-refresh-token"
        session = _FakeSession(
            [
                _FakeResponse(
                    {
                        "access_token": "secret-access-token",
                        "refresh_token": "rotated-refresh-token",
                        "expires_in": 3600,
                        "refresh_token_expires_in": 86400,
                    }
                )
            ]
        )

        with (
            patch(
                "custom_components.frankenergy.api.aiohttp.ClientSession",
                return_value=session,
            ),
            self.assertLogs("custom_components.frankenergy.api", level="DEBUG") as logs,
        ):
            await api.get_api_token()

        log_output = "\n".join(logs.output)
        self.assertIn("Requesting a Frank Energy access-token refresh", log_output)
        self.assertIn("access-token refresh response received (HTTP 200)", log_output)
        self.assertIn("access token expires in 3600 seconds", log_output)
        self.assertNotIn("secret-refresh-token", log_output)
        self.assertNotIn("secret-access-token", log_output)
        self.assertNotIn("rotated-refresh-token", log_output)

    async def test_missing_refresh_token_logs_credential_sign_in_fallback(self):
        """Log the selected authentication path without exposing credentials."""
        api = FrankEnergyApi("user@example.com", "password")
        api.get_refresh_token = AsyncMock()

        with self.assertLogs(
            "custom_components.frankenergy.api", level="DEBUG"
        ) as logs:
            await api._async_ensure_access_token()

        log_output = "\n".join(logs.output)
        self.assertIn("starting credential sign-in", log_output)
        self.assertNotIn("user@example.com", log_output)
        self.assertNotIn("password", log_output)
        api.get_refresh_token.assert_awaited_once()

    async def test_usage_fetch_merges_deduplicates_and_sorts(self):
        """Merge overlapping provider ranges into chronological unique records."""
        api = FrankEnergyApi("user@example.com", "password")
        api._async_ensure_access_token = AsyncMock()
        api._token = "secret-access-token"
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
            _FakeResponse({"usage": [earlier]}),
            _FakeResponse({"usage": [middle]}),
            _FakeResponse({"usage": [first, duplicate]}),
            *[_FakeResponse({"usage": []}) for _ in range(28)],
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
            self.assertLogs("custom_components.frankenergy.api", level="DEBUG") as logs,
        ):
            result = await api.get_data()

        log_output = "\n".join(logs.output)
        self.assertIn("Fetching Frank Energy hourly usage for 2026-10-31", log_output)
        self.assertIn("data timestamps span 2026-11-01T00:00:00+13:00", log_output)
        self.assertIn("3 unique records spanning", log_output)
        self.assertIn("1 overlapping records across 31 requests", log_output)
        self.assertNotIn("secret-access-token", log_output)
        self.assertEqual(len(session.calls), 31)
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
                == 0
                for call in session.calls
            )
        )

    async def test_raw_readings_are_logged_for_newest_days_only(self):
        """Log every field of recent readings without account-level values."""
        api = FrankEnergyApi("user@example.com", "password")
        api._async_ensure_access_token = AsyncMock()
        api._token = "secret-access-token"
        now = datetime(2026, 11, 30, 12, tzinfo=timezone(timedelta(hours=13)))
        responses = [
            _FakeResponse(
                {
                    "accountNumber": "secret-account",
                    "isComplete": False,
                    "readType": "actual",
                    "nextPageDate": "2026-11-29",
                    "usage": [
                        {
                            "startDate": f"{start.isoformat()}T00:00:00+13:00",
                            "kw": 1.0,
                            "costNZD": 0.1,
                            "extraField": f"marker-{start.isoformat()}",
                        }
                    ],
                }
            )
            for start, _ in _iter_date_windows(date(2026, 10, 31), date(2026, 11, 30))
        ]

        with (
            patch(
                "custom_components.frankenergy.api.aiohttp.ClientSession",
                return_value=_FakeSession(responses),
            ),
            patch(
                "custom_components.frankenergy.api.dt_util.now",
                return_value=now,
            ),
            self.assertLogs("custom_components.frankenergy.api", level="DEBUG") as logs,
        ):
            await api.get_data()

        raw = [line for line in logs.output if "Raw Frank Energy reading" in line]
        self.assertEqual(len(raw), 3)
        for line, day in zip(raw, (28, 29, 30), strict=True):
            self.assertIn(f'"extraField": "marker-2026-11-{day}"', line)
        log_output = "\n".join(logs.output)
        self.assertIn("'accountNumber'", log_output)
        self.assertIn("{'isComplete': False}", log_output)
        self.assertIn("readType actual; nextPageDate 2026-11-29", log_output)
        self.assertNotIn("secret-account", log_output)
        self.assertNotIn("secret-access-token", log_output)

    async def test_empty_readings_are_skipped(self):
        """Ignore empty readings but keep other types, such as free usage."""
        api = FrankEnergyApi("user@example.com", "password")
        api._async_ensure_access_token = AsyncMock()
        free = {
            "startDate": "2026-11-29T00:00:00+13:00",
            "kw": 1.0,
            "costNZD": 0.0,
            "type": "powerShout",
        }
        empty = {
            "startDate": "2026-11-30T00:00:00+13:00",
            "kw": None,
            "costNZD": None,
            "type": "empty",
        }
        responses = [
            *[_FakeResponse({"usage": []}) for _ in range(29)],
            _FakeResponse({"usage": [free]}),
            _FakeResponse({"usage": [empty]}),
        ]

        with (
            patch(
                "custom_components.frankenergy.api.aiohttp.ClientSession",
                return_value=_FakeSession(responses),
            ),
            patch(
                "custom_components.frankenergy.api.dt_util.now",
                return_value=datetime(
                    2026, 11, 30, 12, tzinfo=timezone(timedelta(hours=13))
                ),
            ),
        ):
            result = await api.get_data()

        self.assertEqual(result["usage"], [free])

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
