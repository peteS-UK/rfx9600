import logging

from typing import Dict

import voluptuous as vol

from .const import (
    DOMAIN,
    CONF_POWER_SENSE_1,
    CONF_POWER_SENSE_2,
    CONF_POWER_SENSE_3,
    CONF_POWER_SENSE_4,
    CONF_POWER_SENSE_SCAN_INTERVAL,
    CONF_RELAY_1,
    CONF_RELAY_2,
    CONF_RELAY_3,
    CONF_RELAY_4,
    DEFAULT_POWER_SENSE_SCAN_INTERVAL,
)

from homeassistant import config_entries, core, exceptions
from homeassistant.const import CONF_HOST, CONF_NAME
from homeassistant.core import callback
import homeassistant.helpers.config_validation as cv


_LOGGER = logging.getLogger(__name__)

LABEL_DEFAULTS = {
    CONF_RELAY_1: "Relay 1",
    CONF_RELAY_2: "Relay 2",
    CONF_RELAY_3: "Relay 3",
    CONF_RELAY_4: "Relay 4",
    CONF_POWER_SENSE_1: "Power sense 1",
    CONF_POWER_SENSE_2: "Power sense 2",
    CONF_POWER_SENSE_3: "Power sense 3",
    CONF_POWER_SENSE_4: "Power sense 4",
}

SCAN_INTERVAL_VALIDATOR = vol.All(vol.Coerce(int), vol.Range(min=5, max=3600))

CONFIG_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_HOST): cv.string,
        vol.Optional(CONF_NAME): cv.string,
        **{
            vol.Optional(key, default=default): cv.string
            for key, default in LABEL_DEFAULTS.items()
        },
        vol.Optional(
            CONF_POWER_SENSE_SCAN_INTERVAL, default=DEFAULT_POWER_SENSE_SCAN_INTERVAL
        ): SCAN_INTERVAL_VALIDATOR,
    }
)


class SelectError(exceptions.HomeAssistantError):
    """Error"""

    pass


async def validate_auth(hass: core.HomeAssistant, data: dict) -> None:
    if "host" not in data.keys():
        data["host"] = ""
    if "name" not in data.keys():
        data["name"] = ""

    if len(data["host"]) < 3 or len(data["name"]) < 1:
        # Manual entry requires host and name
        raise ValueError


class RFX9600ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    CONNECTION_CLASS = config_entries.CONN_CLASS_LOCAL_POLL

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return RFX9600OptionsFlow()

    async def async_step_user(self, user_input=None):
        """Invoked when a user initiates a flow via the user interface."""
        errors: Dict[str, str] = {}
        if user_input is not None:
            try:
                await validate_auth(self.hass, user_input)
            except ValueError:
                errors["base"] = "data"
            except SelectError:
                errors["base"] = "select"
            if not errors:
                # Input is valid, set data.
                self.data = user_input
                return self.async_create_entry(title="Philips RFX9600", data=self.data)

        # If there is no user input or there were errors, show the form again, including any errors that were found with the input.
        return self.async_show_form(
            step_id="user", data_schema=CONFIG_SCHEMA, errors=errors
        )


class RFX9600OptionsFlow(config_entries.OptionsFlow):
    """Change the relay and power sense labels."""

    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(data=user_input)

        current = {**self.config_entry.data, **self.config_entry.options}
        schema = vol.Schema(
            {
                vol.Optional(key, default=current.get(key, default)): cv.string
                for key, default in LABEL_DEFAULTS.items()
            }
        ).extend(
            {
                vol.Optional(
                    CONF_POWER_SENSE_SCAN_INTERVAL,
                    default=current.get(
                        CONF_POWER_SENSE_SCAN_INTERVAL,
                        DEFAULT_POWER_SENSE_SCAN_INTERVAL,
                    ),
                ): SCAN_INTERVAL_VALIDATOR
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)
