"""Custom integration to integrate weenect with Home Assistant.

For more details about this integration, please refer to
https://github.com/eifinger/hass-weenect
"""

# pyright: reportGeneralTypeIssues=false
import logging
from datetime import timedelta
from typing import Any

from aioweenect import AioWeenect
from aioweenect.exceptions import WeenectError
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    CONF_PASSWORD,
    CONF_UPDATE_RATE,
    CONF_USERNAME,
    DEFAULT_UPDATE_RATE,
    DOMAIN,
    HTTP_TOO_MANY_REQUESTS,
    PLATFORMS,
    RATE_LIMIT_BACKOFF,
    STARTUP_MESSAGE,
    TRACKER_ADDED,
)

_LOGGER: logging.Logger = logging.getLogger(__package__)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry):
    """Set up this integration using UI."""
    if hass.data.get(DOMAIN) is None:
        hass.data.setdefault(DOMAIN, {})
        _LOGGER.info(STARTUP_MESSAGE)

    username = entry.data.get(CONF_USERNAME)
    password = entry.data.get(CONF_PASSWORD)

    session = async_get_clientsession(hass)
    client = AioWeenect(username=username, password=password, session=session)

    coordinator = WeenectDataUpdateCoordinator(hass, config_entry=entry, client=client)
    await coordinator.async_config_entry_first_refresh()

    hass.data[DOMAIN][entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    return True


class WeenectDataUpdateCoordinator(DataUpdateCoordinator):
    """Class to manage fetching data from the API."""

    def __init__(self, hass: HomeAssistant, config_entry: ConfigEntry, client: AioWeenect) -> None:
        """Initialize."""
        self.default_update_interval = timedelta(
            seconds=config_entry.options.get(CONF_UPDATE_RATE, DEFAULT_UPDATE_RATE)
        )
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=self.default_update_interval,
        )
        self.client = client
        self.config_entry = config_entry
        self.data: dict[str, Any] = {}

    async def _async_update_data(self) -> dict[str, Any]:
        """Update data via library."""
        try:
            data = await self.client.get_trackers()
            _LOGGER.debug("Data received: %s", data)
            data = self.transform_data(data)
            self._detect_added_and_removed_trackers(data)
        except Exception as exception:
            _LOGGER.debug(
                "Failed to update weenect data: %s",
                exception,
                exc_info=True,
                stack_info=True,
            )
            if self.is_rate_limited(exception):
                # Polling again at the normal rate would keep the account rate limited.
                self.update_interval = max(self.default_update_interval, RATE_LIMIT_BACKOFF)
                _LOGGER.debug("Rate limited by the weenect API, next update in %s", self.update_interval)
            raise UpdateFailed(exception) from exception
        self.update_interval = self.default_update_interval
        return data

    def _detect_added_and_removed_trackers(self, data: dict[str, Any]) -> None:
        """Detect if trackers were added or removed."""
        added = set(data.keys()) - set(self.data.keys())
        async_dispatcher_send(self.hass, f"{self.config_entry.entry_id}_{TRACKER_ADDED}", added)  # type: ignore

    @staticmethod
    def is_rate_limited(exception: Exception) -> bool:
        """Return True if the weenect API answered "429 Too many requests"."""
        return (
            isinstance(exception, WeenectError) and bool(exception.args) and exception.args[0] == HTTP_TOO_MANY_REQUESTS
        )

    @staticmethod
    def transform_data(data: Any) -> dict[str, Any]:
        """Extract trackers from list and put them in a dict by tracker id."""
        result = {}
        for tracker in data["items"]:
            result[str(tracker["id"])] = tracker
        return result


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok: bool = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)

    return unload_ok


async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload config entry."""
    await hass.config_entries.async_reload(entry.entry_id)
