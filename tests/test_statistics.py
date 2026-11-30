"""Tests for Frank Energy statistics processing."""

from datetime import UTC, datetime, timedelta
import unittest
from unittest.mock import patch

from custom_components.frankenergy.statistics import (
    CONSUMPTION_STATISTIC_ID,
    COST_STATISTIC_ID,
    _parse_usage,
    _previous_sum,
    async_process_usage,
)


class _FakeRecorder:
    async def async_add_executor_job(self, function, *args):
        return function(*args)


class FrankEnergyStatisticsTests(unittest.IsolatedAsyncioTestCase):
    """Cover cumulative baseline and provider data processing."""

    def test_previous_sum_uses_closest_earlier_statistic(self):
        """Select the closest earlier cumulative statistic."""
        before = datetime(2026, 11, 3, tzinfo=UTC)
        statistics = [
            {"start": (before - timedelta(hours=5)).timestamp(), "sum": 5},
            {"start": (before + timedelta(hours=1)).timestamp(), "sum": 99},
            {"start": (before - timedelta(hours=1)).timestamp(), "sum": 8},
        ]

        self.assertEqual(_previous_sum(statistics, before), 8)

    def test_usage_is_sorted_and_rejects_non_hourly_timestamps(self):
        """Sort valid usage and reject timestamps outside hourly boundaries."""
        usage = [
            {
                "startDate": "2026-11-02T01:00:00+13:00",
                "kw": 2,
                "costNZD": 0.2,
            },
            {
                "startDate": "2026-11-02T00:00:00+13:00",
                "kw": 1,
                "costNZD": 0.1,
            },
        ]

        parsed = _parse_usage(usage)
        self.assertLess(parsed[0][0], parsed[1][0])

        with self.assertRaises(ValueError):
            _parse_usage(
                [
                    {
                        "startDate": "2026-11-02T00:30:00+13:00",
                        "kw": 1,
                        "costNZD": 0.1,
                    }
                ]
            )

    async def test_process_usage_preserves_cumulative_totals_and_currency(self):
        """Continue previous sums and tag cost statistics with NZD."""
        hass = object()
        recorder = _FakeRecorder()
        imported = {}
        conversions = {}

        def fake_last_statistics(_hass, _lookback, statistic_id, convert_units, _types):
            conversions[statistic_id] = convert_units
            baseline = 10 if statistic_id == CONSUMPTION_STATISTIC_ID else 50
            return {
                statistic_id: [
                    {
                        "start": datetime(2026, 11, 1, tzinfo=UTC).timestamp(),
                        "sum": baseline,
                    }
                ]
            }

        def capture_statistics(_hass, metadata, statistics):
            imported[metadata["statistic_id"]] = (metadata, list(statistics))

        with (
            patch(
                "custom_components.frankenergy.statistics.get_instance",
                return_value=recorder,
            ),
            patch(
                "custom_components.frankenergy.statistics.get_last_statistics",
                side_effect=fake_last_statistics,
            ),
            patch(
                "custom_components.frankenergy.statistics.async_add_external_statistics",
                side_effect=capture_statistics,
            ),
            self.assertLogs(
                "custom_components.frankenergy.statistics", level="DEBUG"
            ) as logs,
        ):
            await async_process_usage(
                hass,
                {
                    "usage": [
                        {
                            "startDate": "2026-11-02T01:00:00+13:00",
                            "kw": 2,
                            "costNZD": 2.5,
                        },
                        {
                            "startDate": "2026-11-02T00:00:00+13:00",
                            "kw": 1,
                            "costNZD": 1.25,
                        },
                    ]
                },
            )

        log_output = "\n".join(logs.output)
        self.assertIn("Imported 2 Frank Energy hourly usage records", log_output)
        self.assertIn("2026-11-01T11:00:00+00:00", log_output)
        self.assertIn("2026-11-01T12:00:00+00:00", log_output)
        consumption_metadata, consumption = imported[CONSUMPTION_STATISTIC_ID]
        cost_metadata, costs = imported[COST_STATISTIC_ID]
        self.assertEqual([item["sum"] for item in consumption], [11, 13])
        self.assertEqual([item["sum"] for item in costs], [51.25, 53.75])
        self.assertEqual(consumption_metadata["unit_of_measurement"], "kWh")
        self.assertEqual(cost_metadata["unit_of_measurement"], "NZD")
        self.assertIsNone(cost_metadata["unit_class"])
        self.assertTrue(conversions[CONSUMPTION_STATISTIC_ID])
        self.assertFalse(conversions[COST_STATISTIC_ID])


if __name__ == "__main__":
    unittest.main()
