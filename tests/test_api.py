"""Tests for the v5 to v4 mapping of the API client."""

from datetime import date, timedelta

from custom_components.weenect.api import format_duration, to_v4

V5_TRACKER = {
    "id": 1,
    "name": "Winter",
    "imei": 123,
    "type": "animaldog",
    "last_freq_mode_sec": 300,
    "call_usage": 10,
    "call_max_threshold": 600,
    "sos_phone": "+33000000000",
    "sms": 40,
    "position": {
        "battery": 75,
        "server_date": "2026-12-16T12:29:41+00:00",
        "gsm": 23,
        "latitude": 50.4,
        "longitude": 3.2,
        "radius": 23,
        "sensor_status": "not_defined",
        "accuracy_state": "MEDIUM",
        "is_online": True,
    },
}


def test_format_duration():
    assert format_duration(300) == "5M"
    assert format_duration(30) == "30S"
    assert format_duration(3600) == "1H"
    assert format_duration(0) == "0S"
    assert format_duration(None) is None


def test_to_v4():
    next_charge = (date.today() + timedelta(days=10)).isoformat()
    tracker = to_v4(V5_TRACKER, "eco", {"next_charge_at": next_charge})
    assert tracker["freq_mode"] == "eco"
    assert tracker["last_freq_mode"] == "5M"
    assert tracker["remaining_days"] == 10
    assert tracker["subscription"] == {"next_charge_at": next_charge}
    assert tracker["user"] == {"sms": 40}
    assert tracker["sim"] == "" and tracker["firmware"] == ""
    position = tracker["position"][0]
    assert (position["latitude"], position["longitude"], position["battery"]) == (50.4, 3.2, 75)
    assert position["valid_signal"] is True
    assert position["last_message"] == "2026-12-16T12:29:41+00:00"


def test_to_v4_without_position_nor_subscription():
    tracker = to_v4({**V5_TRACKER, "position": None}, None, None)
    assert tracker["position"] == []
    assert tracker["subscription"] is None
    assert tracker["remaining_days"] is None
