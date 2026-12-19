"""Calendar of today's tracked PDC matches.

The provider only publishes today's schedule and results, so the calendar
never shows more than the current (UK) day. It has no end times either: the
end of a match is estimated from its format and labelled as such.
"""

from __future__ import annotations

from datetime import datetime, timedelta

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from . import PdcDartsConfigEntry
from .coordinator import PdcDartsCoordinator
from .entity import PdcDartsEntity
from .models import Match, MatchFormat, MatchStatus

PARALLEL_UPDATES = 0

#: Rough length of a leg and of a set, to estimate when a match ends.
MINUTES_PER_LEG = 6
MINUTES_PER_SET = 25
MIN_DURATION = timedelta(minutes=20)
DEFAULT_DURATION = timedelta(minutes=45)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PdcDartsConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the calendar."""
    async_add_entities([PdcDartsCalendar(entry.runtime_data)])


def estimated_duration(match: Match) -> timedelta:
    """Estimate how long a match lasts from its format."""
    if match.format is MatchFormat.SETS and match.sets_to_win:
        return max(MIN_DURATION, timedelta(minutes=MINUTES_PER_SET * match.sets_to_win))
    if match.legs_to_win:
        return max(MIN_DURATION, timedelta(minutes=MINUTES_PER_LEG * match.legs_to_win))
    return DEFAULT_DURATION


def match_event(match: Match, favorites: set[str], now: datetime) -> CalendarEvent | None:
    """Build the calendar event of a match (None without a start time)."""
    if match.start is None:
        return None
    end = match.start + estimated_duration(match)
    if match.status is MatchStatus.LIVE:
        end = max(end, now + timedelta(minutes=5))
    star = "★ " if favorites and match.player_side(favorites) else ""
    details = [match.event, match.round]
    if match.status is MatchStatus.FINISHED and match.score_text:
        details.append(f"{match.score_text} ({match.winner_name or '?'})")
    elif match.status is MatchStatus.LIVE:
        details.append(f"LIVE {match.score_text or ''}".strip())
    details.append("estimated end")
    return CalendarEvent(
        start=match.start,
        end=end,
        summary=f"{star}{match.title}",
        description=" · ".join(d for d in details if d),
        uid=f"pdc_darts_{match.id}",
    )


class PdcDartsCalendar(PdcDartsEntity, CalendarEntity):
    """Today's tracked matches (live, scheduled and finished)."""

    def __init__(self, coordinator: PdcDartsCoordinator) -> None:
        """Initialise the calendar."""
        super().__init__(coordinator, "matches", "calendar")

    @property
    def available(self) -> bool:
        """Available when data exists."""
        return super().available and self.coordinator.data is not None

    def _events(self) -> list[CalendarEvent]:
        data = self.coordinator.data
        if data is None:
            return []
        now = dt_util.utcnow()
        events = [
            event
            for match in (*data.live, *data.schedule, *data.results)
            if (event := match_event(match, self.coordinator.favorites, now)) is not None
        ]
        return sorted(events, key=lambda e: (e.start_datetime_local, e.summary))

    @property
    def event(self) -> CalendarEvent | None:
        """The live match, else the next one."""
        now = dt_util.utcnow()
        upcoming = [e for e in self._events() if e.end_datetime_local > now]
        return upcoming[0] if upcoming else None

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        """Events overlapping the requested range."""
        return [
            e
            for e in self._events()
            if e.start_datetime_local < end_date and e.end_datetime_local > start_date
        ]
