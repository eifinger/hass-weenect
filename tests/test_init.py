"""Test weenect setup process."""

from datetime import timedelta
from unittest.mock import AsyncMock, patch

import pytest
from aioweenect.exceptions import WeenectError
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.weenect import (
    WeenectDataUpdateCoordinator,
    async_unload_entry,
)
from custom_components.weenect.const import (
    CONF_UPDATE_RATE,
    DEFAULT_UPDATE_RATE,
    DOMAIN,
    RATE_LIMIT_BACKOFF,
)

from .const import GET_RACKERS_RESPONSE, MOCK_CONFIG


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
async def test_setup_entry_last_freq_mode_none(hass, caplog):
    """Test ConfigEntryNotReady when last_freq_mode is None."""
    config_entry = MockConfigEntry(domain=DOMAIN, data=MOCK_CONFIG, entry_id="test")
    config_entry.add_to_hass(hass)

    await hass.config_entries.async_setup(config_entry.entry_id)

    await hass.async_block_till_done()
    assert "TypeError: expected string or bytes-like object" not in caplog.text


@pytest.mark.usefixtures("get_trackers")
async def test_default_update_interval(hass):
    """Test that the coordinator polls at the default interval."""
    config_entry = MockConfigEntry(domain=DOMAIN, data=MOCK_CONFIG, entry_id="test")
    config_entry.add_to_hass(hass)

    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()

    coordinator = hass.data[DOMAIN][config_entry.entry_id]
    assert coordinator.update_interval == timedelta(seconds=DEFAULT_UPDATE_RATE)


@pytest.mark.usefixtures("get_trackers")
async def test_configured_update_interval(hass):
    """Test that the coordinator polls at the interval set in the options."""
    config_entry = MockConfigEntry(domain=DOMAIN, data=MOCK_CONFIG, options={CONF_UPDATE_RATE: 600}, entry_id="test")
    config_entry.add_to_hass(hass)

    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()

    coordinator = hass.data[DOMAIN][config_entry.entry_id]
    assert coordinator.update_interval == timedelta(seconds=600)


@pytest.mark.usefixtures("get_trackers")
async def test_rate_limited_backs_off(hass):
    """Test that a 429 answer slows polling down until the next successful update."""
    config_entry = MockConfigEntry(domain=DOMAIN, data=MOCK_CONFIG, options={CONF_UPDATE_RATE: 60}, entry_id="test")
    config_entry.add_to_hass(hass)

    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    coordinator = hass.data[DOMAIN][config_entry.entry_id]

    with patch(
        "aioweenect.AioWeenect.get_trackers",
        side_effect=WeenectError(429, {"code": "RATE_LIMITED", "message": "Too many requests."}),
    ):
        await coordinator.async_refresh()

    assert not coordinator.last_update_success
    assert coordinator.update_interval == RATE_LIMIT_BACKOFF

    with patch("aioweenect.AioWeenect.get_trackers", side_effect=AsyncMock(return_value=GET_RACKERS_RESPONSE)):
        await coordinator.async_refresh()

    assert coordinator.last_update_success
    assert coordinator.update_interval == timedelta(seconds=60)


@pytest.mark.usefixtures("get_trackers")
async def test_backoff_never_shortens_configured_interval(hass):
    """Test that the backoff does not poll more often than the configured interval."""
    config_entry = MockConfigEntry(domain=DOMAIN, data=MOCK_CONFIG, options={CONF_UPDATE_RATE: 3600}, entry_id="test")
    config_entry.add_to_hass(hass)

    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    coordinator = hass.data[DOMAIN][config_entry.entry_id]

    with patch(
        "aioweenect.AioWeenect.get_trackers",
        side_effect=WeenectError(429, {"code": "RATE_LIMITED", "message": "Too many requests."}),
    ):
        await coordinator.async_refresh()

    assert coordinator.update_interval == timedelta(seconds=3600)


@pytest.mark.usefixtures("get_trackers")
async def test_other_errors_keep_interval(hass):
    """Test that errors other than 429 do not change the polling interval."""
    config_entry = MockConfigEntry(domain=DOMAIN, data=MOCK_CONFIG, entry_id="test")
    config_entry.add_to_hass(hass)

    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    coordinator = hass.data[DOMAIN][config_entry.entry_id]

    with patch(
        "aioweenect.AioWeenect.get_trackers",
        side_effect=WeenectError(500, {"message": "Internal Server Error"}),
    ):
        await coordinator.async_refresh()

    assert not coordinator.last_update_success
    assert coordinator.update_interval == timedelta(seconds=DEFAULT_UPDATE_RATE)
