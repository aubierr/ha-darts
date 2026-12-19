"""Provider-agnostic data models.

Every provider (see ``api/``) converts its payloads into these immutable
objects. Missing values are kept as ``None``: a value is never replaced by
``0`` when that would change its meaning (e.g. an average that is not known
yet is *unknown*, not zero).
"""

from __future__ import annotations

from collections.abc import Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Any, Literal

Side = Literal["home", "away"]


class MatchStatus(StrEnum):
    """Normalised match status."""

    SCHEDULED = "scheduled"
    LIVE = "live"
    FINISHED = "finished"
    UNKNOWN = "unknown"


class MatchFormat(StrEnum):
    """How a match is won."""

    SETS = "sets"
    LEGS = "legs"
    UNKNOWN = "unknown"


def _to_win(best_of: int | None) -> int | None:
    """Return how many units are needed to win a 'best of N'."""
    if best_of is None or best_of <= 0:
        return None
    return best_of // 2 + 1


@dataclass(frozen=True, slots=True)
class Player:
    """A player as reported by the provider."""

    name: str
    country: str | None = None
    photo: str | None = None
    provider_id: int | None = None
    url: str | None = None

    def as_dict(
        self, *, include_photo: bool, favorite: bool = False, fallback_photo: str | None = None
    ) -> dict[str, Any]:
        """Serialise for entity attributes.

        ``fallback_photo`` (from the player directory) is used only when the
        live feed has no photo for the player.
        """
        data: dict[str, Any] = {"name": self.name, "country": self.country, "favorite": favorite}
        if include_photo:
            data["photo"] = self.photo or fallback_photo
        return data


@dataclass(frozen=True, slots=True)
class PlayerProfile:
    """A player from the provider's player directory."""

    name: str
    country: str | None = None
    photo: str | None = None
    rank: int | None = None
    slug: str | None = None

    def as_dict(self) -> dict[str, Any]:
        """Serialise for storage."""
        return {
            "name": self.name,
            "country": self.country,
            "photo": self.photo,
            "rank": self.rank,
            "slug": self.slug,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PlayerProfile | None:
        """Rebuild from storage; None when unusable."""
        name = data.get("name")
        if not isinstance(name, str) or not name.strip():
            return None
        rank = data.get("rank")
        return cls(
            name=name.strip(),
            country=data.get("country") if isinstance(data.get("country"), str) else None,
            photo=data.get("photo") if isinstance(data.get("photo"), str) else None,
            rank=rank if isinstance(rank, int) and not isinstance(rank, bool) else None,
            slug=data.get("slug") if isinstance(data.get("slug"), str) else None,
        )


@dataclass(frozen=True, slots=True)
class SetScore:
    """Legs won by each player in one set."""

    number: int
    home: int | None
    away: int | None
    complete: bool | None

    def as_dict(self) -> dict[str, Any]:
        """Serialise for entity attributes."""
        return {"set": self.number, "home": self.home, "away": self.away, "complete": self.complete}


@dataclass(frozen=True, slots=True)
class SideStats:
    """Statistics of one player in one match. ``None`` means unknown."""

    average: float | None = None
    one_eighties: int | None = None
    plus_140: int | None = None
    plus_100: int | None = None
    checkout_100_plus: int | None = None
    high_checkout: int | None = None
    checkout_percentage: float | None = None

    @property
    def has_data(self) -> bool:
        """Return True when at least one statistic is known."""
        return any(
            value is not None
            for value in (
                self.average,
                self.one_eighties,
                self.plus_140,
                self.plus_100,
                self.checkout_100_plus,
                self.high_checkout,
                self.checkout_percentage,
            )
        )

    def as_dict(self) -> dict[str, Any]:
        """Serialise for entity attributes."""
        return {
            "average": self.average,
            "180s": self.one_eighties,
            "140_plus": self.plus_140,
            "100_plus": self.plus_100,
            "checkout_100_plus": self.checkout_100_plus,
            "high_checkout": self.high_checkout,
            "checkout_percentage": self.checkout_percentage,
        }


@dataclass(frozen=True, slots=True)
class LiveState:
    """In-play state of a match (scores within the current leg/set)."""

    visit_count: int | None = None
    current_set: int | None = None
    current_leg: int | None = None
    start_score: int | None = None
    home_remaining: int | None = None
    away_remaining: int | None = None
    home_last_visit: int | None = None
    away_last_visit: int | None = None
    leg_complete: bool | None = None
    home_legs: int | None = None
    away_legs: int | None = None
    visits_behind: bool | None = None
    sets: tuple[SetScore, ...] = ()

    def as_dict(self) -> dict[str, Any]:
        """Serialise for entity attributes."""
        return {
            "visit_count": self.visit_count,
            "current_set": self.current_set,
            "current_leg": self.current_leg,
            "start_score": self.start_score,
            "home_remaining": self.home_remaining,
            "away_remaining": self.away_remaining,
            "home_last_visit": self.home_last_visit,
            "away_last_visit": self.away_last_visit,
            "leg_complete": self.leg_complete,
            "visits_behind": self.visits_behind,
        }


@dataclass(frozen=True, slots=True)
class Visit:
    """One visit (up to three darts) at the board."""

    set: int | None
    leg: int | None
    number: int | None
    side: Side | None
    score: int | None
    darts: int | None
    home_remaining: int | None
    away_remaining: int | None
    checkout: bool

    def as_dict(self) -> dict[str, Any]:
        """Serialise for entity attributes."""
        return {
            "set": self.set,
            "leg": self.leg,
            "visit": self.number,
            "side": self.side,
            "score": self.score,
            "darts": self.darts,
            "home_remaining": self.home_remaining,
            "away_remaining": self.away_remaining,
            "checkout": self.checkout,
        }


@dataclass(frozen=True, slots=True)
class Leg:
    """A leg with its visits."""

    set: int | None
    leg: int | None
    start_score: int | None
    complete: bool | None
    winner: Side | None
    visits: tuple[Visit, ...] = ()


@dataclass(frozen=True, slots=True)
class MatchDetail:
    """Detailed data of a match (visit by visit)."""

    match_id: str
    status: MatchStatus
    legs: tuple[Leg, ...]
    live: LiveState | None
    home_stats: SideStats | None
    away_stats: SideStats | None
    provider_updated_at: datetime | None
    duplicates_excluded: int | None = None
    invalid_dart_counts: int | None = None

    @property
    def visits(self) -> list[Visit]:
        """All visits, oldest first."""
        return [visit for leg in self.legs for visit in leg.visits]

    @property
    def current_leg(self) -> Leg | None:
        """The most recent leg."""
        return self.legs[-1] if self.legs else None

    def next_thrower_estimate(self) -> Side | None:
        """Estimate who throws next.

        The provider does not expose the player at the oche. The estimate is
        the opponent of the last recorded visit in an unfinished leg; it is
        only returned when the provider does not report delayed visits.
        """
        leg = self.current_leg
        if leg is None or leg.complete or not leg.visits:
            return None
        if self.live is not None and self.live.visits_behind:
            return None
        last = leg.visits[-1].side
        if last is None:
            return None
        return "away" if last == "home" else "home"


@dataclass(frozen=True, slots=True)
class Match:
    """A match as listed by the provider."""

    id: str
    status: MatchStatus
    raw_status: int | None
    event: str
    home: Player
    away: Player
    series: str | None = None
    event_id: int | None = None
    event_url: str | None = None
    round: str | None = None
    start: datetime | None = None
    date_label: str | None = None
    time_label: str | None = None
    home_score: int | None = None
    away_score: int | None = None
    best_of_sets: int | None = None
    best_of_legs: int | None = None
    live: LiveState | None = None
    home_stats: SideStats = field(default_factory=SideStats)
    away_stats: SideStats = field(default_factory=SideStats)

    # --- format ---------------------------------------------------------------
    @property
    def format(self) -> MatchFormat:
        """Sets or legs format."""
        if self.best_of_sets:
            return MatchFormat.SETS
        if self.best_of_legs:
            return MatchFormat.LEGS
        if self.live is not None and self.live.sets:
            return MatchFormat.SETS
        return MatchFormat.UNKNOWN

    @property
    def sets_to_win(self) -> int | None:
        """Sets needed to win the match (sets format only)."""
        return _to_win(self.best_of_sets) if self.format is MatchFormat.SETS else None

    @property
    def legs_to_win(self) -> int | None:
        """Legs needed to win the current set (sets) or the match (legs)."""
        return _to_win(self.best_of_legs)

    # --- scores ---------------------------------------------------------------
    @property
    def home_sets(self) -> int | None:
        """Sets won by the home player."""
        return self.home_score if self.format is MatchFormat.SETS else None

    @property
    def away_sets(self) -> int | None:
        """Sets won by the away player."""
        return self.away_score if self.format is MatchFormat.SETS else None

    @property
    def home_legs(self) -> int | None:
        """Legs won in the current set (sets format) or in the match (legs)."""
        if self.format is MatchFormat.SETS:
            return self.live.home_legs if self.live else None
        if self.format is MatchFormat.LEGS:
            return self.home_score
        return self.live.home_legs if self.live else None

    @property
    def away_legs(self) -> int | None:
        """Legs won in the current set (sets format) or in the match (legs)."""
        if self.format is MatchFormat.SETS:
            return self.live.away_legs if self.live else None
        if self.format is MatchFormat.LEGS:
            return self.away_score
        return self.live.away_legs if self.live else None

    @property
    def winner(self) -> Side | None:
        """Winner side of a finished match, None otherwise (or on a draw)."""
        if self.status is not MatchStatus.FINISHED:
            return None
        if self.home_score is None or self.away_score is None:
            return None
        if self.home_score > self.away_score:
            return "home"
        if self.away_score > self.home_score:
            return "away"
        return None

    @property
    def winner_name(self) -> str | None:
        """Name of the winner."""
        side = self.winner
        if side is None:
            return None
        return self.home.name if side == "home" else self.away.name

    @property
    def title(self) -> str:
        """Human readable 'Home vs Away'."""
        return f"{self.home.name} vs {self.away.name}"

    @property
    def score_text(self) -> str | None:
        """Main score, e.g. '2-1'. None when unknown."""
        if self.home_score is None or self.away_score is None:
            return None
        return f"{self.home_score}-{self.away_score}"

    def player_side(self, names: Set[str]) -> Side | None:
        """Return the side of the first player whose casefolded name is in names."""
        if self.home.name.casefold() in names:
            return "home"
        if self.away.name.casefold() in names:
            return "away"
        return None

    def player(self, side: Side) -> Player:
        """Return the player of a side."""
        return self.home if side == "home" else self.away


@dataclass(frozen=True, slots=True)
class Snapshot:
    """Everything a provider returned in one refresh."""

    provider: str
    provider_version: str | None
    updated_at: datetime | None
    local_date: str | None
    timezone: str | None
    live: tuple[Match, ...]
    results: tuple[Match, ...]
    schedule: tuple[Match, ...]

    @property
    def all_matches(self) -> tuple[Match, ...]:
        """Live, results and schedule together."""
        return self.live + self.results + self.schedule
