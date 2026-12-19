"""Detect match events by comparing successive snapshots.

The tracker keeps a small *baseline* per match (status, scores, legs per set,
180 counters and which one-shot events were already fired). Baselines are
persisted by the coordinator, so a restart, a reload or a reconnection never
fires the same event twice:

* an event is only fired for a *forward* change compared to the baseline;
* a backward change (provider correction) silently updates the baseline;
* a match seen for the first time only creates a baseline, except a live
  match when the tracker is already primed (it then fires ``match_started``);
* one-shot events (start/end/favourite win) are flagged in the baseline.
"""

from __future__ import annotations

from collections.abc import Set
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from .const import (
    BASELINE_RETENTION,
    EVENT_180,
    EVENT_FAVORITE_WON,
    EVENT_LEG_WON,
    EVENT_MATCH_ENDED,
    EVENT_MATCH_STARTED,
    EVENT_SCORE_CHANGED,
    EVENT_SET_WON,
)
from .models import Match, MatchFormat, MatchStatus, Side

SIDES: tuple[Side, Side] = ("home", "away")


@dataclass(frozen=True, slots=True)
class DartsEvent:
    """An event to fire on the Home Assistant bus."""

    event_type: str
    data: dict[str, Any]


def match_event_data(match: Match, favorites: Set[str] = frozenset()) -> dict[str, Any]:
    """Common payload of every match event.

    ``favorite`` tells whether a favourite player is in the match, so that
    automations and blueprints can keep only their matches.
    """
    return {
        "match_id": match.id,
        "competition": match.event,
        "round": match.round,
        "format": match.format.value,
        "status": match.status.value,
        "home": match.home.name,
        "away": match.away.name,
        "home_score": match.home_score,
        "away_score": match.away_score,
        "home_sets": match.home_sets,
        "away_sets": match.away_sets,
        "home_legs": match.home_legs,
        "away_legs": match.away_legs,
        "best_of_sets": match.best_of_sets,
        "best_of_legs": match.best_of_legs,
        "favorite": match.player_side(favorites) is not None if favorites else False,
    }


def _legs_board(match: Match) -> dict[str, list[int]] | None:
    """Legs won per set, keyed by set number (as str for JSON storage)."""
    fmt = match.format
    if fmt is MatchFormat.LEGS:
        if match.home_score is None or match.away_score is None:
            return None
        return {"1": [match.home_score, match.away_score]}
    live = match.live
    if live is None:
        return None
    if live.sets:
        board = {
            str(s.number): [s.home, s.away]
            for s in live.sets
            if s.home is not None and s.away is not None
        }
        return board or None
    if live.current_set is not None and live.home_legs is not None and live.away_legs is not None:
        return {str(live.current_set): [live.home_legs, live.away_legs]}
    return None


class EventTracker:
    """Compute events from successive match states."""

    def __init__(
        self, baselines: dict[str, dict[str, Any]] | None = None, *, primed: bool = False
    ) -> None:
        """Initialise from persisted baselines."""
        self._baselines: dict[str, dict[str, Any]] = dict(baselines or {})
        # When False, the next cycle only records baselines (first install).
        self.primed = primed

    @property
    def baselines(self) -> dict[str, dict[str, Any]]:
        """Baselines to persist."""
        return self._baselines

    def process(
        self, matches: list[Match] | tuple[Match, ...], favorites: set[str], now: datetime
    ) -> list[DartsEvent]:
        """Update baselines with the tracked matches and return new events."""
        events: list[DartsEvent] = []
        for match in matches:
            events.extend(self._process_match(match, favorites, now))
        self._prune(now)
        self.primed = True
        return events

    # ------------------------------------------------------------------------
    def _process_match(self, match: Match, favorites: set[str], now: datetime) -> list[DartsEvent]:
        prev = self._baselines.get(match.id)
        current = self._state(match)
        current["seen"] = now.isoformat()

        if prev is None:
            current["started_fired"] = match.status in (MatchStatus.LIVE, MatchStatus.FINISHED)
            current["ended_fired"] = match.status is MatchStatus.FINISHED
            self._baselines[match.id] = current
            if self.primed and match.status is MatchStatus.LIVE:
                return [DartsEvent(EVENT_MATCH_STARTED, match_event_data(match, favorites))]
            return []

        events: list[DartsEvent] = []
        base = match_event_data(match, favorites)

        # --- one-shot: start ---------------------------------------------------
        if match.status is MatchStatus.LIVE and not prev.get("started_fired"):
            events.append(DartsEvent(EVENT_MATCH_STARTED, base))
            prev["started_fired"] = True
        if match.status is MatchStatus.FINISHED:
            prev["started_fired"] = True

        # --- scores ----------------------------------------------------------------
        events.extend(self._diff_scores(match, prev, current, base))
        events.extend(self._diff_180s(match, prev, current, base))

        # --- one-shot: end -----------------------------------------------------------
        if match.status is MatchStatus.FINISHED and not prev.get("ended_fired"):
            winner = match.winner
            end_data = {
                **base,
                "winner": match.winner_name,
                "winner_side": winner,
                "loser": match.player("away" if winner == "home" else "home").name
                if winner
                else None,
            }
            events.append(DartsEvent(EVENT_MATCH_ENDED, end_data))
            prev["ended_fired"] = True
            if winner and match.player(winner).name.casefold() in favorites:
                events.append(
                    DartsEvent(
                        EVENT_FAVORITE_WON, {**end_data, "player": match.player(winner).name}
                    )
                )

        prev["status"] = current["status"]
        prev["seen"] = current["seen"]
        for event in events:
            player = event.data.get("player") if "side" in event.data else None
            if isinstance(player, str):
                event.data["player_favorite"] = player.casefold() in favorites
        return events

    def _diff_scores(
        self, match: Match, prev: dict[str, Any], current: dict[str, Any], base: dict[str, Any]
    ) -> list[DartsEvent]:
        events: list[DartsEvent] = []
        changed = False

        # Leg won: compare the legs board set by set.
        new_board: dict[str, list[int]] | None = current["board"]
        old_board: dict[str, list[int]] | None = prev.get("board")
        if new_board is not None:
            if old_board is not None:
                for set_no, (new_home, new_away) in sorted(
                    new_board.items(), key=lambda kv: int(kv[0])
                ):
                    old_home, old_away = old_board.get(set_no, [0, 0])
                    if (new_home, new_away) != (old_home, old_away):
                        changed = True
                    side: Side
                    for side, old, new in (
                        ("home", old_home, new_home),
                        ("away", old_away, new_away),
                    ):
                        for value in range(old + 1, new + 1):
                            other = new_away if side == "home" else new_home
                            # Leg number within the set (sets) or match (legs).
                            leg_no = value + other
                            events.append(
                                DartsEvent(
                                    EVENT_LEG_WON,
                                    {
                                        **base,
                                        "side": side,
                                        "player": match.player(side).name,
                                        "set": int(set_no)
                                        if match.format is not MatchFormat.LEGS
                                        else None,
                                        "leg": leg_no,
                                        "legs_won": value,
                                    },
                                )
                            )
            prev["board"] = new_board

        # Set won (sets format only): compare the main score.
        for side in SIDES:
            key = f"{side}_score"
            new_value = current[key]
            old_value = prev.get(key)
            if new_value is None:
                continue
            if old_value is not None and new_value != old_value:
                changed = True
                if match.format is MatchFormat.SETS:
                    for value in range(old_value + 1, new_value + 1):
                        events.append(
                            DartsEvent(
                                EVENT_SET_WON,
                                {
                                    **base,
                                    "side": side,
                                    "player": match.player(side).name,
                                    "sets_won": value,
                                },
                            )
                        )
            prev[key] = new_value

        if changed and match.status in (MatchStatus.LIVE, MatchStatus.FINISHED):
            # Only announce forward progress; a correction is silent.
            forward = [e for e in events if e.event_type in (EVENT_LEG_WON, EVENT_SET_WON)]
            if forward:
                events.insert(0, DartsEvent(EVENT_SCORE_CHANGED, base))
        return events

    def _diff_180s(
        self, match: Match, prev: dict[str, Any], current: dict[str, Any], base: dict[str, Any]
    ) -> list[DartsEvent]:
        events: list[DartsEvent] = []
        for side in SIDES:
            key = f"{side}_180s"
            new_value = current[key]
            old_value = prev.get(key)
            if new_value is None:
                continue
            if old_value is not None and match.status is not MatchStatus.SCHEDULED:
                for count in range(old_value + 1, new_value + 1):
                    events.append(
                        DartsEvent(
                            EVENT_180,
                            {
                                **base,
                                "side": side,
                                "player": match.player(side).name,
                                "count": count,
                            },
                        )
                    )
            prev[key] = new_value
        return events

    @staticmethod
    def _state(match: Match) -> dict[str, Any]:
        return {
            "status": match.status.value,
            "home_score": match.home_score,
            "away_score": match.away_score,
            "board": _legs_board(match),
            "home_180s": match.home_stats.one_eighties,
            "away_180s": match.away_stats.one_eighties,
        }

    def _prune(self, now: datetime) -> None:
        limit = now - BASELINE_RETENTION
        for match_id in list(self._baselines):
            seen = self._baselines[match_id].get("seen")
            try:
                seen_at = datetime.fromisoformat(seen) if seen else None
            except ValueError:
                seen_at = None
            if seen_at is None or seen_at < limit:
                del self._baselines[match_id]
