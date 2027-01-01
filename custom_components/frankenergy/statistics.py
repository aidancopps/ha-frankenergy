"""Import Frank Energy usage as Home Assistant external statistics."""

import asyncio
from datetime import datetime
import logging
import math
from typing import Any

from homeassistant.components.recorder.models import (
    StatisticData,
    StatisticMeanType,
    StatisticMetaData,
)
from homeassistant.components.recorder.statistics import (
    async_add_external_statistics,
    get_last_statistics,
)
from homeassistant.components.recorder.util import get_instance
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from homeassistant.util.unit_conversion import EnergyConverter

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

STATISTICS_LOOKBACK = 1000
CONSUMPTION_STATISTIC_ID = f"{DOMAIN}:energy_consumption_daily"
CONSUMPTION_STATISTIC_NAME = "Daily energy consumption"
COST_STATISTIC_ID = f"{DOMAIN}:energy_cost_daily"
COST_STATISTIC_NAME = "Daily energy cost"
COST_UNIT = "NZD"


def _previous_sum(statistics: list[dict[str, Any]], before: datetime) -> float:
    """Return the closest cumulative sum before the imported range."""
    earlier = [
        stat
        for stat in statistics
        if stat.get("sum") is not None
        and isinstance(stat.get("start"), (int, float))
        and stat["start"] < before.timestamp()
    ]
    if not earlier:
        return 0.0
    latest = max(earlier, key=lambda stat: stat["start"])
    return float(latest["sum"])


async def _async_get_previous_sum(
    hass: HomeAssistant,
    statistic_id: str,
    before: datetime,
    *,
    convert_units: bool,
) -> float:
    """Fetch the cumulative baseline for a statistic."""
    statistics_by_id = await get_instance(hass).async_add_executor_job(
        get_last_statistics,
        hass,
        STATISTICS_LOOKBACK,
        statistic_id,
        convert_units,
        {"sum"},
    )
    return _previous_sum(statistics_by_id.get(statistic_id, []), before)


def _parse_usage(usage: list[dict[str, Any]]) -> list[tuple[datetime, float, float]]:
    """Validate and sort usage records for statistics import."""
    parsed: list[tuple[datetime, float, float]] = []
    for entry in usage:
        if not isinstance(entry, dict):
            raise TypeError("Frank Energy usage entries must be objects")
        start_value = entry.get("startDate")
        if not isinstance(start_value, str):
            raise TypeError("Frank Energy usage timestamps must be strings")
        try:
            start = datetime.fromisoformat(start_value)
        except ValueError as err:
            raise ValueError("Invalid Frank Energy usage timestamp") from err
        if start.tzinfo is None or start.minute or start.second or start.microsecond:
            raise ValueError(
                "Frank Energy usage timestamps must be timezone-aware hours"
            )

        kw = entry.get("kw")
        cost = entry.get("costNZD")
        if (
            isinstance(kw, bool)
            or not isinstance(kw, (int, float))
            or not math.isfinite(kw)
            or isinstance(cost, bool)
            or not isinstance(cost, (int, float))
            or not math.isfinite(cost)
        ):
            raise TypeError("Frank Energy usage values must be finite numbers")

        parsed.append((dt_util.as_utc(start), float(kw), float(cost)))
    return sorted(parsed, key=lambda item: item[0])


async def async_process_usage(hass: HomeAssistant, data: dict[str, Any]) -> None:
    """Import hourly consumption and cost statistics."""
    usage = data.get("usage")
    if not isinstance(usage, list):
        raise TypeError("Frank Energy response did not contain a usage list")
    if not usage:
        return

    parsed_usage = _parse_usage(usage)
    first_start = parsed_usage[0][0]
    consumption_sum, cost_sum = await asyncio.gather(
        _async_get_previous_sum(
            hass, CONSUMPTION_STATISTIC_ID, first_start, convert_units=True
        ),
        _async_get_previous_sum(
            hass, COST_STATISTIC_ID, first_start, convert_units=False
        ),
    )

    consumption_statistics: list[StatisticData] = []
    cost_statistics: list[StatisticData] = []
    for start, kwh, cost in parsed_usage:
        consumption_sum += kwh
        cost_sum += cost
        consumption_statistics.append(
            StatisticData(
                start=start,
                state=kwh,
                sum=round(consumption_sum, 2),
            )
        )
        cost_statistics.append(
            StatisticData(
                start=start,
                state=cost,
                sum=round(cost_sum, 2),
            )
        )

    consumption_metadata = StatisticMetaData(
        mean_type=StatisticMeanType.NONE,
        has_sum=True,
        name=CONSUMPTION_STATISTIC_NAME,
        source=DOMAIN,
        statistic_id=CONSUMPTION_STATISTIC_ID,
        unit_class=EnergyConverter.UNIT_CLASS,
        unit_of_measurement="kWh",
    )
    cost_metadata = StatisticMetaData(
        mean_type=StatisticMeanType.NONE,
        has_sum=True,
        name=COST_STATISTIC_NAME,
        source=DOMAIN,
        statistic_id=COST_STATISTIC_ID,
        unit_class=None,
        unit_of_measurement=COST_UNIT,
    )

    async_add_external_statistics(hass, consumption_metadata, consumption_statistics)
    async_add_external_statistics(hass, cost_metadata, cost_statistics)
    _LOGGER.debug(
        "Imported %d Frank Energy hourly usage records spanning %s through %s",
        len(parsed_usage),
        parsed_usage[0][0].isoformat(),
        parsed_usage[-1][0].isoformat(),
    )
