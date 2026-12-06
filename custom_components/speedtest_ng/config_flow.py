"""Config flow for Speedtest NG."""

from typing import Any, override

import probatio

from homeassistant.config_entries import (
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.core import DOMAIN as HOMEASSISTANT_DOMAIN, callback

from .const import (
    CONF_SERVER_ID,
    CONF_SERVER_NAME,
    DEFAULT_NAME,
    DEFAULT_SERVER,
    DOMAIN,
)
from .coordinator import SpeedTestConfigEntry


class SpeedTestFlowHandler(ConfigFlow, domain=DOMAIN):
    """Handle the Speedtest NG config flow."""

    VERSION = 1

    @staticmethod
    @callback
    @override
    def async_get_options_flow(
        config_entry: SpeedTestConfigEntry,
    ) -> SpeedTestOptionsFlowHandler:
        """Get the options flow for this handler."""
        return SpeedTestOptionsFlowHandler()

    @override
    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle a flow initialized by the user."""
        if self._async_current_entries():
            return self.async_abort(
                reason="single_instance_allowed",
                translation_domain=HOMEASSISTANT_DOMAIN,
            )

        if user_input is None:
            return self.async_show_form(step_id="user")

        return self.async_create_entry(title=DEFAULT_NAME, data=user_input)


class SpeedTestOptionsFlowHandler(OptionsFlowWithReload):
    """Handle Speedtest NG options."""

    def __init__(self) -> None:
        """Initialize options flow."""
        self._servers: dict = {}

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage the options."""
        errors: dict[str, str] = {}

        if user_input is not None:
            server_name = user_input[CONF_SERVER_NAME]
            if server_name != DEFAULT_SERVER:
                user_input[CONF_SERVER_ID] = self._servers[server_name]["id"]
            else:
                user_input[CONF_SERVER_ID] = None

            return self.async_create_entry(title="", data=user_input)

        coordinator = self.config_entry.runtime_data
        # No test runs at startup, so load the server list on demand.
        if len(coordinator.servers) <= 1:
            await self.hass.async_add_executor_job(coordinator.update_servers)
        self._servers = coordinator.servers

        options = {
            probatio.Optional(
                CONF_SERVER_NAME,
                default=self.config_entry.options.get(CONF_SERVER_NAME, DEFAULT_SERVER),
            ): probatio.In(self._servers.keys()),
        }

        return self.async_show_form(
            step_id="init", data_schema=probatio.Schema(options), errors=errors
        )
