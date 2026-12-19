"""Data update coordinator for PDC Darts Live.

One coordinator per config entry performs every request (entities never call
the provider). It adapts its refresh interval to what is happening, backs off
on errors, honours ``Retry-After`` and keeps serving the last good data -
clearly flagged as stale - for a short grace period.
"""

from __future__ import annotations

import asyncio
from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta
import logging
from typing import TYPE_CHECKING, Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import DartsDataProvider
from .const import (
    BACKOFF_MAX,
    CONF_COMPETITIONS,
    CONF_DETAILED_STATS,
    CONF_FAVORITE_PLAYERS,
    CONF_FIRE_EVENTS,
    CONF_ONLY_FAVORITES,
    CONF_SCAN_INTERVAL_IDLE,
    CONF_SCAN_INTERVAL_IMMINENT,
    CONF_SCAN_INTERVAL_LIVE,
    CONF_SCAN_INTERVAL_OFFSEASON,
    DEFAULT_OPTIONS,
    DOMAIN,
    EVENT_API_RESTORED,
    EVENT_API_UNAVAILABLE,
    FORBIDDEN_BACKOFF,
    IMMINENT_OVERDUE_WINDOW,
    IMMINENT_WINDOW,
    MAX_DETAIL_REQUESTS_PER_CYCLE,
    MAX_KNOWN_COMPETITIONS,
    MAX_KNOWN_PLAYERS,
    MIN_SCAN_INTERVAL,
    PROVIDER_DELAY_THRESHOLD,
    STALE_GRACE,
    STORAGE_KEY,
    STORAGE_VERSION,
    STORE_SAVE_DELAY,
    UNAVAILABLE_AFTER_ERRORS,
)
from .events import EventTracker
from .exceptions import ApiForbiddenError, ApiNotFoundError, ApiRateLimitError, PdcDartsError
from .models import Match, MatchDetail, MatchStatus, Snapshot
from .players import async_get_saved_player_directory

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry

_LOGGER = logging.getLogger(__name__)

MODE_LIVE = "live"
MODE_IMMINENT = "imminent"
MODE_IDLE = "idle"
MODE_OFFSEASON = "offseason"

STATUS_OK = "ok"
STATUS_DELAYED = "delayed"


@dataclass(slots=True)
class ApiHealth:
    """State of the connection to the provider (always available)."""

    status: str = "unknown"
    available: bool | None = None
    consecutive_errors: int = 0
    last_error: str | None = None
    last_error_at: datetime | None = None
    last_success: datetime | None = None
    last_attempt: datetime | None = None
    retry_after: float | None = None
    next_refresh: datetime | None = None
    mode: str = MODE_OFFSEASON
    requests: int = 0
    detail_requests: int = 0


@dataclass(slots=True)
class PdcDartsData:
    """Data shared by every entity."""

    snapshot: Snapshot
    live: list[Match]
    results: list[Match]
    schedule: list[Match]
    details: dict[str, MatchDetail] = field(default_factory=dict)
    fetched_at: datetime | None = None
    stale: bool = False
    provider_delayed: bool = False
    untracked_live: int = 0

    @property
    def current(self) -> Match | None:
        """Match shown by the 'current match' entities (highest priority)."""
        return self.live[0] if self.live else None

    @property
    def next_match(self) -> Match | None:
        """Next scheduled tracked match."""
        return self.schedule[0] if self.schedule else None

    @property
    def last_result(self) -> Match | None:
        """Most recent tracked result."""
        return self.results[0] if self.results else None


def _matches_competition(match: Match, competitions: list[str]) -> bool:
    """A competition filter matches when it is contained in the event name."""
    if not competitions:
        return True
    event = match.event.casefold()
    return any(item.casefold() in event for item in competitions if item)


class PdcDartsCoordinator(DataUpdateCoordinator[PdcDartsData]):
    """Fetch PDC darts data for one config entry."""

    config_entry: ConfigEntry

    def __init__(
        self, hass: HomeAssistant, entry: ConfigEntry, provider: DartsDataProvider
    ) -> None:
        """Initialise the coordinator."""
        self.provider = provider
        self.options: dict[str, Any] = {**DEFAULT_OPTIONS, **entry.options}
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=self._interval_for(MODE_IDLE)),
            always_update=False,
        )
        self.health = ApiHealth()
        self.favorites: set[str] = {
            name.strip().casefold()
            for name in self.options[CONF_FAVORITE_PLAYERS]
            if isinstance(name, str) and name.strip()
        }
        self.competitions: list[str] = [
            c.strip() for c in self.options[CONF_COMPETITIONS] if isinstance(c, str) and c.strip()
        ]
        self._store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, f"{STORAGE_KEY}.{entry.entry_id}"
        )
        self.tracker = EventTracker()
        self.known_competitions: list[str] = []
        self.known_players: list[str] = []
        self._details: dict[str, MatchDetail] = {}
        #: Directory photos (casefolded name -> URL), used when the feed has none.
        self.player_photos: dict[str, str] = {}
        self._detail_blocked_until: datetime | None = None

    # --- setup / storage ------------------------------------------------------
    async def _async_setup(self) -> None:
        """Load persisted baselines before the first refresh."""
        self.player_photos = {
            p.name.casefold(): p.photo
            for p in await async_get_saved_player_directory(self.hass)
            if p.photo
        }
        stored = await self._store.async_load()
        if stored:
            self.tracker = EventTracker(stored.get("baselines") or {}, primed=True)
            self.known_competitions = list(stored.get("competitions") or [])
            self.known_players = list(stored.get("players") or [])

    def _schedule_save(self) -> None:
        self._store.async_delay_save(self._data_to_store, STORE_SAVE_DELAY)

    def _data_to_store(self) -> dict[str, Any]:
        return {
            "baselines": self.tracker.baselines,
            "competitions": self.known_competitions[-MAX_KNOWN_COMPETITIONS:],
            "players": self.known_players[-MAX_KNOWN_PLAYERS:],
        }

    async def async_shutdown(self) -> None:
        """Flush storage on unload."""
        await super().async_shutdown()
        await self._store.async_save(self._data_to_store())

    # --- intervals --------------------------------------------------------------
    def _interval_for(self, mode: str) -> int:
        key = {
            MODE_LIVE: CONF_SCAN_INTERVAL_LIVE,
            MODE_IMMINENT: CONF_SCAN_INTERVAL_IMMINENT,
            MODE_IDLE: CONF_SCAN_INTERVAL_IDLE,
            MODE_OFFSEASON: CONF_SCAN_INTERVAL_OFFSEASON,
        }[mode]
        return max(MIN_SCAN_INTERVAL, int(self.options[key]))

    def _compute_mode(self, data: PdcDartsData, now: datetime) -> tuple[str, float]:
        """Return the refresh mode and interval (seconds)."""
        if data.live:
            mode = MODE_LIVE
        elif any(
            m.start is not None
            and m.start - IMMINENT_WINDOW <= now <= m.start + IMMINENT_OVERDUE_WINDOW
            for m in data.schedule
        ):
            mode = MODE_IMMINENT
        elif data.schedule or data.results:
            mode = MODE_IDLE
        else:
            mode = MODE_OFFSEASON
        interval = float(self._interval_for(mode))
        if mode in (MODE_IDLE, MODE_OFFSEASON):
            # Wake up in time for the next scheduled match.
            starts = [m.start for m in data.schedule if m.start and m.start > now]
            if starts:
                wake = (min(starts) - IMMINENT_WINDOW - now).total_seconds()
                interval = min(interval, max(float(self._interval_for(MODE_IMMINENT)), wake))
        return mode, interval

    # --- update -------------------------------------------------------------------
    async def _async_update_data(self) -> PdcDartsData:
        now = dt_util.utcnow()
        self.health.last_attempt = now
        self.health.requests += 1
        try:
            snapshot = await self.provider.async_get_snapshot()
        except PdcDartsError as err:
            return self._handle_error(err, now)

        self._mark_success(now)
        self._remember(snapshot.all_matches)

        live = self._filter(snapshot.live)
        results = self._filter(snapshot.results)
        schedule = self._filter(snapshot.schedule)
        live.sort(key=self._live_priority)
        results.sort(
            key=lambda m: (m.start or datetime.min.replace(tzinfo=now.tzinfo), m.id), reverse=True
        )
        schedule.sort(key=lambda m: (m.start is None, m.start or now, m.id))

        if self.options[CONF_DETAILED_STATS]:
            await self._refresh_details(live, now)
        else:
            self._details.clear()

        data = PdcDartsData(
            snapshot=snapshot,
            live=live,
            results=results,
            schedule=schedule,
            details={m.id: self._details[m.id] for m in live if m.id in self._details},
            fetched_at=now,
            untracked_live=len(snapshot.live) - len(live),
        )
        data.provider_delayed = bool(
            live
            and snapshot.updated_at is not None
            and now - snapshot.updated_at > PROVIDER_DELAY_THRESHOLD
        )
        self.health.status = STATUS_DELAYED if data.provider_delayed else STATUS_OK

        events = self.tracker.process([*live, *results, *schedule], self.favorites, now)
        if self.options[CONF_FIRE_EVENTS]:
            for event in events:
                self.hass.bus.async_fire(event.event_type, event.data)
        self._schedule_save()

        mode, interval = self._compute_mode(data, now)
        self._set_interval(mode, interval, now)
        return data

    def _filter(self, matches: Iterable[Match]) -> list[Match]:
        result = []
        for match in matches:
            if not _matches_competition(match, self.competitions):
                continue
            if (
                self.options[CONF_ONLY_FAVORITES]
                and self.favorites
                and match.player_side(self.favorites) is None
            ):
                continue
            result.append(match)
        return result

    def _live_priority(self, match: Match) -> tuple[int, float, str]:
        favorite = 0 if self.favorites and match.player_side(self.favorites) else 1
        start = match.start.timestamp() if match.start else float("inf")
        return (favorite, start, match.id)

    def _remember(self, matches: Iterable[Match]) -> None:
        """Remember competitions and players for the options flow."""
        changed = False
        for match in matches:
            if match.event not in self.known_competitions:
                self.known_competitions.append(match.event)
                changed = True
            for player in (match.home.name, match.away.name):
                if player not in self.known_players:
                    self.known_players.append(player)
                    changed = True
        if changed:
            self.known_competitions = self.known_competitions[-MAX_KNOWN_COMPETITIONS:]
            self.known_players = self.known_players[-MAX_KNOWN_PLAYERS:]

    async def _refresh_details(self, live: list[Match], now: datetime) -> None:
        """Fetch visit detail only for live matches whose visits changed."""
        live_ids = {m.id for m in live}
        for match_id in list(self._details):
            if match_id not in live_ids:
                del self._details[match_id]
        if self._detail_blocked_until and now < self._detail_blocked_until:
            return
        wanted: list[Match] = []
        for match in live:
            if len(wanted) >= MAX_DETAIL_REQUESTS_PER_CYCLE:
                break
            cached = self._details.get(match.id)
            visit_count = match.live.visit_count if match.live else None
            if (
                cached is not None
                and cached.live is not None
                and visit_count is not None
                and cached.live.visit_count == visit_count
            ):
                continue
            wanted.append(match)
        if not wanted:
            return
        # Fetch in parallel: the view waits for the slowest request, not the sum.
        self.health.detail_requests += len(wanted)
        outcomes = await asyncio.gather(
            *(self.provider.async_get_match_detail(m.id) for m in wanted),
            return_exceptions=True,
        )
        for match, outcome in zip(wanted, outcomes, strict=True):
            if isinstance(outcome, ApiNotFoundError):
                _LOGGER.debug("No detail available for match %s", match.id)
            elif isinstance(outcome, ApiRateLimitError | ApiForbiddenError):
                delay = max(outcome.retry_after or 0, float(self._interval_for(MODE_IDLE)))
                self._detail_blocked_until = now + timedelta(seconds=delay)
                _LOGGER.warning("Detail endpoint refused (%s), pausing for %ss", outcome, delay)
            elif isinstance(outcome, PdcDartsError):
                _LOGGER.debug("Detail for match %s failed: %s", match.id, outcome)
            elif isinstance(outcome, BaseException):
                raise outcome
            elif outcome.match_id != match.id:
                _LOGGER.debug("Ignoring detail of %s returned for %s", outcome.match_id, match.id)
            else:
                self._details[match.id] = outcome

    # --- errors -------------------------------------------------------------------
    def _mark_success(self, now: datetime) -> None:
        was_unavailable = self.health.available is False
        self.health.available = True
        self.health.consecutive_errors = 0
        self.health.last_success = now
        self.health.retry_after = None
        if was_unavailable and self.options[CONF_FIRE_EVENTS]:
            self.hass.bus.async_fire(
                EVENT_API_RESTORED,
                {"provider": self.provider.name, "last_error": self.health.last_error},
            )

    def _handle_error(self, err: PdcDartsError, now: datetime) -> PdcDartsData:
        health = self.health
        health.consecutive_errors += 1
        health.status = err.status
        health.last_error = str(err)
        health.last_error_at = now
        retry_after = getattr(err, "retry_after", None)
        health.retry_after = retry_after

        mode = health.mode
        base = float(self._interval_for(mode if mode != MODE_LIVE else MODE_IMMINENT))
        delay = min(base * 2 ** (health.consecutive_errors - 1), BACKOFF_MAX.total_seconds())
        if isinstance(err, ApiForbiddenError):
            delay = max(delay, FORBIDDEN_BACKOFF.total_seconds())
        if retry_after is not None:
            delay = max(delay, retry_after)
        self._set_interval(mode, delay, now)

        becomes_unavailable = health.consecutive_errors >= UNAVAILABLE_AFTER_ERRORS or isinstance(
            err, ApiForbiddenError | ApiRateLimitError
        )
        if becomes_unavailable and health.available is not False:
            health.available = False
            if self.options[CONF_FIRE_EVENTS]:
                self.hass.bus.async_fire(
                    EVENT_API_UNAVAILABLE,
                    {
                        "provider": self.provider.name,
                        "status": err.status,
                        "error": str(err),
                        "retry_in": round(delay),
                    },
                )
        _LOGGER.log(
            logging.WARNING if becomes_unavailable else logging.DEBUG,
            "Update from %s failed (%s): %s; next attempt in %.0fs",
            self.provider.name,
            err.status,
            err,
            delay,
        )

        if (
            self.data is not None
            and health.last_success is not None
            and now - health.last_success <= STALE_GRACE
        ):
            return replace(self.data, stale=True)
        raise UpdateFailed(
            translation_domain=DOMAIN,
            translation_key="update_failed",
            translation_placeholders={"status": err.status, "error": str(err)},
        ) from err

    def _set_interval(self, mode: str, seconds: float, now: datetime) -> None:
        self.health.mode = mode
        seconds = max(float(MIN_SCAN_INTERVAL), seconds)
        self.update_interval = timedelta(seconds=seconds)
        self.health.next_refresh = now + self.update_interval

    def match_status_counts(self) -> dict[str, int]:
        """Counts used by diagnostics."""
        if self.data is None:
            return {}
        snap = self.data.snapshot
        return {
            "provider_live": len(snap.live),
            "provider_results": len(snap.results),
            "provider_schedule": len(snap.schedule),
            "tracked_live": len(self.data.live),
            "tracked_results": len(self.data.results),
            "tracked_schedule": len(self.data.schedule),
            "unknown_status": sum(1 for m in snap.all_matches if m.status is MatchStatus.UNKNOWN),
        }
