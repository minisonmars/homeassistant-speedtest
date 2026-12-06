"""Speedtest NG: Speedtest.net integration built on speedtest-ng.

Tests run on demand only (no automatic polling). Trigger one with
``homeassistant.update_entity`` on any of the sensors.
"""

from functools import partial

import speedtest

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady

from .coordinator import SpeedTestConfigEntry, SpeedTestDataCoordinator

PLATFORMS = [Platform.SENSOR]


async def async_setup_entry(
    hass: HomeAssistant, config_entry: SpeedTestConfigEntry
) -> bool:
    """Set up Speedtest NG from a config entry."""
    try:
        api = await hass.async_add_executor_job(
            partial(speedtest.Speedtest, secure=True)
        )
    except speedtest.SpeedtestException as err:
        raise ConfigEntryNotReady from err

    config_entry.runtime_data = SpeedTestDataCoordinator(hass, config_entry, api)

    # No test is run here: manual-only, so nothing hits the network at startup
    # beyond fetching the Speedtest.net config above.
    await hass.config_entries.async_forward_entry_setups(config_entry, PLATFORMS)
    return True


async def async_unload_entry(
    hass: HomeAssistant, config_entry: SpeedTestConfigEntry
) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(config_entry, PLATFORMS)
