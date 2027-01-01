"""Frank Energy API client."""

from collections.abc import Iterator, Mapping
from datetime import date, datetime, timedelta
import json
import logging
import math
from time import monotonic
from typing import Any
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

import aiohttp

from homeassistant.util import dt as dt_util

_LOGGER = logging.getLogger(__name__)

_REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=30)
_TOKEN_REFRESH_MARGIN = timedelta(minutes=5).total_seconds()
_COPIED_DAY_PERIOD = timedelta(days=3)
_EMPTY_READING_TYPE = "empty"
_MIN_HOURS_IN_DAY = 23
_RAW_USAGE_LOG_PERIOD = timedelta(days=3)


class FrankEnergyError(Exception):
    """Base exception for Frank Energy errors."""


class FrankEnergyAuthenticationError(FrankEnergyError):
    """Authentication with Frank Energy failed."""


class FrankEnergyApiError(FrankEnergyError):
    """A Frank Energy API response was invalid or unsuccessful."""


def _iter_date_windows(start: date, end: date) -> Iterator[tuple[date, date]]:
    """Yield a window for each date, including the last.

    The provider's website requests one day by sending it as both the start and
    end date.
    """
    day = start
    while day <= end:
        yield day, day
        day += timedelta(days=1)


def _hold_back_copied_days(
    usage: list[dict[str, Any]], today: date
) -> list[dict[str, Any]]:
    """Remove the newest days while they exactly repeat an earlier day.

    The provider can fill a day it has no meter data for with a copy of an
    earlier day, labelled as actual usage.
    """
    days: dict[date, list[dict[str, Any]]] = {}
    for entry in usage:
        day = datetime.fromisoformat(entry["startDate"]).date()
        days.setdefault(day, []).append(entry)
    readings = {day: [entry["kw"] for entry in days[day]] for day in sorted(days)}

    while readings:
        newest = max(readings)
        values = readings.pop(newest)
        # A flat day, such as one without any usage, can genuinely repeat.
        if (
            newest <= today - _COPIED_DAY_PERIOD
            or len(values) < _MIN_HOURS_IN_DAY
            or len(set(values)) == 1
        ):
            break
        source = next((day for day, kw in readings.items() if kw == values), None)
        if source is None:
            break
        _LOGGER.debug(
            "Holding back Frank Energy usage for %s because it is a copy of %s",
            newest,
            source,
        )
        del days[newest]

    return [entry for day in sorted(days) for entry in days[day]]


def _log_raw_usage(
    data: dict[str, Any], usage: list[Any], start: date, end: date
) -> None:
    """Log complete usage readings to show how provisional data is marked.

    Most response-level values are omitted because they may identify the
    account.
    """
    if not _LOGGER.isEnabledFor(logging.DEBUG):
        return
    _LOGGER.debug(
        "Raw Frank Energy response for window %s through %s: fields %s; flags %s; "
        "readType %s; nextPageDate %s",
        start,
        end,
        sorted(data),
        {key: value for key, value in data.items() if isinstance(value, bool)},
        data.get("readType"),
        data.get("nextPageDate"),
    )
    for entry in usage:
        _LOGGER.debug(
            "Raw Frank Energy reading for window %s through %s: %s",
            start,
            end,
            json.dumps(entry, sort_keys=True, default=str),
        )


def _get_auth_code(location: str) -> str:
    """Extract the OAuth authorization code from the redirect location."""
    query = parse_qs(urlsplit(location).query)
    if "error" in query:
        raise FrankEnergyAuthenticationError(
            "Frank Energy rejected the supplied credentials"
        )
    if not (codes := query.get("code")):
        raise FrankEnergyAuthenticationError(
            "Frank Energy did not return an authorization code"
        )
    return codes[0]


async def _async_response_json(
    response: aiohttp.ClientResponse,
) -> dict[str, Any]:
    """Return a JSON object from a provider response."""
    try:
        response_data = await response.json()
    except (aiohttp.ContentTypeError, json.JSONDecodeError) as err:
        raise FrankEnergyApiError(
            "Frank Energy returned an invalid JSON response"
        ) from err
    if not isinstance(response_data, dict):
        raise FrankEnergyApiError("Frank Energy returned an invalid JSON object")
    return response_data


def _raise_http_error(
    response: aiohttp.ClientResponse,
    operation: str,
    *,
    authentication: bool = False,
) -> None:
    """Raise a sanitized error for unsuccessful provider responses."""
    if response.status < 400:
        return
    error = (
        FrankEnergyAuthenticationError
        if authentication and response.status in (400, 401)
        else FrankEnergyApiError
    )
    raise error(f"{operation} failed with HTTP {response.status}")


class FrankEnergyApi:
    """Client for Frank Energy authentication and usage endpoints."""

    def __init__(self, email: str, password: str) -> None:
        """Initialize the API client."""
        self._client_id = "9b63be56-54d0-4706-bfb5-69707d4f4f89"
        self._redirect_uri = "eol://oauth/redirect"
        self._url_token_base = "https://auth.energyonline.co.nz/auth.energyonline.co.nz"
        self._url_data_base = "https://web-api.energyonline.co.nz"
        self._policy = "B2C_1A_signin"

        self._email = email
        self._password = password
        self._token: str | None = None
        self._refresh_token: str | None = None
        self._access_token_expires_at: float | None = None
        self._refresh_token_expires_at: float | None = None

    @staticmethod
    def get_setting_json(page: str) -> Mapping[str, Any] | None:
        """Extract the provider's JSON settings from the authorization page."""
        for line in page.splitlines():
            if line.startswith("var SETTINGS = ") and line.endswith(";"):
                json_string = line.removeprefix("var SETTINGS = ").removesuffix(";")
                try:
                    settings = json.loads(json_string)
                except json.JSONDecodeError as err:
                    raise FrankEnergyAuthenticationError(
                        "Frank Energy returned an invalid sign-in page"
                    ) from err
                return settings if isinstance(settings, dict) else None
        return None

    @staticmethod
    def _lifetime(response_data: Mapping[str, Any], key: str) -> float:
        """Read a positive token lifetime from an OAuth response."""
        try:
            lifetime = float(response_data[key])
        except (KeyError, TypeError, ValueError) as err:
            raise FrankEnergyAuthenticationError(
                "Frank Energy returned incomplete token information"
            ) from err
        if not math.isfinite(lifetime) or lifetime <= 0:
            raise FrankEnergyAuthenticationError(
                "Frank Energy returned invalid token expiry information"
            )
        return lifetime

    def _store_token_response(
        self, response_data: Mapping[str, Any], *, require_refresh_token: bool
    ) -> tuple[float, float | None]:
        """Store returned tokens without exposing them in logs."""
        access_token = response_data.get("access_token")
        if not isinstance(access_token, str) or not access_token:
            raise FrankEnergyAuthenticationError(
                "Frank Energy did not return an access token"
            )

        access_lifetime = self._lifetime(response_data, "expires_in")
        refresh_token = response_data.get("refresh_token")
        if require_refresh_token and (
            not isinstance(refresh_token, str) or not refresh_token
        ):
            raise FrankEnergyAuthenticationError(
                "Frank Energy did not return a refresh token"
            )

        refresh_lifetime: float | None = None
        if isinstance(refresh_token, str) and refresh_token:
            if "refresh_token_expires_in" in response_data:
                refresh_lifetime = self._lifetime(
                    response_data, "refresh_token_expires_in"
                )
            elif require_refresh_token:
                raise FrankEnergyAuthenticationError(
                    "Frank Energy did not return refresh token expiry information"
                )

        self._token = access_token
        self._access_token_expires_at = monotonic() + access_lifetime

        if isinstance(refresh_token, str) and refresh_token:
            self._refresh_token = refresh_token
            if refresh_lifetime is not None:
                self._refresh_token_expires_at = monotonic() + refresh_lifetime
        return access_lifetime, refresh_lifetime

    async def get_refresh_token(self) -> None:
        """Sign in with the configured credentials and obtain OAuth tokens."""
        _LOGGER.debug("Starting Frank Energy credential sign-in")
        jar = aiohttp.CookieJar(quote_cookie=False)
        async with aiohttp.ClientSession(
            cookie_jar=jar, timeout=_REQUEST_TIMEOUT
        ) as session:
            url = f"{self._url_token_base}/oauth2/v2.0/authorize"
            scope = f"openid offline_access {self._client_id}"
            params = {
                "p": self._policy,
                "client_id": self._client_id,
                "response_type": "code",
                "response_mode": "query",
                "scope": scope,
                "redirect_uri": self._redirect_uri,
            }

            _LOGGER.debug("Requesting Frank Energy sign-in page")
            async with session.get(url, params=params) as response:
                _raise_http_error(response, "Authorization request")
                _LOGGER.debug(
                    "Received Frank Energy sign-in page (HTTP %s)", response.status
                )
                response_text = await response.text()

            settings = self.get_setting_json(response_text)
            if (
                not settings
                or not (trans_id := settings.get("transId"))
                or not (csrf := settings.get("csrf"))
            ):
                raise FrankEnergyAuthenticationError(
                    "Frank Energy returned an invalid sign-in page"
                )

            url = f"{self._url_token_base}/{self._policy}/SelfAsserted"
            params = {"tx": trans_id, "p": self._policy}
            payload = {"request_type": "RESPONSE", "email": self._email}
            headers = {"X-CSRF-TOKEN": csrf}
            _LOGGER.debug("Submitting Frank Energy sign-in email step")
            async with session.post(
                url, params=params, headers=headers, data=payload
            ) as response:
                _raise_http_error(response, "Email validation", authentication=True)
                _LOGGER.debug(
                    "Frank Energy sign-in email step completed (HTTP %s)",
                    response.status,
                )

            url = f"{self._url_token_base}/{self._policy}/api/SelfAsserted/confirmed"
            params = {"csrf_token": csrf, "tx": trans_id, "p": self._policy}
            _LOGGER.debug("Confirming Frank Energy sign-in challenge")
            async with session.get(url, params=params) as response:
                _raise_http_error(response, "CSRF confirmation")
                csrf_cookie = response.cookies.get("x-ms-cpim-csrf")
                if csrf_cookie is None:
                    raise FrankEnergyAuthenticationError(
                        "Frank Energy did not return a CSRF cookie"
                    )
                csrf = csrf_cookie.value
                _LOGGER.debug("Frank Energy sign-in challenge confirmed")

            payload = {
                "request_type": "RESPONSE",
                "signInName": self._email,
                "password": self._password,
            }
            headers = {"X-CSRF-TOKEN": csrf}
            params = {"tx": trans_id, "p": self._policy}
            url = f"{self._url_token_base}/{self._policy}/SelfAsserted"
            _LOGGER.debug("Submitting Frank Energy account credentials")
            async with session.post(
                url,
                params=params,
                headers=headers,
                data=payload,
            ) as response:
                _raise_http_error(
                    response, "Credential validation", authentication=True
                )
                _LOGGER.debug(
                    "Frank Energy credential submission completed (HTTP %s)",
                    response.status,
                )

            url = (
                f"{self._url_token_base}/{self._policy}/api/"
                "CombinedSigninAndSignup/confirmed"
            )
            params = {
                "rememberMe": "false",
                "csrf_token": csrf,
                "tx": trans_id,
                "p": self._policy,
            }
            _LOGGER.debug("Confirming Frank Energy sign-in")
            async with session.get(
                url, params=params, allow_redirects=False
            ) as response:
                _raise_http_error(response, "Sign-in confirmation")
                authorization_code = _get_auth_code(
                    response.headers.get("Location", "")
                )
                _LOGGER.debug(
                    "Frank Energy sign-in confirmed (HTTP %s)", response.status
                )

            url = f"{self._url_token_base}/{self._policy}/oauth2/v2.0/token"
            params = {
                "p": self._policy,
                "grant_type": "authorization_code",
                "client_id": self._client_id,
                "scope": scope,
                "redirect_uri": self._redirect_uri,
                "code": authorization_code,
            }
            _LOGGER.debug("Exchanging Frank Energy authorization code for tokens")
            async with session.get(url, params=params) as response:
                _raise_http_error(response, "Token exchange", authentication=True)
                response_data = await _async_response_json(response)
                _LOGGER.debug(
                    "Frank Energy token exchange completed (HTTP %s)",
                    response.status,
                )

        access_lifetime, refresh_lifetime = self._store_token_response(
            response_data, require_refresh_token=True
        )
        if refresh_lifetime is None:
            raise FrankEnergyAuthenticationError(
                "Frank Energy did not return refresh token expiry information"
            )
        _LOGGER.debug(
            "Frank Energy sign-in completed; access token expires in %.0f seconds "
            "and refresh token in %.0f seconds",
            access_lifetime,
            refresh_lifetime,
        )

    async def get_api_token(self) -> None:
        """Refresh the access token using the refresh token."""
        if not self._refresh_token:
            raise FrankEnergyAuthenticationError(
                "Frank Energy refresh token is unavailable"
            )

        token_data = {
            "p": self._policy,
            "grant_type": "refresh_token",
            "client_id": self._client_id,
            "refresh_token": self._refresh_token,
        }
        jar = aiohttp.CookieJar(quote_cookie=False)
        _LOGGER.debug("Requesting a Frank Energy access-token refresh")
        async with aiohttp.ClientSession(
            cookie_jar=jar, timeout=_REQUEST_TIMEOUT
        ) as session:
            url = f"{self._url_token_base}/oauth2/v2.0/token"
            async with session.post(
                url, params={"p": self._policy}, data=token_data
            ) as response:
                _raise_http_error(response, "Token refresh", authentication=True)
                response_data = await _async_response_json(response)
                _LOGGER.debug(
                    "Frank Energy access-token refresh response received (HTTP %s)",
                    response.status,
                )

        access_lifetime, _ = self._store_token_response(
            response_data, require_refresh_token=False
        )
        _LOGGER.debug(
            "Frank Energy access-token refresh completed; access token expires in "
            "%.0f seconds",
            access_lifetime,
        )

    async def _async_ensure_access_token(self) -> None:
        """Ensure a valid access token is available before making API requests."""
        refresh_threshold = monotonic() + _TOKEN_REFRESH_MARGIN
        if (
            not self._refresh_token
            or self._refresh_token_expires_at is None
            or self._refresh_token_expires_at <= refresh_threshold
        ):
            _LOGGER.debug(
                "Frank Energy refresh token is missing or expiring soon; "
                "starting credential sign-in"
            )
            await self.get_refresh_token()
            return

        if (
            not self._token
            or self._access_token_expires_at is None
            or self._access_token_expires_at <= refresh_threshold
        ):
            _LOGGER.debug(
                "Frank Energy access token is missing or expiring soon; "
                "attempting refresh-token grant"
            )
            try:
                await self.get_api_token()
            except FrankEnergyAuthenticationError:
                _LOGGER.debug(
                    "Frank Energy refresh-token grant was rejected; "
                    "falling back to credential sign-in"
                )
                await self.get_refresh_token()
        else:
            _LOGGER.debug("Frank Energy access token is still valid")

    async def get_data(self) -> dict[str, Any]:
        """Fetch and merge the last 30 days of hourly usage."""
        await self._async_ensure_access_token()

        headers = {
            "authorization": f"Bearer {self._token}",
            "Brand-Id": "GEOL",
            "Cache-Control": "no-cache,no-store,must-revalidate,max-age=0",
            "Pragma": "no-cache",
            "Expires": "0",
            "Accept": "application/json, text/plain, */*",
        }

        to_date = dt_util.now()
        from_date = to_date - timedelta(days=30)
        request_start = from_date.date()
        request_end = to_date.date()
        _LOGGER.debug(
            "Fetching Frank Energy hourly usage for %s through %s",
            request_start,
            request_end,
        )
        url = f"{self._url_data_base}/v2/private/electricity/site-usage"
        usage_by_start: dict[str, dict[str, Any]] = {}
        first_response: dict[str, Any] | None = None
        returned_record_count = 0
        empty_record_count = 0
        request_count = 0

        jar = aiohttp.CookieJar(quote_cookie=False)
        async with aiohttp.ClientSession(
            cookie_jar=jar, timeout=_REQUEST_TIMEOUT
        ) as session:
            for chunk_start, chunk_end in _iter_date_windows(request_start, request_end):
                params = {
                    "startDate": chunk_start.isoformat(),
                    "endDate": chunk_end.isoformat(),
                    "intervalType": "HOURLY",
                }
                request_count += 1
                _LOGGER.debug(
                    "Requesting Frank Energy usage window %s through %s",
                    chunk_start,
                    chunk_end,
                )
                request_headers = {**headers, "Correlation-ID": str(uuid4())}
                async with session.post(
                    url,
                    headers=request_headers,
                    json=params,
                ) as response:
                    if response.status != 200:
                        error_body = (await response.text(errors="replace"))[:1000]
                        raise FrankEnergyApiError(
                            f"Usage request failed with HTTP {response.status} "
                            f"{response.reason}: {error_body or '<empty>'}"
                        )
                    data = await _async_response_json(response)

                usage = data.get("usage")
                if not isinstance(usage, list):
                    raise FrankEnergyApiError(
                        "Frank Energy usage response did not contain a usage list"
                    )
                if chunk_end > request_end - _RAW_USAGE_LOG_PERIOD:
                    _log_raw_usage(data, usage, chunk_start, chunk_end)
                if first_response is None:
                    first_response = data.copy()

                window_first_start: datetime | None = None
                window_last_start: datetime | None = None
                for entry in usage:
                    if not isinstance(entry, dict):
                        raise FrankEnergyApiError(
                            "Frank Energy returned an invalid usage entry"
                        )
                    if entry.get("type") == _EMPTY_READING_TYPE:
                        empty_record_count += 1
                        continue
                    start_date = entry.get("startDate")
                    try:
                        parsed_start = (
                            datetime.fromisoformat(start_date)
                            if isinstance(start_date, str)
                            else None
                        )
                    except ValueError as err:
                        raise FrankEnergyApiError(
                            "Frank Energy returned an invalid usage timestamp"
                        ) from err
                    if parsed_start is None or parsed_start.tzinfo is None:
                        raise FrankEnergyApiError(
                            "Frank Energy returned an invalid usage timestamp"
                        )
                    for field in ("kw", "costNZD"):
                        value = entry.get(field)
                        if (
                            isinstance(value, bool)
                            or not isinstance(value, (int, float))
                            or not math.isfinite(value)
                        ):
                            raise FrankEnergyApiError(
                                f"Frank Energy returned an invalid {field} value"
                            )
                    if (
                        window_first_start is None
                        or parsed_start < window_first_start
                    ):
                        window_first_start = parsed_start
                    if window_last_start is None or parsed_start > window_last_start:
                        window_last_start = parsed_start
                    usage_by_start.setdefault(start_date, entry)
                returned_record_count += len(usage)
                if window_first_start is None or window_last_start is None:
                    _LOGGER.debug(
                        "Frank Energy returned no usage records for window %s through %s",
                        chunk_start,
                        chunk_end,
                    )
                else:
                    _LOGGER.debug(
                        "Frank Energy returned %d usage records for window %s through "
                        "%s; data timestamps span %s through %s",
                        len(usage),
                        chunk_start,
                        chunk_end,
                        window_first_start.isoformat(),
                        window_last_start.isoformat(),
                    )

        if first_response is None:
            _LOGGER.debug("Frank Energy usage request completed without any windows")
            return {"usage": []}

        if empty_record_count:
            _LOGGER.debug(
                "Skipped %d empty Frank Energy usage records", empty_record_count
            )
        first_response["usage"] = _hold_back_copied_days(
            sorted(
                usage_by_start.values(),
                key=lambda entry: datetime.fromisoformat(entry["startDate"]),
            ),
            request_end,
        )
        if first_response["usage"]:
            first_start = first_response["usage"][0]["startDate"]
            last_start = first_response["usage"][-1]["startDate"]
            _LOGGER.debug(
                "Frank Energy usage fetch completed: %d unique records spanning %s "
                "through %s (%d overlapping records across %d requests)",
                len(first_response["usage"]),
                first_start,
                last_start,
                returned_record_count - empty_record_count - len(usage_by_start),
                request_count,
            )
        else:
            _LOGGER.debug(
                "Frank Energy returned no usage records for requested range %s through %s",
                request_start,
                request_end,
            )
        return first_response
