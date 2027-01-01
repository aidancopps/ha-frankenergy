"""Config flow for Frank Energy."""

import logging

import aiohttp
from homeassistant import config_entries
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD
from homeassistant.exceptions import HomeAssistantError
import homeassistant.helpers.config_validation as cv
import voluptuous as vol

from .api import (
    FrankEnergyApi,
    FrankEnergyAuthenticationError,
    FrankEnergyError,
)
from .const import DOMAIN, SENSOR_NAME

_LOGGER = logging.getLogger(__name__)


async def _async_validate_credentials(email: str, password: str) -> str | None:
    """Return a config-flow error key if credentials cannot be validated."""
    try:
        await FrankEnergyApi(email, password).get_refresh_token()
    except FrankEnergyAuthenticationError:
        return "invalid_auth"
    except aiohttp.ClientError:
        return "cannot_connect"
    except TimeoutError:
        return "cannot_connect"
    except FrankEnergyError:
        _LOGGER.exception("Unexpected error validating Frank Energy credentials")
        return "unknown"
    return None


class FrankEnergyConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Set up Frank Energy credentials."""

    VERSION = 1
    _reauth_entry: ConfigEntry | None = None

    async def async_step_user(self, user_input=None):
        """Validate credentials and create the config entry."""
        errors: dict[str, str] = {}
        if user_input is not None:
            email = user_input[CONF_EMAIL].strip()
            error = await _async_validate_credentials(email, user_input[CONF_PASSWORD])
            if error is None:
                await self.async_set_unique_id(email.casefold())
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=SENSOR_NAME,
                    data={
                        CONF_EMAIL: email,
                        CONF_PASSWORD: user_input[CONF_PASSWORD],
                    },
                )
            errors["base"] = error

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_EMAIL): cv.string,
                    vol.Required(CONF_PASSWORD): cv.string,
                }
            ),
            errors=errors,
        )

    async def async_step_reauth(self, entry_data):
        """Start reauthenticating a config entry."""
        self._reauth_entry = self.hass.config_entries.async_get_entry(
            self.context["entry_id"]
        )
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        """Validate replacement credentials and reload the config entry."""
        if self._reauth_entry is None:
            raise HomeAssistantError("Frank Energy reauth entry is unavailable")

        errors: dict[str, str] = {}
        if user_input is not None:
            email = user_input[CONF_EMAIL].strip()
            error = await _async_validate_credentials(email, user_input[CONF_PASSWORD])
            if error is None:
                self.hass.config_entries.async_update_entry(
                    self._reauth_entry,
                    data={
                        CONF_EMAIL: email,
                        CONF_PASSWORD: user_input[CONF_PASSWORD],
                    },
                )
                await self.hass.config_entries.async_reload(self._reauth_entry.entry_id)
                return self.async_abort(reason="reauth_successful")
            errors["base"] = error

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_EMAIL,
                        default=self._reauth_entry.data.get(CONF_EMAIL, ""),
                    ): cv.string,
                    vol.Required(CONF_PASSWORD): cv.string,
                }
            ),
            errors=errors,
        )
