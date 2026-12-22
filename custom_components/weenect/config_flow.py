"""Adds config flow for weenect."""

import logging

import voluptuous as vol
from aioweenect import AioWeenect
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_create_clientsession

from .const import (
    CONF_PASSWORD,
    CONF_UPDATE_RATE,
    CONF_USERNAME,
    DEFAULT_UPDATE_RATE,
    DOMAIN,
    MAX_UPDATE_RATE,
    MIN_UPDATE_RATE,
)

_LOGGER: logging.Logger = logging.getLogger(__package__)


class WeenectFlowHandler(config_entries.ConfigFlow, domain=DOMAIN):
    """Config flow for weenect."""

    VERSION = 1

    def __init__(self):
        """Initialize."""
        self._errors = {}

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: config_entries.ConfigEntry) -> "WeenectOptionsFlowHandler":
        """Get the options flow for this handler."""
        return WeenectOptionsFlowHandler()

    async def async_step_user(self, user_input=None):
        """Handle a flow initialized by the user."""
        self._errors = {}

        if user_input is not None:
            if self._is_already_configured(user_input):
                return self.async_abort(reason="already_configured")

            valid = await self._test_credentials(user_input[CONF_USERNAME], user_input[CONF_PASSWORD])
            if valid:
                return self.async_create_entry(
                    title=user_input[CONF_USERNAME],
                    data=user_input,
                )
            self._errors["base"] = "auth"

        return await self._show_config_form(user_input)

    def _is_already_configured(self, user_input) -> bool:
        """Check if an entry for these credentials already exists."""
        entries = self._async_current_entries()
        for entry in entries:
            if (
                entry.data[CONF_USERNAME] == user_input[CONF_USERNAME]
                and entry.data[CONF_PASSWORD] == user_input[CONF_PASSWORD]
            ):
                return True
        return False

    async def _show_config_form(self, user_input) -> FlowResult:
        """Show the configuration form."""
        return self.async_show_form(  # type: ignore
            step_id="user",
            data_schema=vol.Schema({vol.Required(CONF_USERNAME): str, vol.Required(CONF_PASSWORD): str}),
            errors=self._errors,
            description_placeholders={"docs_url": "https://github.com/eifinger/hass-weenect"},
        )

    async def _test_credentials(self, username, password) -> bool:
        """Return true if credentials is valid."""
        try:
            session = async_create_clientsession(self.hass)
            client = AioWeenect(username=username, password=password, session=session)
            await client.login()
            return True
        except Exception as exception:  # pylint: disable=broad-except
            _LOGGER.debug(exception)
        return False


class WeenectOptionsFlowHandler(config_entries.OptionsFlow):
    """Options flow for weenect."""

    async def async_step_init(self, user_input=None) -> FlowResult:
        """Manage the polling interval."""
        if user_input is not None:
            return self.async_create_entry(data={CONF_UPDATE_RATE: int(user_input[CONF_UPDATE_RATE])})  # type: ignore

        update_rate = self.config_entry.options.get(CONF_UPDATE_RATE, DEFAULT_UPDATE_RATE)
        return self.async_show_form(  # type: ignore
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_UPDATE_RATE, default=update_rate): selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=MIN_UPDATE_RATE,
                            max=MAX_UPDATE_RATE,
                            step=1,
                            unit_of_measurement="s",
                            mode=selector.NumberSelectorMode.BOX,
                        )
                    ),
                }
            ),
        )
