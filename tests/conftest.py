"""Global fixtures for integration_blueprint integration."""

import copy
from unittest.mock import AsyncMock, patch

import pytest

from tests.const import GET_RACKERS_RESPONSE

pytest_plugins = "pytest_homeassistant_custom_component"  # pylint: disable=invalid-name


# This fixture enables loading custom integrations in all tests.
# Remove to enable selective use of this fixture
@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):  # noqa: F841
    """Enable custom integration loading."""
    yield


# This fixture, when used, will result in calls to get_trackers to return None. To have the call
# return a value, we would add the `return_value=<VALUE_TO_RETURN>` parameter to the patch call.
@pytest.fixture(name="bypass_get_trackers")
def bypass_get_trackers_fixture():
    """Skip calls to get data from weenect."""
    with patch("custom_components.weenect.api.AioWeenect.get_trackers"):
        yield


# This fixture, when used, will result in calls to login to return None. To have the call
# return a value, we would add the `return_value=<VALUE_TO_RETURN>` parameter to the patch call.
@pytest.fixture(name="bypass_login")
def bypass_login_fixture():
    """Skip calls to login to weenect."""
    with patch("custom_components.weenect.api.AioWeenect.login"):
        yield


# In this fixture, we are forcing calls to get_trackers to raise an Exception. This is useful
# for exception handling.
@pytest.fixture(name="error_on_get_trackers")
def error_get_trackers_fixture():
    """Simulate error when retrieving data from weenect."""
    with patch(
        "custom_components.weenect.api.AioWeenect.get_trackers",
        side_effect=Exception("Dummy Exception Message"),
    ):
        yield


# In this fixture, we are forcing calls to get_trackers to return a static result.
# This is useful to test the platforms.
@pytest.fixture(name="get_trackers")
def get_trackers_fixture():
    """Return static result when retrieving data from weenect."""
    with patch(
        "custom_components.weenect.api.AioWeenect.get_trackers",
        side_effect=AsyncMock(return_value=GET_RACKERS_RESPONSE),
    ):
        yield


@pytest.fixture(name="get_trackers_last_freq_mode_none")
def get_trackers_last_freq_mode_none_fixture():
    """Return static result when retrieving data from weenect."""
    response = copy.deepcopy(GET_RACKERS_RESPONSE)
    response["items"][0]["last_freq_mode"] = None
    with patch(
        "custom_components.weenect.api.AioWeenect.get_trackers",
        side_effect=AsyncMock(return_value=response),
    ):
        yield


@pytest.fixture(name="get_trackers_last_message_none")
def get_trackers_last_message_none_fixture():
    """Return statuc result when retrieving data from weenect."""
    response = copy.deepcopy(GET_RACKERS_RESPONSE)
    response["items"][0]["position"][0]["last_message"] = None
    with patch(
        "custom_components.weenect.api.AioWeenect.get_trackers",
        side_effect=AsyncMock(return_value=response),
    ):
        yield


@pytest.fixture(name="get_trackers_phone_call_available_minuend_missing")
def get_trackers_phone_call_available_minuend_missing_fixture():
    """Return static result when retrieving data from weenect."""
    response = copy.deepcopy(GET_RACKERS_RESPONSE)
    del response["items"][0]["call_max_threshold"]
    with patch(
        "custom_components.weenect.api.AioWeenect.get_trackers",
        side_effect=AsyncMock(return_value=response),
    ):
        yield


@pytest.fixture(name="get_trackers_phone_call_available_subtrahend_missing")
def get_trackers_phone_call_available_subtrahend_missing_fixture():
    """Return static result when retrieving data from weenect."""
    response = copy.deepcopy(GET_RACKERS_RESPONSE)
    del response["items"][0]["call_usage"]
    with patch(
        "custom_components.weenect.api.AioWeenect.get_trackers",
        side_effect=AsyncMock(return_value=response),
    ):
        yield


@pytest.fixture(name="get_trackers_not_a_pet_tracker")
def get_trackers_not_a_pet_tracker_missing_fixture():
    """Return static result when retrieving data from weenect."""
    response = copy.deepcopy(GET_RACKERS_RESPONSE)
    response["items"][0]["type"] = "familykid"
    with patch(
        "custom_components.weenect.api.AioWeenect.get_trackers",
        side_effect=AsyncMock(return_value=response),
    ):
        yield


@pytest.fixture(name="get_trackers_when_offline")
def get_trackers_when_offline_missing_fixture():
    """Return static result when retrieving data from weenect."""
    response = copy.deepcopy(GET_RACKERS_RESPONSE)
    response["items"][0]["position"][0]["is_online"] = False
    with patch(
        "custom_components.weenect.api.AioWeenect.get_trackers",
        side_effect=AsyncMock(return_value=response),
    ):
        yield
