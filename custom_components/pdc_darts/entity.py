"""Base entity and attribute helpers for PDC Darts Live."""

from __future__ import annotations

from collections.abc import Mapping, Set
from dataclasses import fields, replace
from typing import Any

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_SHOW_PHOTOS, DOMAIN, MANUFACTURER, MAX_VISIT_HISTORY, NAME, VERSION
from .coordinator import PdcDartsCoordinator
from .models import Match, MatchDetail, MatchStatus, Player, SideStats


class PdcDartsEntity(CoordinatorEntity[PdcDartsCoordinator]):
    """Common base of every PDC Darts entity."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: PdcDartsCoordinator, key: str, platform: str) -> None:
        """Initialise the entity."""
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        # Stable, language independent entity ids (sensor.pdc_darts_<key>).
        self.entity_id = f"{platform}.pdc_darts_{key}"
        self._attr_attribution = coordinator.provider.attribution
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="PDC Darts",
            manufacturer=MANUFACTURER,
            model=NAME,
            sw_version=VERSION,
            entry_type=DeviceEntryType.SERVICE,
            configuration_url="https://dartscores.co.uk/",
        )

    @property
    def show_photos(self) -> bool:
        """Whether player photo URLs are exposed."""
        return bool(self.coordinator.options[CONF_SHOW_PHOTOS])


def match_attributes(
    match: Match,
    *,
    include_photos: bool,
    detail: MatchDetail | None = None,
    include_stats: bool = True,
    include_visits: bool = False,
    favorites: Set[str] = frozenset(),
    photos: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """Serialise a match for attributes, keeping it compact.

    ``favorites`` holds casefolded names; ``photos`` maps casefolded names to
    directory photos used when the live feed has none.
    """
    photos = photos or {}

    def player(p: Player) -> dict[str, Any]:
        key = p.name.casefold()
        return p.as_dict(
            include_photo=include_photos, favorite=key in favorites, fallback_photo=photos.get(key)
        )

    data: dict[str, Any] = {
        "id": match.id,
        "status": match.status.value,
        "competition": match.event,
        "round": match.round,
        "start": match.start.isoformat() if match.start else None,
        "format": match.format.value,
        "best_of_sets": match.best_of_sets,
        "best_of_legs": match.best_of_legs,
        "sets_to_win": match.sets_to_win,
        "legs_to_win": match.legs_to_win,
        "home": player(match.home),
        "away": player(match.away),
        "home_score": match.home_score,
        "away_score": match.away_score,
        "home_sets": match.home_sets,
        "away_sets": match.away_sets,
        "home_legs": match.home_legs,
        "away_legs": match.away_legs,
    }
    if match.status is MatchStatus.FINISHED:
        data["winner"] = match.winner_name
        data["winner_side"] = match.winner
    live = match.live
    if live is not None:
        data.update(live.as_dict())
        data["set_board"] = [s.as_dict() for s in live.sets]
    if include_stats:
        home_stats = _merge_stats(match.home_stats, detail.home_stats if detail else None)
        away_stats = _merge_stats(match.away_stats, detail.away_stats if detail else None)
        if home_stats.has_data or away_stats.has_data:
            data["stats"] = {"home": home_stats.as_dict(), "away": away_stats.as_dict()}
    if detail is not None:
        data["next_thrower_estimate"] = detail.next_thrower_estimate()
        if include_visits:
            data["visits"] = [v.as_dict() for v in detail.visits[-MAX_VISIT_HISTORY:]]
            data["legs_history"] = [
                {"set": leg.set, "leg": leg.leg, "winner": leg.winner, "complete": leg.complete}
                for leg in detail.legs
            ]
    if match.event_url:
        data["event_url"] = match.event_url
    return data


def _merge_stats(primary: SideStats, fallback: SideStats | None) -> SideStats:
    """Fill unknown live-feed statistics from the detail feed."""
    if fallback is None:
        return primary
    updates = {
        f.name: getattr(fallback, f.name)
        for f in fields(primary)
        if getattr(primary, f.name) is None and getattr(fallback, f.name) is not None
    }
    return replace(primary, **updates) if updates else primary
