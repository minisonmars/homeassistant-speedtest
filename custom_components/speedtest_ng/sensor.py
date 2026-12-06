"""Speedtest NG sensors."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, cast, override

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import UnitOfDataRate, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.typing import StateType
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    ATTR_BYTES_RECEIVED,
    ATTR_BYTES_SENT,
    ATTR_DISTANCE,
    ATTR_JITTER,
    ATTR_LATITUDE,
    ATTR_LONGITUDE,
    ATTR_SERVER_COUNTRY,
    ATTR_SERVER_ID,
    ATTR_SERVER_NAME,
    ATTR_SERVER_SPONSOR,
    ATTRIBUTION,
    DEFAULT_NAME,
    DOMAIN,
)
from .coordinator import SpeedTestConfigEntry, SpeedTestDataCoordinator


@dataclass(frozen=True)
class SpeedtestSensorEntityDescription(SensorEntityDescription):
    """Class describing Speedtest sensor entities."""

    value: Callable = round


SENSOR_TYPES: tuple[SpeedtestSensorEntityDescription, ...] = (
    SpeedtestSensorEntityDescription(
        key="ping",
        translation_key="ping",
        native_unit_of_measurement=UnitOfTime.MILLISECONDS,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=SensorDeviceClass.DURATION,
    ),
    SpeedtestSensorEntityDescription(
        key="download",
        translation_key="download",
        native_unit_of_measurement=UnitOfDataRate.MEGABITS_PER_SECOND,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=SensorDeviceClass.DATA_RATE,
        value=lambda value: round(value / 10**6, 2),
    ),
    SpeedtestSensorEntityDescription(
        key="upload",
        translation_key="upload",
        native_unit_of_measurement=UnitOfDataRate.MEGABITS_PER_SECOND,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=SensorDeviceClass.DATA_RATE,
        value=lambda value: round(value / 10**6, 2),
    ),
    SpeedtestSensorEntityDescription(
        key="server",
        translation_key="server",
        icon="mdi:map-marker-radius",
        value=lambda server: (
            f"{server['name']}, {server['country']}" if server.get("name") else None
        ),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: SpeedTestConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the Speedtest NG sensors."""
    coordinator = config_entry.runtime_data
    async_add_entities(
        SpeedtestSensor(coordinator, description) for description in SENSOR_TYPES
    )


class SpeedtestSensor(CoordinatorEntity[SpeedTestDataCoordinator], SensorEntity):
    """A Speedtest NG sensor."""

    entity_description: SpeedtestSensorEntityDescription
    _attr_attribution = ATTRIBUTION
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: SpeedTestDataCoordinator,
        description: SpeedtestSensorEntityDescription,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = description.key
        self._state: StateType = None
        self._attrs: dict[str, Any] = {}
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, self.coordinator.config_entry.entry_id)},
            name=DEFAULT_NAME,
            entry_type=DeviceEntryType.SERVICE,
            configuration_url="https://www.speedtest.net/",
        )

    @property
    @override
    def native_value(self) -> StateType:
        """Return the latest value, keeping the previous one if a field is missing."""
        if self.coordinator.data:
            raw = self.coordinator.data.get(self.entity_description.key)
            if raw is not None:
                self._state = cast(StateType, self.entity_description.value(raw))
        return self._state

    @property
    @override
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the state attributes."""
        if data := self.coordinator.data:
            server = data.get("server") or {}
            self._attrs.update(
                {
                    ATTR_SERVER_NAME: server.get("name"),
                    ATTR_SERVER_COUNTRY: server.get("country"),
                    ATTR_SERVER_ID: server.get("id"),
                }
            )
            key = self.entity_description.key
            if key == "download":
                self._attrs[ATTR_BYTES_RECEIVED] = data.get(ATTR_BYTES_RECEIVED)
            elif key == "upload":
                self._attrs[ATTR_BYTES_SENT] = data.get(ATTR_BYTES_SENT)
            elif key == "ping":
                self._attrs[ATTR_JITTER] = data.get(ATTR_JITTER)
            elif key == "server":
                self._attrs.update(
                    {
                        ATTR_SERVER_SPONSOR: server.get("sponsor"),
                        ATTR_DISTANCE: (
                            round(server["d"], 1) if server.get("d") is not None else None
                        ),
                        ATTR_LATITUDE: server.get("lat"),
                        ATTR_LONGITUDE: server.get("lon"),
                    }
                )

        return self._attrs
