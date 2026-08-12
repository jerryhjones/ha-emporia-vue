"""Read-only Emporia EV charger schedule status."""

from typing import Any

from pyemvue.device import ChargerDevice, VueDevice

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity, DataUpdateCoordinator

from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up read-only charger schedule entities."""
    coordinator: DataUpdateCoordinator | None = hass.data[DOMAIN][config_entry.entry_id][
        "coordinator_device_status"
    ]
    device_information: dict[int, VueDevice] = hass.data[DOMAIN][config_entry.entry_id][
        "device_information"
    ]
    if coordinator is None or coordinator.data is None:
        return

    async_add_entities(
        EmporiaChargerScheduleBinarySensor(coordinator, device_information[int(gid)])
        for gid in coordinator.data
        if int(gid) in device_information and device_information[int(gid)].ev_charger
    )


class EmporiaChargerScheduleBinarySensor(CoordinatorEntity, BinarySensorEntity):  # type: ignore
    """Report the schedule state returned for an Emporia EV charger load."""

    def __init__(self, coordinator, device: VueDevice) -> None:
        """Initialize the charger schedule sensor."""
        super().__init__(coordinator)
        self._device = device
        self._device_gid = str(device.device_gid)
        self._attr_has_entity_name = True
        self._attr_name = "Schedule"
        self._attr_translation_key = "charger_schedule"
        self._attr_icon = "mdi:calendar-clock"

    @property
    def is_on(self) -> bool | None:
        """Return whether Emporia scheduling is enabled for this charger."""
        data: ChargerDevice | None = self.coordinator.data.get(self._device_gid)
        return data.schedules_enabled if data else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the next event and override state observed from Emporia."""
        data: ChargerDevice | None = self.coordinator.data.get(self._device_gid)
        if not data:
            return {}
        return {
            "next_scheduled_event": data.next_scheduled_event_text,
            "energy_management_overridden": data.energy_management_overridden,
        }

    @property
    def unique_id(self) -> str:
        """Return a stable unique ID."""
        return f"emporia_vue.charger_schedule_{self._device_gid}"

    @property
    def device_info(self) -> DeviceInfo:
        """Attach the sensor to the existing charger device."""
        return DeviceInfo(
            identifiers={(DOMAIN, f"{self._device_gid}-1,2,3")},
            name=self._device.device_name,
            model=self._device.model,
            sw_version=self._device.firmware,
            manufacturer="Emporia",
        )
