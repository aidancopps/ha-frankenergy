# Frank Energy integration for Home Assistant

View your energy usage from Frank Energy (NZ) in Home Assistant.

## Data

Imports the last 30 days of hourly energy usage and costs from Frank Energy.
The `Frank Energy` sensor reports the most recently returned hourly usage.

![Energy Usage PNG](/homeassistant-energy-graph.png "Energy Dashboard Reporting")

## Getting started

You will need to have an existing Frank Energy account.

## Installation

Once installed, simply set-up from the `Devices and services` area.
The first field is the username and the next field is the password for your Frank Energy account.

Add `frankenergy:energy_consumption_daily` to the Energy Dashboard for energy
reporting. The cost statistic is recorded in NZD as
`frankenergy:energy_cost_daily`.

### Manually

Copy all files in the *custom_components/frankenergy* folder to your Home Assistant folder */config/custom_components/frankenergy*.

## Known issues

- The newest day can show a copy of an earlier day's usage and cost until Frank
  Energy has the real meter data
  ([#169](https://github.com/aidancopps/ha-frankenergy/issues/169)).

## Debug logging

Add this to `configuration.yaml` and restart Home Assistant:

```yaml
logger:
  logs:
    custom_components.frankenergy: debug
```

Complete usage readings are logged for the three newest days requested. Check
them for account or meter numbers before sharing.

## Acknowledgements

This integration is not supported / endorsed by, nor affiliated with, Frank Energy.
