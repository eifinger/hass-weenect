"""Global fixtures for the Weenect integration."""

import copy
from unittest.mock import patch

import pytest

from tests.const import GET_TRACKERS_RESPONSE

pytest_plugins = "pytest_homeassistant_custom_component"


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Enable custom integration loading."""
    yield


@pytest.fixture
def bypass_get_trackers():
    """Return an account without trackers."""
    with patch("aioweenect.AioWeenect.get_trackers", return_value=[]):
        yield


@pytest.fixture
def bypass_login():
    """Skip login to Weenect."""
    with patch("aioweenect.AioWeenect.login"):
        yield


@pytest.fixture
def error_on_get_trackers():
    """Simulate an error retrieving trackers."""
    with patch("aioweenect.AioWeenect.get_trackers", side_effect=Exception("Dummy Exception Message")):
        yield


@pytest.fixture
def get_trackers():
    """Provide a fresh V5 response for each test."""
    response = copy.deepcopy(GET_TRACKERS_RESPONSE)
    with patch("aioweenect.AioWeenect.get_trackers", return_value=response):
        yield response


@pytest.fixture
def get_trackers_last_freq_mode_none(get_trackers):
    """Simulate a tracker without a reported interval."""
    get_trackers[0]["last_freq_mode_sec"] = None


@pytest.fixture
def get_trackers_last_message_none(get_trackers):
    """Simulate missing server time."""
    get_trackers[0]["position"]["server_date"] = None


@pytest.fixture
def get_trackers_phone_call_available_minuend_missing(get_trackers):
    """Simulate a missing call limit."""
    del get_trackers[0]["call_max_threshold"]


@pytest.fixture
def get_trackers_phone_call_available_subtrahend_missing(get_trackers):
    """Simulate missing call usage."""
    del get_trackers[0]["call_usage"]


@pytest.fixture
def get_trackers_not_a_pet_tracker(get_trackers):
    """Simulate a family tracker."""
    get_trackers[0]["type"] = "familykid"


@pytest.fixture
def get_trackers_when_offline(get_trackers):
    """Simulate an offline tracker."""
    get_trackers[0]["position"]["is_online"] = False
