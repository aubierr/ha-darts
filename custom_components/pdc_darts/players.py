"""Directories read from the provider's public pages: players and competitions.

They are only needed while the options are open (and, for player photos, as a
fallback in the entities), so they are fetched on demand, at most once every
``PLAYER_DIRECTORY_TTL``, and kept in a ``Store``. When the provider cannot be
reached the last saved copy is used, however old.
"""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from datetime import datetime
import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .api.base import DartsDataProvider
from .const import (
    COMPETITIONS_STORAGE_KEY,
    DOMAIN,
    PLAYER_DIRECTORY_TTL,
    PLAYERS_STORAGE_KEY,
    STORAGE_VERSION,
)
from .exceptions import PdcDartsError
from .models import PlayerProfile

_LOGGER = logging.getLogger(__name__)


@dataclass(slots=True)
class _Cache:
    """One cached list."""

    items: list[Any] = field(default_factory=list)
    fetched_at: datetime | None = None
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    loaded: bool = False

    def is_fresh(self, now: datetime) -> bool:
        """Whether the copy is recent enough to skip a request."""
        return self.fetched_at is not None and now - self.fetched_at < PLAYER_DIRECTORY_TTL


def _cache(hass: HomeAssistant, key: str) -> _Cache:
    caches: dict[str, _Cache] = hass.data.setdefault(f"{DOMAIN}_directories", {})
    return caches.setdefault(key, _Cache())


async def _async_load(hass: HomeAssistant, key: str, decode: Callable[[Any], Any | None]) -> _Cache:
    """Return the cache, loaded from storage on first use (caller holds the lock)."""
    cache = _cache(hass, key)
    if not cache.loaded:
        cache.loaded = True
        stored = await Store[dict[str, Any]](hass, STORAGE_VERSION, key).async_load()
        if isinstance(stored, dict):
            # 0.2.x saved the player directory under "players".
            raw_items = stored.get("items") or stored.get("players") or []
            cache.items = [item for raw in raw_items if (item := decode(raw)) is not None]
            cache.fetched_at = dt_util.parse_datetime(str(stored.get("fetched_at") or ""))
    return cache


async def _async_get(
    hass: HomeAssistant,
    key: str,
    fetch: Callable[[], Awaitable[list[Any]]],
    decode: Callable[[Any], Any | None],
    encode: Callable[[Any], Any],
) -> list[Any]:
    cache = _cache(hass, key)
    async with cache.lock:
        await _async_load(hass, key, decode)
        now = dt_util.utcnow()
        if cache.is_fresh(now):
            return cache.items
        try:
            items = await fetch()
        except PdcDartsError as err:
            _LOGGER.debug("%s unavailable, using the saved copy: %s", key, err)
            return cache.items
        if items:
            cache.items = items
            cache.fetched_at = now
            await Store[dict[str, Any]](hass, STORAGE_VERSION, key).async_save(
                {"fetched_at": now.isoformat(), "items": [encode(i) for i in items]}
            )
        return cache.items


def _decode_player(raw: Any) -> PlayerProfile | None:
    return PlayerProfile.from_dict(raw) if isinstance(raw, dict) else None


def _decode_competition(raw: Any) -> str | None:
    return raw.strip() if isinstance(raw, str) and raw.strip() else None


async def async_get_player_directory(
    hass: HomeAssistant, provider: DartsDataProvider
) -> list[PlayerProfile]:
    """Return the player directory, refreshing it at most once per TTL."""
    return await _async_get(
        hass, PLAYERS_STORAGE_KEY, provider.async_get_players, _decode_player, PlayerProfile.as_dict
    )


async def async_get_saved_player_directory(hass: HomeAssistant) -> list[PlayerProfile]:
    """Return the saved player directory without any request."""
    cache = _cache(hass, PLAYERS_STORAGE_KEY)
    async with cache.lock:
        return list((await _async_load(hass, PLAYERS_STORAGE_KEY, _decode_player)).items)


async def async_get_competition_directory(
    hass: HomeAssistant, provider: DartsDataProvider
) -> list[str]:
    """Return the competitions known to the provider, refreshed at most once per TTL."""
    return await _async_get(
        hass, COMPETITIONS_STORAGE_KEY, provider.async_get_competitions, _decode_competition, str
    )


async def async_remove_directories(hass: HomeAssistant) -> None:
    """Forget the cached directories (entry removed)."""
    hass.data.pop(f"{DOMAIN}_directories", None)
    for key in (PLAYERS_STORAGE_KEY, COMPETITIONS_STORAGE_KEY):
        await Store[dict[str, Any]](hass, STORAGE_VERSION, key).async_remove()
