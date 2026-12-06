"""Coordinator for Speedtest NG."""

import logging
from typing import Any, cast, override

import speedtest

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import CONF_SERVER_ID, DEFAULT_SERVER, DOMAIN

_LOGGER = logging.getLogger(__name__)

type SpeedTestConfigEntry = ConfigEntry[SpeedTestDataCoordinator]


class SpeedTestDataCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Run speed tests on demand and hold the latest result."""

    config_entry: SpeedTestConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: SpeedTestConfigEntry,
        api: speedtest.Speedtest,
    ) -> None:
        """Initialize the coordinator."""
        self.api = api
        self.servers: dict[str, dict] = {DEFAULT_SERVER: {}}
        super().__init__(
            hass,
            _LOGGER,
            config_entry=config_entry,
            name=DOMAIN,
            update_interval=None,  # manual only
        )

    def update_servers(self) -> None:
        """Refresh the list of selectable test servers."""
        test_servers = self.api.get_servers()
        test_servers_list = [
            server for servers in test_servers.values() for server in servers
        ]
        for server in sorted(
            test_servers_list,
            key=lambda server: (
                server["country"],
                server["name"],
                server["sponsor"],
            ),
        ):
            self.servers[
                f"{server['country']} - {server['sponsor']} - {server['name']}"
            ] = server

    def update_data(self) -> dict[str, Any]:
        """Run a full speed test."""
        self.update_servers()
        self.api.closest.clear()
        if server_id := self.config_entry.options.get(CONF_SERVER_ID):
            self.api.get_servers(servers=[server_id])

        best_server = self.api.get_best_server()
        _LOGGER.debug("Running speed test against server id %s", best_server["id"])
        self.api.download()
        self.api.upload()
        return cast(dict[str, Any], self.api.results.dict())

    @override
    async def _async_update_data(self) -> dict[str, Any]:
        """Run the test in the executor."""
        try:
            return await self.hass.async_add_executor_job(self.update_data)
        except speedtest.NoMatchedServers as err:
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="server_not_found",
            ) from err
        except speedtest.SpeedtestException as err:
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="update_failed",
            ) from err
