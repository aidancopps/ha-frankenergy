"""Data update coordinator for Frank Energy."""

from datetime import timedelta
import logging
from typing import Any

import aiohttp
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import (
    FrankEnergyApi,
    FrankEnergyAuthenticationError,
    FrankEnergyError,
)
from .const import DOMAIN
from .statistics import async_process_usage

_LOGGER = logging.getLogger(__name__)

UPDATE_INTERVAL = timedelta(hours=1)


class FrankEnergyDataUpdateCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Fetch usage data and import its long-term statistics."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        api: FrankEnergyApi,
    ) -> None:
        """Initialize the coordinator."""
        self.api = api
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch current usage and write external statistics."""
        try:
            data = await self.api.get_data()
        except FrankEnergyAuthenticationError as err:
            raise ConfigEntryAuthFailed("Frank Energy authentication failed") from err
        except (aiohttp.ClientError, TimeoutError, FrankEnergyError) as err:
            raise UpdateFailed(f"Unable to fetch Frank Energy usage: {err}") from err

        try:
            await async_process_usage(self.hass, data)
        except (HomeAssistantError, TypeError, ValueError) as err:
            raise UpdateFailed(
                f"Unable to import Frank Energy statistics: {err}"
            ) from err

        usage = data["usage"]
        return usage[-1] if usage else {}
