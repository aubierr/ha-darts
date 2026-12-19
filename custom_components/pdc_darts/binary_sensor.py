"""Binary sensors for PDC Darts Live."""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import PdcDartsConfigEntry
from .coordinator import PdcDartsCoordinator
from .entity import PdcDartsEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PdcDartsConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the binary sensors."""
    coordinator = entry.runtime_data
    async_add_entities(
        [PdcDartsLiveBinarySensor(coordinator), PdcDartsApiBinarySensor(coordinator)]
    )


class PdcDartsLiveBinarySensor(PdcDartsEntity, BinarySensorEntity):
    """On while at least one tracked match is live."""

    def __init__(self, coordinator: PdcDartsCoordinator) -> None:
        """Initialise the entity."""
        super().__init__(coordinator, "live", "binary_sensor")

    @property
    def available(self) -> bool:
        """Available when data exists."""
        return super().available and self.coordinator.data is not None

    @property
    def is_on(self) -> bool | None:
        """Return True when a tracked match is live."""
        data = self.coordinator.data
        return bool(data.live) if data is not None else None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return the number of live matches."""
        data = self.coordinator.data
        if data is None:
            return None
        return {
            "live_matches": len(data.live),
            "match_ids": [m.id for m in data.live],
            "stale": data.stale,
        }


class PdcDartsApiBinarySensor(PdcDartsEntity, BinarySensorEntity):
    """Connectivity with the data provider. Always available."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    def __init__(self, coordinator: PdcDartsCoordinator) -> None:
        """Initialise the entity."""
        super().__init__(coordinator, "api_available", "binary_sensor")

    @property
    def available(self) -> bool:
        """Report the availability itself, so always available."""
        return True

    @property
    def is_on(self) -> bool | None:
        """Return True when the provider answers correctly."""
        return self.coordinator.health.available

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the provider status."""
        health = self.coordinator.health
        return {"status": health.status, "consecutive_errors": health.consecutive_errors}
