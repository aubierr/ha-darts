"""Tests for event detection and de-duplication."""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime, timedelta
import json
from typing import Any

from custom_components.pdc_darts.api.dartscores import parse_snapshot
from custom_components.pdc_darts.const import (
    EVENT_180,
    EVENT_FAVORITE_WON,
    EVENT_LEG_WON,
    EVENT_MATCH_ENDED,
    EVENT_MATCH_STARTED,
    EVENT_SCORE_CHANGED,
    EVENT_SET_WON,
)
from custom_components.pdc_darts.events import EventTracker
from custom_components.pdc_darts.models import LiveState, Match, MatchStatus, SetScore, SideStats

NOW = datetime(2026, 12, 18, 21, 40, tzinfo=UTC)


def _matches(payload: dict[str, Any]) -> tuple[Match, Match]:
    legs, sets = parse_snapshot(payload).live
    return legs, sets


def _types(events: list[Any]) -> list[str]:
    return [e.event_type for e in events]


def _with_board(match: Match, board: list[tuple[int, int, bool]], **live: Any) -> Match:
    assert match.live is not None
    sets = tuple(SetScore(i + 1, h, a, c) for i, (h, a, c) in enumerate(board))
    return replace(match, live=replace(match.live, sets=sets, **live))


def test_first_cycle_only_records(live_payload: dict[str, Any]) -> None:
    """A fresh install never fires events for what is already there."""
    tracker = EventTracker()
    assert tracker.process(list(_matches(live_payload)), set(), NOW) == []
    assert tracker.primed


def test_scheduled_to_live_fires_started(live_payload: dict[str, Any]) -> None:
    """A scheduled match becoming live fires match_started once."""
    _, sets = _matches(live_payload)
    scheduled = replace(sets, status=MatchStatus.SCHEDULED, live=None)
    tracker = EventTracker()
    tracker.process([scheduled], set(), NOW)
    events = tracker.process([sets], set(), NOW)
    assert _types(events) == [EVENT_MATCH_STARTED]
    assert events[0].data["home"] == "Michael van Gerwen"
    assert tracker.process([sets], set(), NOW) == []


def test_new_live_match_when_primed(live_payload: dict[str, Any]) -> None:
    """A match that appears directly live fires match_started when primed."""
    _, sets = _matches(live_payload)
    tracker = EventTracker(primed=True)
    assert _types(tracker.process([sets], set(), NOW)) == [EVENT_MATCH_STARTED]


def test_leg_and_set_won_in_sets_format(live_payload: dict[str, Any]) -> None:
    """Winning the deciding leg of a set fires leg_won and set_won."""
    _, sets = _matches(live_payload)
    tracker = EventTracker()
    tracker.process([sets], set(), NOW)

    after = _with_board(
        replace(sets, home_score=1),
        [(3, 2, True), (0, 0, False)],
        current_set=2,
        home_legs=0,
        away_legs=0,
    )
    events = tracker.process([after], set(), NOW)
    assert _types(events) == [EVENT_SCORE_CHANGED, EVENT_LEG_WON, EVENT_SET_WON]
    leg = events[1].data
    assert (leg["side"], leg["set"], leg["leg"], leg["player"]) == (
        "home",
        1,
        5,
        "Michael van Gerwen",
    )
    assert events[2].data["sets_won"] == 1


def test_leg_won_in_legs_format(live_payload: dict[str, Any]) -> None:
    """In a legs match, the main score is the legs score."""
    legs, _ = _matches(live_payload)
    tracker = EventTracker()
    tracker.process([legs], set(), NOW)
    events = tracker.process([replace(legs, away_score=4)], set(), NOW)
    assert _types(events) == [EVENT_SCORE_CHANGED, EVENT_LEG_WON]
    assert events[1].data["side"] == "away"
    assert events[1].data["set"] is None
    assert events[1].data["leg"] == 8


def test_180_counter(live_payload: dict[str, Any]) -> None:
    """Each new 180 fires one event, even two in one cycle."""
    _, sets = _matches(live_payload)
    tracker = EventTracker()
    tracker.process([sets], set(), NOW)
    more = replace(sets, away_stats=replace(sets.away_stats, one_eighties=3))
    events = tracker.process([more], set(), NOW)
    assert _types(events) == [EVENT_180, EVENT_180]
    assert [e.data["count"] for e in events] == [2, 3]
    assert events[0].data["player"] == "Jose Marques"


def test_unknown_values_never_fire(live_payload: dict[str, Any]) -> None:
    """A statistic that becomes unknown is not a change (no 0 substitution)."""
    _, sets = _matches(live_payload)
    tracker = EventTracker()
    tracker.process([sets], set(), NOW)
    unknown = replace(sets, away_stats=SideStats(), home_score=None, live=None)
    assert tracker.process([unknown], set(), NOW) == []
    # When values come back unchanged nothing fires either.
    assert tracker.process([sets], set(), NOW) == []


def test_correction_is_silent(live_payload: dict[str, Any]) -> None:
    """Backward corrections update the baseline without events."""
    legs, _ = _matches(live_payload)
    tracker = EventTracker()
    tracker.process([legs], set(), NOW)
    corrected = replace(legs, home_score=3)
    assert tracker.process([corrected], set(), NOW) == []
    # The re-correction forward is a genuine new leg.
    assert EVENT_LEG_WON in _types(tracker.process([legs], set(), NOW))


def test_match_end_and_favorite(live_payload: dict[str, Any]) -> None:
    """End of match fires once, with the favourite win."""
    _, sets = _matches(live_payload)
    tracker = EventTracker()
    tracker.process([sets], set(), NOW)
    final = replace(
        sets,
        status=MatchStatus.FINISHED,
        home_score=3,
        live=LiveState(sets=(SetScore(1, 2, 2, False),), current_set=1),
    )
    favorites = {"michael van gerwen"}
    events = tracker.process([final], favorites, NOW)
    assert EVENT_MATCH_ENDED in _types(events)
    ended = next(e for e in events if e.event_type == EVENT_MATCH_ENDED)
    assert ended.data["winner"] == "Michael van Gerwen"
    assert ended.data["loser"] == "Jose Marques"
    assert _types(events)[-1] == EVENT_FAVORITE_WON
    assert tracker.process([final], favorites, NOW) == []
    # A provider flip back to live then finished does not repeat the end.
    tracker.process([replace(final, status=MatchStatus.LIVE)], favorites, NOW)
    assert EVENT_MATCH_ENDED not in _types(tracker.process([final], favorites, NOW))


def test_no_duplicates_after_restart(live_payload: dict[str, Any]) -> None:
    """Baselines survive a JSON round trip (restart / reload)."""
    legs, sets = _matches(live_payload)
    tracker = EventTracker()
    tracker.process([legs, sets], set(), NOW)
    stored = json.loads(json.dumps(tracker.baselines))

    restarted = EventTracker(stored, primed=True)
    assert restarted.process([legs, sets], set(), NOW) == []
    events = restarted.process([replace(legs, home_score=5)], set(), NOW)
    assert EVENT_LEG_WON in _types(events)


def test_finished_match_seen_first_is_silent(live_payload: dict[str, Any]) -> None:
    """A result discovered after downtime does not fire a late end."""
    _, sets = _matches(live_payload)
    tracker = EventTracker(primed=True)
    final = replace(sets, status=MatchStatus.FINISHED, home_score=3)
    assert tracker.process([final], {"michael van gerwen"}, NOW) == []


def test_baselines_pruned(live_payload: dict[str, Any]) -> None:
    """Old baselines are forgotten."""
    legs, _ = _matches(live_payload)
    tracker = EventTracker()
    tracker.process([legs], set(), NOW)
    tracker.process([], set(), NOW + timedelta(days=4))
    assert tracker.baselines == {}
