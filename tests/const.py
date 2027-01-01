"""Constants for weenect tests."""

from typing import Any

from custom_components.weenect.const import CONF_PASSWORD, CONF_USERNAME

MOCK_CONFIG = {CONF_USERNAME: "test_username", CONF_PASSWORD: "test_password"}

GET_TRACKERS_RESPONSE: list[dict[str, Any]] = [
    {
        "id": 100000,
        "name": "Test",
        "imei": 160389554842512,
        "type": "animalcat",
        "features": ["ringing", "vibrate", "super_tracking", "super_tracking_stop", "has_flash"],
        "last_freq_mode_sec": 600,
        "sms": 13,
        "sos_phone": "+4917383836316",
        "call_usage": 100,
        "call_max_threshold": 600,
        "position": {
            "latitude": 47.024191,
            "longitude": 8.512,
            "radius": 31,
            "battery": 95,
            "gsm": 17,
            "gsm_state": "GOOD",
            "accuracy_state": "MEDIUM",
            "is_online": True,
            "tracker_date": "2021-04-15T08:10:12Z",
            "server_date": "2021-04-15T08:29:28Z",
        },
    }
]
