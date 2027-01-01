"""Device tracker platform for weenect."""

from homeassistant.components.device_tracker import SourceType, TrackerEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall, callback
from homeassistant.helpers import entity_platform
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from custom_components.weenect.services import (
    SERVICE_SCHEMA,
    SERVICE_SET_UPDATE_INTERVAL_SCHEMA,
    UPDATE_INTERVAL,
    async_command,
    async_set_update_interval,
)

from .const import (
    DOMAIN,
    SERVICE_ACTIVATE_SUPER_LIVE,
    SERVICE_REFRESH_LOCATION,
    SERVICE_RING,
    SERVICE_SET_UPDATE_INTERVAL,
    SERVICE_VIBRATE,
    TRACKER_ADDED,
)
from .entity import WeenectBaseEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the weenect device_trackers."""

    platform = entity_platform.async_get_current_platform()

    coordinator = hass.data[DOMAIN][entry.entry_id]

    @callback
    def async_add_device_trackers(
        added: list[str],
    ) -> None:
        """Add device_trackers callback."""

        trackers = [WeenectDeviceTracker(coordinator, tracker_id) for tracker_id in added]

        async_add_entities(trackers, True)

    unsub_dispatcher = async_dispatcher_connect(
        hass,
        f"{entry.entry_id}_{TRACKER_ADDED}",
        async_add_device_trackers,
    )
    entry.async_on_unload(unsub_dispatcher)
    if len(coordinator.data) > 0:
        async_add_device_trackers(coordinator.data.keys())

    async def async_call_service(service_call: ServiceCall) -> None:
        """Handle dispatched services."""
        assert platform is not None  # nosec
        entities = await platform.async_extract_from_service(service_call)

        tracker_ids = []
        for entity in entities:
            assert isinstance(entity, WeenectBaseEntity)  # nosec
            tracker_ids.append(entity.id)
        for tracker_id in set(tracker_ids):
            if service_call.service == SERVICE_SET_UPDATE_INTERVAL:
                await async_set_update_interval(hass, tracker_id, service_call.data[UPDATE_INTERVAL])
            else:
                await async_command(hass, tracker_id, service_call.service)

    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_UPDATE_INTERVAL,
        async_call_service,
        schema=SERVICE_SET_UPDATE_INTERVAL_SCHEMA,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_ACTIVATE_SUPER_LIVE,
        async_call_service,
        schema=SERVICE_SCHEMA,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_REFRESH_LOCATION,
        async_call_service,
        schema=SERVICE_SCHEMA,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_RING,
        async_call_service,
        schema=SERVICE_SCHEMA,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_VIBRATE,
        async_call_service,
        schema=SERVICE_SCHEMA,
    )


class WeenectDeviceTracker(WeenectBaseEntity, TrackerEntity):
    """weenect device tracker."""

    def __init__(
        self,
        coordinator: DataUpdateCoordinator,
        tracker_id: str,
    ):
        super().__init__(coordinator, tracker_id)
        if (self.coordinator.data[self.id].get("type") or "").startswith(("pet", "animal")):
            self._attr_icon = "mdi:paw"
        else:
            self._attr_icon = "mdi:tag"
        self._attr_unique_id = tracker_id
        self._attr_name = self.tracker_name

    @property
    def available(self) -> bool:
        """Return if entity is available."""
        return (
            super().available
            and self.position.get("is_online") is True
            and self.latitude is not None
            and self.longitude is not None
        )

    @property
    def latitude(self):
        """Return latitude value of the device."""
        return self.position.get("latitude")

    @property
    def longitude(self):
        """Return longitude value of the device."""
        return self.position.get("longitude")

    @property
    def source_type(self) -> SourceType:
        """Return the source type, e.g. GPS or router, of the device."""
        return SourceType.GPS

    @property
    def location_accuracy(self):
        """Return the location accuracy of the device.

        Value in meters.
        """
        return self.position.get("radius")

    @property
    def extra_state_attributes(self):
        """Return device specific attributes."""
        position = self.position
        return {
            **self._attr_extra_state_attributes,
            "speed": position.get("speed"),
            "course": position.get("direction"),
            "PDOP": position.get("pdop"),
            "tracker_date": position.get("tracker_date"),
            "server_date": position.get("server_date"),
            "accuracy_state": position.get("accuracy_state"),
            "gsm_state": position.get("gsm_state"),
        }
