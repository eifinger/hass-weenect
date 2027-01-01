"""weenect services."""

import logging

import voluptuous as vol
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv

from .const import (
    DOMAIN,
    SERVICE_ACTIVATE_SUPER_LIVE,
    SERVICE_REFRESH_LOCATION,
    SERVICE_RING,
    SERVICE_VIBRATE,
    UPDATE_INTERVAL,
)

COMMAND_FEATURES = {
    SERVICE_REFRESH_LOCATION: None,
    SERVICE_ACTIVATE_SUPER_LIVE: "super_tracking",
    SERVICE_RING: "ringing",
    SERVICE_VIBRATE: "vibrate",
    "blink_light": "has_flash",
    "stop_super_live": "super_tracking_stop",
}


DOMAIN_SERVICES = f"{DOMAIN}_services"

SERVICE_SET_UPDATE_INTERVAL_SCHEMA = cv.make_entity_service_schema(
    {
        vol.Optional(UPDATE_INTERVAL, default="10M"): cv.string,
    }
)

SERVICE_SCHEMA = cv.make_entity_service_schema({})

_LOGGER: logging.Logger = logging.getLogger(__package__)


def supports_command(tracker: dict, command: str) -> bool:
    """Check the capabilities advertised by this tracker."""
    feature = COMMAND_FEATURES[command]
    return feature is None or feature in (tracker.get("features") or [])


def _is_valid_tracker_id(hass, tracker_id, config_entry) -> bool:
    """Determine whether the config_entry is valid this tracker_id."""
    if tracker_id in hass.data[DOMAIN][config_entry].data:
        return True
    _LOGGER.warning(
        "Could not find a registered integration for tracker with id: %s",
        tracker_id,
    )
    return False


async def async_set_update_interval(hass: HomeAssistant, tracker_id: str, update_interval: str):
    """Reject legacy intervals instead of treating them as V5 modes."""
    raise HomeAssistantError("Weenect V5 does not support setting an update interval. Use the Weenect app.")


async def async_command(hass: HomeAssistant, tracker_id: str, command: str) -> None:
    """Send a supported command to a tracker."""

    for config_entry in hass.data[DOMAIN]:
        if _is_valid_tracker_id(hass, tracker_id, config_entry):
            coordinator = hass.data[DOMAIN][config_entry]
            if not supports_command(coordinator.data[tracker_id], command):
                raise HomeAssistantError(f"This tracker does not support {command}")
            await getattr(coordinator.client, command)(tracker_id)
