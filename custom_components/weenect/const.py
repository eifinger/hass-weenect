"""Constants for weenect."""

from __future__ import annotations

from datetime import timedelta

from homeassistant.const import Platform

# Base component constants
NAME = "Weenect"
DOMAIN = "weenect"
VERSION = "0.0.0"
ATTRIBUTION = "Data provided by https://my.weenect.com/"
ISSUE_URL = "https://github.com/eifinger/hass-weenect/issues"

PLATFORMS = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.DEVICE_TRACKER,
    Platform.SELECT,
    Platform.SENSOR,
]

UPDATE_INTERVAL = "update_interval"

SERVICE_ACTIVATE_SUPER_LIVE = "activate_super_live"
SERVICE_REFRESH_LOCATION = "refresh_location"
SERVICE_RING = "ring"
SERVICE_VIBRATE = "vibrate"
SERVICE_SET_UPDATE_INTERVAL = "set_update_interval"

# Configuration and options
CONF_USERNAME = "username"
CONF_PASSWORD = "password"  # nosec
CONF_UPDATE_RATE = "update_rate"

# How often the weenect API is polled, in seconds.
# The weenect API answers "429 Too many requests" when it is polled too often
# (seen since December 2026 with the former fixed interval of 30 seconds).
DEFAULT_UPDATE_RATE = 300
MIN_UPDATE_RATE = 30
MAX_UPDATE_RATE = 3600

# How long to wait before the next poll after the API answered "429 Too many requests".
RATE_LIMIT_BACKOFF = timedelta(minutes=15)
HTTP_TOO_MANY_REQUESTS = 429

# Dispatcher identifiers
TRACKER_ADDED = "tracker_added"


STARTUP_MESSAGE = f"""
-------------------------------------------------------------------
{NAME}
Version: {VERSION}
This is a custom integration!
If you have any issues with this you need to open an issue here:
{ISSUE_URL}
-------------------------------------------------------------------
"""
