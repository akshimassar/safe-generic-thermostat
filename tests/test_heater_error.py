"""Tests for the heater_error attribute."""

import pytest

from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component

DOMAIN = "safe_generic_thermostat"
ENTITY = "climate.test"
HEATER = "switch.heater"
SENSOR = "sensor.temperature"


async def setup_thermostat(hass: HomeAssistant) -> None:
    """Set up a thermostat from YAML."""
    assert await async_setup_component(hass, "homeassistant", {})
    hass.states.async_set(SENSOR, "20")
    assert await async_setup_component(
        hass,
        "climate",
        {
            "climate": {
                "platform": DOMAIN,
                "name": "test",
                "heater": HEATER,
                "target_sensor": SENSOR,
            }
        },
    )
    await hass.async_block_till_done()


def heater_error(hass: HomeAssistant) -> bool:
    """Return the thermostat's heater_error attribute."""
    return hass.states.get(ENTITY).attributes["heater_error"]


@pytest.mark.parametrize(
    ("switch_state", "expected"),
    [
        (STATE_ON, False),
        (STATE_OFF, False),
        (STATE_UNAVAILABLE, True),
        (STATE_UNKNOWN, True),
    ],
)
async def test_heater_error_at_startup(
    hass: HomeAssistant, switch_state: str, expected: bool
) -> None:
    """The attribute follows the switch state the thermostat starts with."""
    hass.states.async_set(HEATER, switch_state)
    await setup_thermostat(hass)
    assert heater_error(hass) is expected


async def test_heater_error_switch_missing(hass: HomeAssistant) -> None:
    """A switch that doesn't exist is an error."""
    await setup_thermostat(hass)
    assert heater_error(hass) is True


@pytest.mark.parametrize("error_state", [STATE_UNAVAILABLE, STATE_UNKNOWN])
async def test_heater_error_follows_switch(
    hass: HomeAssistant, error_state: str
) -> None:
    """The attribute changes when the switch fails and recovers."""
    hass.states.async_set(HEATER, STATE_OFF)
    await setup_thermostat(hass)
    assert heater_error(hass) is False

    hass.states.async_set(HEATER, error_state)
    await hass.async_block_till_done()
    assert heater_error(hass) is True

    hass.states.async_set(HEATER, STATE_ON)
    await hass.async_block_till_done()
    assert heater_error(hass) is False


async def test_heater_error_switch_removed(hass: HomeAssistant) -> None:
    """Removing the switch entity is an error."""
    hass.states.async_set(HEATER, STATE_OFF)
    await setup_thermostat(hass)
    assert heater_error(hass) is False

    hass.states.async_remove(HEATER)
    await hass.async_block_till_done()
    assert heater_error(hass) is True
