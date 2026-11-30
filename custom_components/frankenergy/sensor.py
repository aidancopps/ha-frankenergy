"""Frank Energy sensors."""

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfEnergy
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import FrankEnergyDataUpdateCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Frank Energy usage sensor."""
    coordinator: FrankEnergyDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([FrankEnergyUsageSensor(coordinator)])


class FrankEnergyUsageSensor(
    CoordinatorEntity[FrankEnergyDataUpdateCoordinator], SensorEntity
):
    """Show the most recently reported hourly energy usage."""

    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_name = "Frank Energy"
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_unique_id = DOMAIN

    @property
    def native_value(self) -> float | None:
        """Return the latest hourly consumption in kWh."""
        value = self.coordinator.data.get("kw")
        return float(value) if value is not None else None
