# Safe Generic Thermostat

A Home Assistant custom component: a fork of the core
[Generic Thermostat](https://www.home-assistant.io/integrations/generic_thermostat/)
(`generic_thermostat`) that handles an unavailable or broken temperature sensor.

## Why a fork

When its temperature sensor becomes unavailable, the core Generic Thermostat keeps working with
the last temperature it saw and leaves the heater or cooler as it is. Nothing shows that the
sensor is gone, and a heater can stay on, or off, indefinitely.

I proposed a fix to Home Assistant core in
[pull request 167290](https://github.com/home-assistant/core/pull/167290). It stayed open for
about six months and was then closed: the core team made Generic Thermostat feature frozen and
pointed to the template climate entity instead. Template climate entities don't solve this
problem for a switch-and-sensor thermostat, so I keep the change here as a separate component.

## What it adds

- **Sensor errors are visible.** When the sensor is unavailable, unknown or reports a value that
  isn't a number, the thermostat's current temperature becomes empty and the attribute
  `sensor_error` is `true`.
- **Sensor error action** (`sensor_error_action`), what to do with the switch while the sensor
  is in error:
  - `keep` (default): leave the switch as it is, like the core component;
  - `force_off`: turn it off;
  - `force_on`: turn it on, for example as frost protection for water floor heating.

  The action also applies when the sensor is already broken at startup, after a 60-second grace
  period so sensors that are still loading aren't treated as errors. It follows the existing
  minimum run time, cooldown, maximum run time and keep-alive settings.
- **Heater errors are visible.** The attribute `heater_error` is `true` while the heater or
  cooler switch is missing or neither on nor off (unavailable or unknown). The thermostat still
  treats such a switch as off. A switch group stays available while any member is, so to see a
  single dead member, turn on the group's "All entities" option: the group is then unknown while
  any member is unavailable.
- **Fix:** the recheck after the minimum run time or cooldown now happens when that time is up,
  instead of later (the core component adds the elapsed time instead of subtracting it).

Everything else works as in the core component, which this fork is based on as of June 2026.

## Installation

With [HACS](https://hacs.xyz/): add `https://github.com/akshimassar/safe-generic-thermostat` as a
custom repository of type Integration, install Safe Generic Thermostat and restart Home
Assistant.

Manually: copy `custom_components/safe_generic_thermostat` into the `custom_components` folder
of your Home Assistant configuration and restart Home Assistant.

## Configuration

Set it up in the UI (Settings → Devices & services → Helpers → Safe Generic Thermostat), or in
YAML with the same options as the core component plus `sensor_error_action`:

```yaml
climate:
  - platform: safe_generic_thermostat
    name: Garage Thermostat
    unique_id: garage_thermostat
    heater: switch.garage_floor_heater
    target_sensor: sensor.garage_temperature
    min_cycle_duration:
      minutes: 5
    sensor_error_action: force_on
```

## Development

The tests use
[pytest-homeassistant-custom-component](https://github.com/MatthewFlamm/pytest-homeassistant-custom-component):

```sh
python -m venv .venv
.venv/bin/pip install -r requirements_test.txt
.venv/bin/pytest -q
```

## License

Apache License 2.0, as Home Assistant core; see [LICENSE](LICENSE). This is a modified copy of
the `generic_thermostat` component from
[Home Assistant core](https://github.com/home-assistant/core). The git history starts with the
unmodified upstream files, so every change is visible.
