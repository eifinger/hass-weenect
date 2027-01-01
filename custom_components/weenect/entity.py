"""Weenect class."""

# pyright: reportGeneralTypeIssues=false
from __future__ import annotations

from typing import Any

from homeassistant.helpers.entity import DeviceInfo, EntityDescription
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
    DataUpdateCoordinator,
)

from .const import ATTRIBUTION, DOMAIN, NAME


class WeenectBaseEntity(CoordinatorEntity):
    """Abstract base entity for weenect."""

    def __init__(self, coordinator: DataUpdateCoordinator, tracker_id: str):
        super().__init__(coordinator)
        self.id = tracker_id
        tracker = self.coordinator.data[self.id]
        self.tracker_name = tracker.get("name") or f"Weenect {self.id}"
        self._attr_attribution = ATTRIBUTION
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, str(self.id))},
            name=self.tracker_name,
            model=tracker.get("type"),
            manufacturer=NAME,
            sw_version=tracker.get("firmware"),
        )
        self._attr_extra_state_attributes = {
            "id": self.id,
            **{key: str(tracker[key]) for key in ("sim", "imei") if tracker.get(key) is not None},
        }

    @property
    def position(self) -> dict[str, Any]:
        """Return the V5 position, which can be absent before the first fix."""
        position: dict[str, Any] = self.coordinator.data.get(self.id, {}).get("position") or {}
        return position


class WeenectEntity(WeenectBaseEntity):
    """Entity for weenect."""

    def __init__(
        self,
        coordinator: DataUpdateCoordinator,
        tracker_id: str,
        entity_description: EntityDescription,
    ) -> None:
        super().__init__(coordinator, tracker_id)
        self.entity_description = entity_description
        self._attr_name = f"{self.tracker_name} {self.entity_description.name}"
        self._attr_unique_id = f"{self.id}_{self.entity_description.key}"
