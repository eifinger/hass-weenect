"""Test weenect setup process."""

from datetime import timedelta

import pytest
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.weenect import (
    WeenectDataUpdateCoordinator,
    async_unload_entry,
)
from custom_components.weenect.const import DOMAIN

from .const import GET_TRACKERS_RESPONSE, MOCK_CONFIG


# We can pass fixtures as defined in conftest.py to tell pytest to use the fixture
# for a given test. We can also leverage fixtures and mocks that are available in
# Home Assistant using the pytest_homeassistant_custom_component plugin.
# Assertions allow you to verify that the return value of whatever is on the left
# side of the assertion matches with the right side.
@pytest.mark.usefixtures("bypass_get_trackers")
async def test_setup_unload_and_reload_entry(hass):
    """Test entry setup and unload."""
    # Create a mock entry so we don't have to go through config flow
    config_entry = MockConfigEntry(domain=DOMAIN, data=MOCK_CONFIG, entry_id="test")
    config_entry.add_to_hass(hass)
    await hass.async_block_till_done()

    await hass.config_entries.async_setup(config_entry.entry_id)

    assert DOMAIN in hass.data and config_entry.entry_id in hass.data[DOMAIN]
    assert isinstance(hass.data[DOMAIN][config_entry.entry_id], WeenectDataUpdateCoordinator)

    # Unload the entry and verify that the data has been removed
    assert await async_unload_entry(hass, config_entry)
    assert config_entry.entry_id not in hass.data[DOMAIN]


@pytest.mark.usefixtures("error_on_get_trackers")
async def test_setup_entry_exception(hass, caplog):
    """Test ConfigEntryNotReady when API raises an exception during entry setup."""
    config_entry = MockConfigEntry(domain=DOMAIN, data=MOCK_CONFIG, entry_id="test")
    config_entry.add_to_hass(hass)

    # In this case we are testing the condition where async_setup_entry raises
    # ConfigEntryNotReady using the `error_on_get_trackers` fixture which simulates
    # an error.
    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()

    # Verify the entry failed to load due to the exception
    assert config_entry.state.name == "SETUP_RETRY"
    assert "Dummy Exception Message" in caplog.text


@pytest.mark.usefixtures("get_trackers_last_freq_mode_none")
async def test_setup_entry_last_freq_mode_none(hass):
    """Keep the default polling interval without a reported frequency."""
    config_entry = MockConfigEntry(domain=DOMAIN, data=MOCK_CONFIG, entry_id="test")
    config_entry.add_to_hass(hass)

    await hass.config_entries.async_setup(config_entry.entry_id)

    await hass.async_block_till_done()
    assert hass.data[DOMAIN][config_entry.entry_id].update_interval == timedelta(seconds=30)
    assert hass.states.get("sensor.test_last_update_rate").state == "unknown"


async def test_v5_account(hass, aioclient_mock):
    """Exercise the library and HA together with a second tracker awaiting its first fix."""
    aioclient_mock.post(
        "https://api.weenect.com/v5/auth/login",
        headers={"Content-Type": "application/json"},
        json={"access_token": "test", "expires_in": 3600, "token_type": "Bearer"},
    )
    aioclient_mock.get(
        "https://api.weenect.com/v5/user/trackers",
        headers={"Content-Type": "application/json"},
        json=[*GET_TRACKERS_RESPONSE, {"id": 42, "name": None, "position": None, "last_freq_mode_sec": 10}],
    )
    entry = MockConfigEntry(domain=DOMAIN, data=MOCK_CONFIG)
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert hass.data[DOMAIN][entry.entry_id].update_interval == timedelta(seconds=10)
    registry = er.async_get(hass)
    assert registry.async_get_entity_id("device_tracker", DOMAIN, "100000") == "device_tracker.test"
    assert registry.async_get_entity_id("sensor", DOMAIN, "100000_battery") == "sensor.test_battery"
    assert hass.states.get("sensor.test_battery").state == "95"
    assert hass.states.get("device_tracker.weenect_42").state == "unavailable"
    assert hass.states.get("sensor.weenect_42_last_update_rate").state == "10S"
