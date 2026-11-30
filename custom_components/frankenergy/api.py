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
_USAGE_REQUEST_WINDOW = timedelta(days=3)


class FrankEnergyError(Exception):
    """Base exception for Frank Energy errors."""


class FrankEnergyAuthenticationError(FrankEnergyError):
    """Authentication with Frank Energy failed."""


class FrankEnergyApiError(FrankEnergyError):
    """A Frank Energy API response was invalid or unsuccessful."""


def _iter_date_windows(start: date, end: date) -> Iterator[tuple[date, date]]:
    """Yield date-only API windows with a shared boundary between windows."""
    chunk_start = start
    while chunk_start < end:
        chunk_end = min(
            chunk_start + _USAGE_REQUEST_WINDOW,
            end,
        )
        yield chunk_start, chunk_end
        chunk_start = chunk_end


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
    ) -> None:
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

    async def get_refresh_token(self) -> None:
        """Sign in with the configured credentials and obtain OAuth tokens."""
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

            async with session.get(url, params=params) as response:
                _raise_http_error(response, "Authorization request")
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
            async with session.post(
                url, params=params, headers=headers, data=payload
            ) as response:
                _raise_http_error(response, "Email validation", authentication=True)

            url = f"{self._url_token_base}/{self._policy}/api/SelfAsserted/confirmed"
            params = {"csrf_token": csrf, "tx": trans_id, "p": self._policy}
            async with session.get(url, params=params) as response:
                _raise_http_error(response, "CSRF confirmation")
                csrf_cookie = response.cookies.get("x-ms-cpim-csrf")
                if csrf_cookie is None:
                    raise FrankEnergyAuthenticationError(
                        "Frank Energy did not return a CSRF cookie"
                    )
                csrf = csrf_cookie.value

            payload = {
                "request_type": "RESPONSE",
                "signInName": self._email,
                "password": self._password,
            }
            headers = {"X-CSRF-TOKEN": csrf}
            params = {"tx": trans_id, "p": self._policy}
            url = f"{self._url_token_base}/{self._policy}/SelfAsserted"
            async with session.post(
                url,
                params=params,
                headers=headers,
                data=payload,
            ) as response:
                _raise_http_error(
                    response, "Credential validation", authentication=True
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
            async with session.get(
                url, params=params, allow_redirects=False
            ) as response:
                _raise_http_error(response, "Sign-in confirmation")
                authorization_code = _get_auth_code(
                    response.headers.get("Location", "")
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
            async with session.get(url, params=params) as response:
                _raise_http_error(response, "Token exchange", authentication=True)
                response_data = await _async_response_json(response)

        self._store_token_response(response_data, require_refresh_token=True)
        _LOGGER.debug("Frank Energy sign-in completed")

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
        async with aiohttp.ClientSession(
            cookie_jar=jar, timeout=_REQUEST_TIMEOUT
        ) as session:
            url = f"{self._url_token_base}/oauth2/v2.0/token"
            async with session.post(
                url, params={"p": self._policy}, data=token_data
            ) as response:
                _raise_http_error(response, "Token refresh", authentication=True)
                response_data = await _async_response_json(response)

        self._store_token_response(response_data, require_refresh_token=False)

    async def _async_ensure_access_token(self) -> None:
        """Ensure a valid access token is available before making API requests."""
        refresh_threshold = monotonic() + _TOKEN_REFRESH_MARGIN
        if (
            not self._refresh_token
            or self._refresh_token_expires_at is None
            or self._refresh_token_expires_at <= refresh_threshold
        ):
            await self.get_refresh_token()
            return

        if (
            not self._token
            or self._access_token_expires_at is None
            or self._access_token_expires_at <= refresh_threshold
        ):
            try:
                await self.get_api_token()
            except FrankEnergyAuthenticationError:
                await self.get_refresh_token()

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
        url = f"{self._url_data_base}/v2/private/electricity/site-usage"
        usage_by_start: dict[str, dict[str, Any]] = {}
        first_response: dict[str, Any] | None = None

        jar = aiohttp.CookieJar(quote_cookie=False)
        async with aiohttp.ClientSession(
            cookie_jar=jar, timeout=_REQUEST_TIMEOUT
        ) as session:
            for chunk_start, chunk_end in _iter_date_windows(
                from_date.date(), to_date.date()
            ):
                params = {
                    "startDate": chunk_start.isoformat(),
                    "endDate": chunk_end.isoformat(),
                    "intervalType": "HOURLY",
                }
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
                if first_response is None:
                    first_response = data.copy()

                for entry in usage:
                    if not isinstance(entry, dict):
                        raise FrankEnergyApiError(
                            "Frank Energy returned an invalid usage entry"
                        )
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
                    usage_by_start.setdefault(start_date, entry)

        if first_response is None:
            return {"usage": []}

        first_response["usage"] = sorted(
            usage_by_start.values(),
            key=lambda entry: datetime.fromisoformat(entry["startDate"]),
        )
        return first_response
