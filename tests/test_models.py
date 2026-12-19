"""Tests for the provider-agnostic models."""

from __future__ import annotations

from dataclasses import replace
from typing import Any

from custom_components.pdc_darts.api.dartscores import parse_detail, parse_snapshot
from custom_components.pdc_darts.models import (
    Leg,
    LiveState,
    Match,
    MatchDetail,
    MatchFormat,
    MatchStatus,
    Player,
    Visit,
)

from .conftest import load_json


def _match(**kwargs: Any) -> Match:
    base: dict[str, Any] = {
        "id": "1",
        "status": MatchStatus.LIVE,
        "raw_status": -1,
        "event": "Test",
        "home": Player("A"),
        "away": Player("B"),
    }
    base.update(kwargs)
    return Match(**base)


def test_format_detection() -> None:
    """Sets, legs and unknown formats."""
    assert _match(best_of_sets=7).format is MatchFormat.SETS
    assert _match(best_of_legs=11).format is MatchFormat.LEGS
    assert _match().format is MatchFormat.UNKNOWN


def test_winner_requires_finished_and_scores() -> None:
    """No winner unless finished with known scores; draws have none."""
    assert _match(home_score=3, away_score=1).winner is None
    finished = _match(status=MatchStatus.FINISHED, home_score=1, away_score=3)
    assert finished.winner == "away"
    assert finished.winner_name == "B"
    assert _match(status=MatchStatus.FINISHED, home_score=None, away_score=3).winner is None
    assert _match(status=MatchStatus.FINISHED, home_score=6, away_score=6).winner is None


def test_unknown_scores_stay_unknown() -> None:
    """Missing data is never turned into 0."""
    match = _match(best_of_sets=5)
    assert match.home_sets is None
    assert match.home_legs is None
    assert match.score_text is None


def test_favourite_side() -> None:
    """Favourites are matched case-insensitively."""
    match = _match(home=Player("Luke Humphries"), away=Player("Luke Littler"))
    assert match.player_side({"luke littler"}) == "away"
    assert match.player_side({"nobody"}) is None


def test_next_thrower_estimate() -> None:
    """The opponent of the last visit throws next, unless visits lag."""
    visit = Visit(1, 1, 1, "home", 60, 3, 441, 501, False)
    leg = Leg(1, 1, 501, False, None, (visit,))
    detail = MatchDetail("1", MatchStatus.LIVE, (leg,), LiveState(), None, None, None)
    assert detail.next_thrower_estimate() == "away"
    lagging = replace(detail, live=LiveState(visits_behind=True))
    assert lagging.next_thrower_estimate() is None


def test_real_details_are_consistent(live_payload: dict[str, Any]) -> None:
    """Legs won in the real detail match the final set board."""
    detail = parse_detail(load_json("match_visits_sets.json"), "104673")
    wins = [leg.winner for leg in detail.legs if leg.set == 1]
    assert wins.count("home") == 3 and wins.count("away") == 2
    snap = parse_snapshot(live_payload)
    assert {m.id for m in snap.all_matches} >= {"104673", "104001"}
