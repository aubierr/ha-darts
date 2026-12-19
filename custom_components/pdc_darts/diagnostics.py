"""Diagnostics for PDC Darts Live."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from . import PdcDartsConfigEntry
from .const import CONF_FAVORITE_PLAYERS, VERSION
from .entity import match_attributes

TO_REDACT = {CONF_FAVORITE_PLAYERS}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: PdcDartsConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    coordinator = entry.runtime_data
    data = coordinator.data
    health = asdict(coordinator.health)
    for key, value in health.items():
        if hasattr(value, "isoformat"):
            health[key] = value.isoformat()

    diag: dict[str, Any] = {
        "version": VERSION,
        "provider": coordinator.provider.key,
        "options": async_redact_data(dict(entry.options), TO_REDACT),
        "favorites_count": len(coordinator.favorites),
        "health": health,
        "update_interval": coordinator.update_interval.total_seconds()
        if coordinator.update_interval
        else None,
        "last_update_success": coordinator.last_update_success,
        "known_competitions": coordinator.known_competitions,
        "event_baselines": len(coordinator.tracker.baselines),
        "counts": coordinator.match_status_counts(),
    }
    if data is not None:
        diag["snapshot"] = {
            "provider_version": data.snapshot.provider_version,
            "updated_at": data.snapshot.updated_at.isoformat()
            if data.snapshot.updated_at
            else None,
            "local_date": data.snapshot.local_date,
            "timezone": data.snapshot.timezone,
            "stale": data.stale,
            "provider_delayed": data.provider_delayed,
        }
        diag["live"] = [
            match_attributes(m, include_photos=False, detail=data.details.get(m.id))
            for m in data.live
        ]
        diag["details"] = {
            match_id: {
                "legs": len(detail.legs),
                "visits": len(detail.visits),
                "duplicates_excluded": detail.duplicates_excluded,
                "invalid_dart_counts": detail.invalid_dart_counts,
            }
            for match_id, detail in data.details.items()
        }
    return diag
