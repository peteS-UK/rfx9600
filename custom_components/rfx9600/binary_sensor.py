"""Power-sense inputs on the RFX9600."""

from datetime import timedelta

from homeassistant import config_entries, core
from homeassistant.components.binary_sensor import (
    BinarySensorEntity,
)
from homeassistant.components.binary_sensor.const import (
    BinarySensorDeviceClass,
)
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.start import async_at_start

from .const import (
    CONF_POWER_SENSE_SCAN_INTERVAL,
    DEFAULT_POWER_SENSE_SCAN_INTERVAL,
    DOMAIN,
)

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: core.HomeAssistant,
    config_entry: config_entries.ConfigEntry,
    async_add_entities,
) -> None:
    config = hass.data[DOMAIN][config_entry.entry_id]
    device = config["rfx9600"]
    interval = timedelta(
        seconds=config.get(
            CONF_POWER_SENSE_SCAN_INTERVAL, DEFAULT_POWER_SENSE_SCAN_INTERVAL
        )
    )
    async_add_entities(
        RFX9600PowerSense(device, port, config_entry.entry_id, hass, interval)
        for port in range(1, 5)
    )


class RFX9600PowerSense(BinarySensorEntity):
    """A read-only power-sense input."""

    _attr_device_class = BinarySensorDeviceClass.POWER
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, device, port_number, entry_id, hass, interval):
        self._device = device
        self._port_number = port_number
        self._hass = hass
        self._interval = interval
        names = device._power_sense_name
        self._attr_name = (
            names[port_number - 1]
            if len(names) >= port_number
            else f"Power sense {port_number}"
        )
        self._attr_unique_id = f"{entry_id}_power_sense_{port_number}"

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self._device._name)},
            name=self._device._name,
            manufacturer="Philips",
            model="RFX9600",
        )

    @property
    def is_on(self):
        return self._device.power_sense_state[self._port_number]

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(async_at_start(self._hass, self._async_startup))
        self.async_on_remove(
            async_track_time_interval(self._hass, self._async_poll, self._interval)
        )

    async def _async_poll(self, _now):
        await self.async_update_ha_state(force_refresh=True)

    async def _async_startup(self, _hass):
        await self.async_update_ha_state(force_refresh=True)

    async def async_update(self):
        await self._device.async_update_power_sense(self._port_number)
