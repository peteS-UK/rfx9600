"""The rfx9600 component."""

import logging

import homeassistant.helpers.config_validation as cv
import probatio
from homeassistant import config_entries, core
from homeassistant.const import CONF_HOST, CONF_NAME, Platform
from homeassistant.exceptions import HomeAssistantError

from .const import (
    CONF_BAUD_RATE,
    CONF_COMMAND,
    CONF_DATA_BITS,
    CONF_DURATION_MS,
    CONF_PARITY,
    CONF_PORT,
    CONF_POWER_SENSE_1,
    CONF_POWER_SENSE_2,
    CONF_POWER_SENSE_3,
    CONF_POWER_SENSE_4,
    CONF_RELAY_1,
    CONF_RELAY_2,
    CONF_RELAY_3,
    CONF_RELAY_4,
    CONF_REPEAT_COUNT,
    CONF_STOP_BITS,
    DOMAIN,
    SERVICE_SEND_RS232,
)
from .rfx9600 import RFX9600

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [Platform.SWITCH, Platform.BINARY_SENSOR]

RS232_SERVICE_SCHEMA = probatio.Schema(
    {
        probatio.Required(CONF_COMMAND): cv.string,
        probatio.Required(CONF_PORT): probatio.All(
            probatio.Coerce(int), probatio.Range(min=1, max=4)
        ),
        probatio.Required(CONF_BAUD_RATE): probatio.All(
            probatio.Coerce(int),
            probatio.In(
                [2400, 4800, 9600, 14400, 19200, 28800, 31250, 38400, 57600, 115200]
            ),
        ),
        probatio.Required(CONF_STOP_BITS): probatio.All(
            probatio.Coerce(float), probatio.In([1.0, 1.5, 2.0])
        ),
        probatio.Required(CONF_PARITY): probatio.All(
            cv.string,
            probatio.Lower,
            probatio.In(["none", "even", "odd", "mark", "space"]),
        ),
        probatio.Required(CONF_DATA_BITS): probatio.All(
            probatio.Coerce(int), probatio.In([5, 6, 7, 8])
        ),
        probatio.Optional(CONF_DURATION_MS, default=500): probatio.All(
            probatio.Coerce(int), probatio.Range(min=1, max=65535)
        ),
        probatio.Optional(CONF_REPEAT_COUNT, default=1): probatio.All(
            probatio.Coerce(int), probatio.Range(min=1, max=255)
        ),
    }
)


async def async_setup_entry(
    hass: core.HomeAssistant, entry: config_entries.ConfigEntry
) -> bool:
    """Set up platform from a ConfigEntry."""
    hass.data.setdefault(DOMAIN, {})
    hass_data = {**entry.data, **entry.options}

    rfx9600 = RFX9600(hass_data[CONF_HOST], hass_data[CONF_NAME])

    # await rfx9600.async_udp_connect()

    for key, default in (
        (CONF_RELAY_1, "Relay 1"),
        (CONF_RELAY_2, "Relay 2"),
        (CONF_RELAY_3, "Relay 3"),
        (CONF_RELAY_4, "Relay 4"),
    ):
        rfx9600._port_name.append(hass_data.get(key, default))

    for index, key in enumerate(
        (CONF_POWER_SENSE_1, CONF_POWER_SENSE_2, CONF_POWER_SENSE_3, CONF_POWER_SENSE_4),
        1,
    ):
        rfx9600._power_sense_name.append(hass_data.get(key, f"Power sense {index}"))

    entry.async_on_unload(entry.add_update_listener(_async_update_listener))

    hass_data["rfx9600"] = rfx9600

    hass.data[DOMAIN][entry.entry_id] = hass_data

    if not hass.services.has_service(DOMAIN, SERVICE_SEND_RS232):
        hass.services.async_register(
            DOMAIN,
            SERVICE_SEND_RS232,
            _build_send_rs232_service_handler(hass),
            schema=RS232_SERVICE_SCHEMA,
        )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True


async def _async_update_listener(
    hass: core.HomeAssistant, entry: config_entries.ConfigEntry
) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


def _build_send_rs232_service_handler(hass: core.HomeAssistant):
    async def _async_send_rs232(call: core.ServiceCall) -> None:
        all_entries = hass.data.get(DOMAIN, {})

        if len(all_entries) != 1:
            raise HomeAssistantError(
                "Exactly one RFX9600 entry must be configured for send_rs232"
            )

        selected_entry = next(iter(all_entries.values()))
        await selected_entry["rfx9600"].async_send_rs232(
            command_string=call.data[CONF_COMMAND],
            port_number=call.data[CONF_PORT],
            baud_rate=call.data[CONF_BAUD_RATE],
            stop_bits=call.data[CONF_STOP_BITS],
            parity=call.data[CONF_PARITY],
            data_bits=call.data[CONF_DATA_BITS],
            duration_ms=call.data[CONF_DURATION_MS],
            repeat_count=call.data[CONF_REPEAT_COUNT],
        )

    return _async_send_rs232


async def async_unload_entry(
    hass: core.HomeAssistant, entry: config_entries.ConfigEntry
) -> bool:
    """Unload a config entry."""
    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        # Remove config entry from domain.
        # rfx9600 = hass.data[DOMAIN][entry.entry_id]["rfx9600"]
        # await rfx9600.async_udp_disconnect()
        hass.data[DOMAIN].pop(entry.entry_id)
        if not hass.data[DOMAIN] and hass.services.has_service(
            DOMAIN, SERVICE_SEND_RS232
        ):
            hass.services.async_remove(DOMAIN, SERVICE_SEND_RS232)

    return unload_ok
