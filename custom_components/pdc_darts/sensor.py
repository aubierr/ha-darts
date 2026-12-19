"""Sensors for PDC Darts Live."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import PdcDartsConfigEntry
from .const import CONF_DETAILED_STATS, CONF_MAX_RESULTS, CONF_MAX_SCHEDULE
from .coordinator import PdcDartsCoordinator, PdcDartsData
from .entity import PdcDartsEntity, match_attributes
from .models import Match, MatchFormat

PARALLEL_UPDATES = 0

API_STATUS_OPTIONS = [
    "unknown",
    "ok",
    "delayed",
    "connection_error",
    "timeout",
    "invalid_response",
    "not_found",
    "http_error",
    "server_error",
    "forbidden",
    "rate_limited",
    "error",
]

# Large or fast-changing attributes are kept out of the recorder database.
_MATCH_UNRECORDED = frozenset(
    {
        "matches",
        "stats",
        "set_board",
        "visits",
        "legs_history",
        "home",
        "away",
        "home_remaining",
        "away_remaining",
        "home_last_visit",
        "away_last_visit",
        "visit_count",
        "next_thrower_estimate",
        "event_url",
        "competitions_today",
        "provider",
        "provider_version",
        "timezone",
    }
)


@dataclass(frozen=True, kw_only=True)
class PdcSensorDescription(SensorEntityDescription):
    """Describe a PDC Darts sensor."""

    value_fn: Callable[[PdcDartsCoordinator, PdcDartsData], Any]
    attrs_fn: Callable[[PdcDartsCoordinator, PdcDartsData, bool], dict[str, Any]] | None = None


# --- value / attribute functions ---------------------------------------------
def _match_attrs(coord: PdcDartsCoordinator, match: Match, **kwargs: Any) -> dict[str, Any]:
    return match_attributes(match, favorites=coord.favorites, photos=coord.player_photos, **kwargs)


def _live_attrs(coord: PdcDartsCoordinator, data: PdcDartsData, photos: bool) -> dict[str, Any]:
    return {
        "matches": [
            _match_attrs(coord, m, include_photos=photos, detail=data.details.get(m.id))
            for m in data.live
        ],
        "untracked_live": data.untracked_live,
        "stale": data.stale,
        "provider_delayed": data.provider_delayed,
    }


def _current_attrs(coord: PdcDartsCoordinator, data: PdcDartsData, photos: bool) -> dict[str, Any]:
    match = data.current
    if match is None:
        return {"live": False, "stale": data.stale}
    attrs = _match_attrs(
        coord,
        match,
        include_photos=photos,
        detail=data.details.get(match.id),
        include_visits=bool(coord.options[CONF_DETAILED_STATS]),
    )
    attrs["live"] = True
    attrs["stale"] = data.stale
    attrs["provider_delayed"] = data.provider_delayed
    attrs["other_live_matches"] = len(data.live) - 1
    return attrs


def _tournament_value(coord: PdcDartsCoordinator, data: PdcDartsData) -> str | None:
    match = data.current or data.next_match or data.last_result
    return match.event if match else None


def _tournament_attrs(
    coord: PdcDartsCoordinator, data: PdcDartsData, photos: bool
) -> dict[str, Any]:
    match = data.current or data.next_match or data.last_result
    if match is None:
        return {}
    competitions = sorted({m.event for m in (*data.live, *data.schedule, *data.results)})
    return {
        "round": match.round,
        "event_id": match.event_id,
        "event_url": match.event_url,
        "live": data.current is not None,
        "competitions_today": competitions,
    }


def _sets_value(coord: PdcDartsCoordinator, data: PdcDartsData) -> str | None:
    match = data.current
    if match is None or match.format is not MatchFormat.SETS:
        return None
    if match.home_sets is None or match.away_sets is None:
        return None
    return f"{match.home_sets}-{match.away_sets}"


def _sets_attrs(coord: PdcDartsCoordinator, data: PdcDartsData, photos: bool) -> dict[str, Any]:
    match = data.current
    if match is None:
        return {}
    return {
        "match_id": match.id,
        "home_name": match.home.name,
        "away_name": match.away.name,
        "home_sets": match.home_sets,
        "away_sets": match.away_sets,
        "best_of_sets": match.best_of_sets,
        "sets_to_win": match.sets_to_win,
        "current_set": match.live.current_set if match.live else None,
        "format": match.format.value,
        "set_board": [s.as_dict() for s in match.live.sets] if match.live else [],
    }


def _legs_value(coord: PdcDartsCoordinator, data: PdcDartsData) -> str | None:
    match = data.current
    if match is None or match.home_legs is None or match.away_legs is None:
        return None
    return f"{match.home_legs}-{match.away_legs}"


def _legs_attrs(coord: PdcDartsCoordinator, data: PdcDartsData, photos: bool) -> dict[str, Any]:
    match = data.current
    if match is None:
        return {}
    live = match.live
    return {
        "match_id": match.id,
        "home_name": match.home.name,
        "away_name": match.away.name,
        "home_legs": match.home_legs,
        "away_legs": match.away_legs,
        "best_of_legs": match.best_of_legs,
        "legs_to_win": match.legs_to_win,
        "scope": "set" if match.format is MatchFormat.SETS else "match",
        "current_leg": live.current_leg if live else None,
        "home_remaining": live.home_remaining if live else None,
        "away_remaining": live.away_remaining if live else None,
        "home_last_visit": live.home_last_visit if live else None,
        "away_last_visit": live.away_last_visit if live else None,
    }


def _next_value(coord: PdcDartsCoordinator, data: PdcDartsData) -> datetime | None:
    match = data.next_match
    return match.start if match else None


def _next_attrs(coord: PdcDartsCoordinator, data: PdcDartsData, photos: bool) -> dict[str, Any]:
    match = data.next_match
    if match is None:
        return {}
    attrs = _match_attrs(coord, match, include_photos=photos, include_stats=False)
    attrs["title"] = match.title
    return attrs


def _last_result_value(coord: PdcDartsCoordinator, data: PdcDartsData) -> str | None:
    match = data.last_result
    if match is None:
        return None
    score = match.score_text
    if score is None:
        return match.title
    return f"{match.home.name} {score} {match.away.name}"


def _last_result_attrs(
    coord: PdcDartsCoordinator, data: PdcDartsData, photos: bool
) -> dict[str, Any]:
    match = data.last_result
    if match is None:
        return {}
    return _match_attrs(coord, match, include_photos=photos)


def _schedule_attrs(coord: PdcDartsCoordinator, data: PdcDartsData, photos: bool) -> dict[str, Any]:
    limit = int(coord.options[CONF_MAX_SCHEDULE])
    return {
        "matches": [
            _match_attrs(coord, m, include_photos=photos, include_stats=False)
            for m in data.schedule[:limit]
        ],
        "date": data.snapshot.local_date,
    }


def _results_attrs(coord: PdcDartsCoordinator, data: PdcDartsData, photos: bool) -> dict[str, Any]:
    limit = int(coord.options[CONF_MAX_RESULTS])
    return {
        "matches": [_match_attrs(coord, m, include_photos=photos) for m in data.results[:limit]],
        "date": data.snapshot.local_date,
    }


def _last_update_attrs(
    coord: PdcDartsCoordinator, data: PdcDartsData, photos: bool
) -> dict[str, Any]:
    return {
        "stale": data.stale,
        "provider_delayed": data.provider_delayed,
        "provider": coord.provider.name,
        "provider_version": data.snapshot.provider_version,
        "timezone": data.snapshot.timezone,
    }


SENSORS: tuple[PdcSensorDescription, ...] = (
    PdcSensorDescription(
        key="live_matches",
        translation_key="live_matches",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda c, d: len(d.live),
        attrs_fn=_live_attrs,
    ),
    PdcSensorDescription(
        key="current_match",
        translation_key="current_match",
        value_fn=lambda c, d: d.current.title if d.current else None,
        attrs_fn=_current_attrs,
    ),
    PdcSensorDescription(
        key="current_tournament",
        translation_key="current_tournament",
        value_fn=_tournament_value,
        attrs_fn=_tournament_attrs,
    ),
    PdcSensorDescription(
        key="sets", translation_key="sets", value_fn=_sets_value, attrs_fn=_sets_attrs
    ),
    PdcSensorDescription(
        key="legs", translation_key="legs", value_fn=_legs_value, attrs_fn=_legs_attrs
    ),
    PdcSensorDescription(
        key="next_match",
        translation_key="next_match",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=_next_value,
        attrs_fn=_next_attrs,
    ),
    PdcSensorDescription(
        key="last_result",
        translation_key="last_result",
        value_fn=_last_result_value,
        attrs_fn=_last_result_attrs,
    ),
    PdcSensorDescription(
        key="today_schedule",
        translation_key="today_schedule",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda c, d: len(d.schedule),
        attrs_fn=_schedule_attrs,
    ),
    PdcSensorDescription(
        key="today_results",
        translation_key="today_results",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda c, d: len(d.results),
        attrs_fn=_results_attrs,
    ),
    PdcSensorDescription(
        key="last_update",
        translation_key="last_update",
        device_class=SensorDeviceClass.TIMESTAMP,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda c, d: d.snapshot.updated_at or d.fetched_at,
        attrs_fn=_last_update_attrs,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PdcDartsConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the sensors."""
    coordinator = entry.runtime_data
    entities: list[SensorEntity] = [
        PdcDartsSensor(coordinator, description) for description in SENSORS
    ]
    entities.append(PdcDartsApiStatusSensor(coordinator))
    async_add_entities(entities)


class PdcDartsSensor(PdcDartsEntity, SensorEntity):
    """A sensor driven by the coordinator data."""

    entity_description: PdcSensorDescription
    # Must be a class attribute: Home Assistant combines it per class.
    _unrecorded_attributes = _MATCH_UNRECORDED

    def __init__(self, coordinator: PdcDartsCoordinator, description: PdcSensorDescription) -> None:
        """Initialise the sensor."""
        super().__init__(coordinator, description.key, "sensor")
        self.entity_description = description

    @property
    def available(self) -> bool:
        """Available when data exists."""
        return super().available and self.coordinator.data is not None

    @property
    def native_value(self) -> Any:
        """Return the state."""
        data = self.coordinator.data
        if data is None:
            return None
        return self.entity_description.value_fn(self.coordinator, data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return the attributes."""
        data = self.coordinator.data
        if data is None or self.entity_description.attrs_fn is None:
            return None
        return self.entity_description.attrs_fn(self.coordinator, data, self.show_photos)


class PdcDartsApiStatusSensor(PdcDartsEntity, SensorEntity):
    """State of the connection with the data provider. Always available."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = API_STATUS_OPTIONS
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _unrecorded_attributes = frozenset({"last_error", "last_error_at"})

    def __init__(self, coordinator: PdcDartsCoordinator) -> None:
        """Initialise the sensor."""
        super().__init__(coordinator, "api_status", "sensor")

    @property
    def available(self) -> bool:
        """The API status itself is always known."""
        return True

    @property
    def native_value(self) -> str:
        """Return the API status."""
        status = self.coordinator.health.status
        return status if status in API_STATUS_OPTIONS else "error"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return health details (no fast-changing values)."""
        health = self.coordinator.health
        interval = self.coordinator.update_interval
        return {
            "provider": self.coordinator.provider.name,
            "consecutive_errors": health.consecutive_errors,
            "last_error": health.last_error,
            "last_error_at": health.last_error_at.isoformat() if health.last_error_at else None,
            "retry_after": health.retry_after,
            "refresh_mode": health.mode,
            "refresh_interval": int(interval.total_seconds()) if interval else None,
            "stale": bool(self.coordinator.data and self.coordinator.data.stale),
        }
