"""Player directory: names, countries and photos for the favourites picker.

The directory is only needed while the options are open, so it is fetched on
demand, at most once every ``PLAYER_DIRECTORY_TTL``, and kept in a ``Store``.
When the provider cannot be reached the last saved copy is used, however old.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import datetime
import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .api.base import DartsDataProvider
from .const import DOMAIN, PLAYER_DIRECTORY_TTL, PLAYERS_STORAGE_KEY, STORAGE_VERSION
from .exceptions import PdcDartsError
from .models import PlayerProfile

_LOGGER = logging.getLogger(__name__)
_DATA_KEY = f"{DOMAIN}_player_directory"


@dataclass(slots=True)
class PlayerDirectory:
    """Cached player directory."""

    players: list[PlayerProfile] = field(default_factory=list)
    fetched_at: datetime | None = None
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    loaded: bool = False

    def is_fresh(self, now: datetime) -> bool:
        """Whether the copy is recent enough to skip a request."""
        return self.fetched_at is not None and now - self.fetched_at < PLAYER_DIRECTORY_TTL


def _store(hass: HomeAssistant) -> Store[dict[str, Any]]:
    return Store(hass, STORAGE_VERSION, PLAYERS_STORAGE_KEY)


async def async_get_player_directory(
    hass: HomeAssistant, provider: DartsDataProvider
) -> list[PlayerProfile]:
    """Return the player directory, refreshing it at most once per TTL."""
    directory: PlayerDirectory = hass.data.setdefault(_DATA_KEY, PlayerDirectory())
    async with directory.lock:
        store = _store(hass)
        if not directory.loaded:
            directory.loaded = True
            stored = await store.async_load()
            if isinstance(stored, dict):
                directory.players = [
                    profile
                    for item in stored.get("players") or []
                    if isinstance(item, dict) and (profile := PlayerProfile.from_dict(item))
                ]
                directory.fetched_at = dt_util.parse_datetime(str(stored.get("fetched_at") or ""))
        now = dt_util.utcnow()
        if directory.is_fresh(now):
            return directory.players
        try:
            players = await provider.async_get_players()
        except PdcDartsError as err:
            _LOGGER.debug("Player directory unavailable, using the saved copy: %s", err)
            return directory.players
        if players:
            directory.players = players
            directory.fetched_at = now
            await store.async_save(
                {"fetched_at": now.isoformat(), "players": [p.as_dict() for p in players]}
            )
        return directory.players


async def async_remove_player_directory(hass: HomeAssistant) -> None:
    """Forget the cached directory (entry removed)."""
    hass.data.pop(_DATA_KEY, None)
    await _store(hass).async_remove()
