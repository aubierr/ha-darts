"""Tests for the DartScores provider (HTTP handling and parsing)."""

from __future__ import annotations

from datetime import UTC, date, datetime
from typing import Any
from zoneinfo import ZoneInfo

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
import pytest
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.pdc_darts.api.dartscores import (
    DartScoresProvider,
    as_float,
    as_int,
    parse_competitions,
    parse_detail,
    parse_player_directory,
    parse_retry_after,
    parse_snapshot,
    parse_start,
)
from custom_components.pdc_darts.exceptions import (
    ApiConnectionError,
    ApiForbiddenError,
    ApiHttpError,
    ApiNotFoundError,
    ApiRateLimitError,
    ApiResponseError,
    ApiServerError,
    ApiTimeoutError,
)
from custom_components.pdc_darts.models import MatchFormat, MatchStatus, PlayerProfile

from .conftest import (
    DETAIL_URL,
    EVENTS_URL,
    LIVE_URL,
    PAST_EVENTS_URL,
    PLAYERS_URL,
    load_json,
    load_text,
)

LONDON = ZoneInfo("Europe/London")


# --- helpers ---------------------------------------------------------------------
@pytest.mark.parametrize(
    ("value", "expected"),
    [(3, 3), ("4", 4), (5.0, 5), (5.5, None), (None, None), (True, None), ("x", None)],
)
def test_as_int(value: Any, expected: int | None) -> None:
    """Integers are parsed strictly."""
    assert as_int(value) == expected


def test_as_float() -> None:
    """Floats accept ints and numeric strings, never bools."""
    assert as_float(66.67) == 66.67
    assert as_float(50) == 50.0
    assert as_float("1.5") == 1.5
    assert as_float(False) is None
    assert as_float(None) is None


def test_parse_retry_after() -> None:
    """Both header forms are supported and bounded."""
    now = datetime(2026, 12, 18, 21, 0, tzinfo=UTC)
    assert parse_retry_after("120") == 120.0
    assert parse_retry_after("Fri, 18 Dec 2026 21:01:00 GMT", now) == 60.0
    assert parse_retry_after("999999") == 3600.0
    assert parse_retry_after("garbage") is None
    assert parse_retry_after(None) is None


def test_parse_start_year_rollover() -> None:
    """The year of 'Thu 2 Jan' seen on 30 Dec is the next year."""
    start = parse_start("Thu 2 Jan", "19:00", date(2026, 12, 30), LONDON)
    assert start == datetime(2027, 1, 2, 19, 0, tzinfo=LONDON)
    assert parse_start("Fri 18 Dec", "TBC", date(2026, 12, 18), LONDON) is None
    assert parse_start(None, "19:00", date(2026, 12, 18), LONDON) is None


# --- snapshot parsing -----------------------------------------------------------------
def test_parse_real_schedule(schedule_payload: dict[str, Any]) -> None:
    """The real response of 19 Dec 2026 (no live match) parses."""
    snap = parse_snapshot(schedule_payload)
    assert snap.live == ()
    assert snap.results == ()
    assert len(snap.schedule) == 8
    first = snap.schedule[0]
    assert first.id == "104672"
    assert first.status is MatchStatus.SCHEDULED
    assert first.format is MatchFormat.SETS
    assert first.start == datetime(2026, 12, 19, 12, 40, tzinfo=LONDON)
    assert first.home.photo is not None
    assert first.away.photo is None  # empty string -> None
    # Unknown statistics stay unknown: never 0.
    assert first.home_stats.average is None
    assert first.home_stats.has_data is False
    assert first.live is None
    assert snap.updated_at == datetime(2026, 12, 19, 4, 49, 53, tzinfo=UTC)


def test_parse_two_live_matches(live_payload: dict[str, Any]) -> None:
    """Sets and legs formats are both understood."""
    snap = parse_snapshot(live_payload)
    assert [m.id for m in snap.live] == ["104001", "104673"]
    legs, sets = snap.live

    assert sets.format is MatchFormat.SETS
    assert sets.home_sets == 0
    assert sets.home_legs == 2 and sets.away_legs == 2
    assert sets.sets_to_win == 3 and sets.legs_to_win == 3
    assert sets.live is not None and sets.live.home_remaining == 202
    assert sets.away.country is None
    assert sets.away_stats.checkout_percentage == 66.67

    assert legs.format is MatchFormat.LEGS
    assert legs.home_sets is None
    assert legs.home_legs == 4 and legs.away_legs == 3
    assert legs.legs_to_win == 6
    assert legs.away_stats.average is None
    assert legs.home_stats.average == 91.5

    assert snap.results[0].status is MatchStatus.FINISHED
    assert snap.results[0].winner == "home"


def test_parse_snapshot_tolerates_garbage(live_payload: dict[str, Any]) -> None:
    """Malformed and duplicated matches are dropped, not fatal."""
    live_payload["matches"].append({"id": "abc"})
    live_payload["matches"].append("nope")
    live_payload["matches"].append(dict(live_payload["matches"][0]))
    live_payload["today_schedule"].append({**live_payload["matches"][0], "status": 0})
    live_payload["matches"][0]["status"] = 42
    snap = parse_snapshot(live_payload)
    assert len(snap.live) == 2
    # Unknown status inside the live list keeps the list default.
    assert snap.live[0].status is MatchStatus.LIVE
    assert snap.live[0].raw_status == 42
    # The same match in schedule is not duplicated.
    assert "104001" not in {m.id for m in snap.schedule}


@pytest.mark.parametrize(
    "payload", [[], "x", {}, {"configured": False, "matches": []}, {"version": "1"}]
)
def test_parse_snapshot_invalid(payload: Any) -> None:
    """Unusable payloads raise ApiResponseError."""
    with pytest.raises(ApiResponseError):
        parse_snapshot(payload)


# --- detail parsing -------------------------------------------------------------------
def test_parse_detail_sets() -> None:
    """Real detail of a sets match."""
    detail = parse_detail(load_json("match_visits_sets.json"), "104673")
    assert detail.status is MatchStatus.FINISHED
    assert len(detail.legs) == 13
    assert len(detail.visits) == 129
    assert detail.legs[0].winner == "home"
    assert detail.legs[0].visits[-1].checkout is True
    assert detail.legs[0].visits[-1].darts is None  # unknown dart count kept as None
    assert detail.live is not None
    assert [(s.home, s.away) for s in detail.live.sets] == [(3, 2), (3, 2), (3, 0)]
    assert detail.home_stats is not None and detail.home_stats.high_checkout == 160
    assert detail.home_stats.checkout_percentage is None
    assert detail.invalid_dart_counts == 5
    assert detail.next_thrower_estimate() is None  # leg complete


def test_parse_detail_legs() -> None:
    """Real detail of a legs-only match (no set board, no scoreboard)."""
    detail = parse_detail(load_json("match_visits_legs.json"), "104000")
    assert len(detail.legs) == 10
    assert {leg.set for leg in detail.legs} == {1}
    assert detail.live is not None and detail.live.sets == ()
    assert detail.home_stats is None


def test_parse_detail_not_found() -> None:
    """'Match not found.' maps to ApiNotFoundError."""
    with pytest.raises(ApiNotFoundError):
        parse_detail(load_json("match_visits_not_found.json"), "104400")


# --- HTTP layer ----------------------------------------------------------------------------
async def test_get_snapshot(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, live_payload: dict[str, Any]
) -> None:
    """A good answer is parsed and identified with a User-Agent."""
    aioclient_mock.get(LIVE_URL, json=live_payload)
    provider = DartScoresProvider(async_get_clientsession(hass))
    snap = await provider.async_get_snapshot()
    assert len(snap.live) == 2
    headers = aioclient_mock.mock_calls[0][3]
    assert headers["User-Agent"].startswith("HomeAssistant-PDCDartsLive/")


async def test_get_detail(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    """The detail endpoint is called with the match id."""
    aioclient_mock.get(DETAIL_URL, json=load_json("match_visits_sets.json"))
    provider = DartScoresProvider(async_get_clientsession(hass))
    detail = await provider.async_get_match_detail("104673")
    assert detail.match_id == "104673"
    assert str(aioclient_mock.mock_calls[0][1]).endswith("match=104673")
    with pytest.raises(ApiNotFoundError):
        await provider.async_get_match_detail("../etc")


@pytest.mark.parametrize(
    ("status", "headers", "error", "retry_after"),
    [
        (403, None, ApiForbiddenError, None),
        (401, None, ApiForbiddenError, None),
        (429, {"Retry-After": "90"}, ApiRateLimitError, 90.0),
        (429, None, ApiRateLimitError, None),
        (500, None, ApiServerError, None),
        (503, {"Retry-After": "30"}, ApiServerError, 30.0),
        (404, None, ApiNotFoundError, None),
        (302, None, ApiHttpError, None),
    ],
)
async def test_http_errors(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    status: int,
    headers: dict[str, str] | None,
    error: type[Exception],
    retry_after: float | None,
) -> None:
    """HTTP errors map to typed exceptions carrying Retry-After."""
    aioclient_mock.get(LIVE_URL, status=status, headers=headers)
    provider = DartScoresProvider(async_get_clientsession(hass))
    with pytest.raises(error) as exc:
        await provider.async_get_snapshot()
    assert getattr(exc.value, "retry_after", None) == retry_after


@pytest.mark.parametrize(
    ("exc", "error"),
    [
        (TimeoutError(), ApiTimeoutError),
        (aiohttp.ClientConnectionError(), ApiConnectionError),
        (aiohttp.ClientError(), ApiConnectionError),
    ],
)
async def test_network_errors(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, exc: Exception, error: type[Exception]
) -> None:
    """Timeouts and lost connections map to connection errors."""
    aioclient_mock.get(LIVE_URL, exc=exc)
    provider = DartScoresProvider(async_get_clientsession(hass))
    with pytest.raises(error):
        await provider.async_get_snapshot()


async def test_invalid_json(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    """A non-JSON body raises ApiResponseError."""
    aioclient_mock.get(LIVE_URL, text="<html>maintenance</html>")
    provider = DartScoresProvider(async_get_clientsession(hass))
    with pytest.raises(ApiResponseError):
        await provider.async_get_snapshot()


def test_parse_player_directory() -> None:
    """Cards give rank, country and photo; the A-Z index adds the others."""
    players = parse_player_directory(load_text("players.html"))
    assert [p.name for p in players] == [
        "Luke Littler",
        "Michael van Gerwen",
        "Peter Wright",
        "Carl Sneyd",
        "José Marques",
    ]
    littler = players[0]
    assert littler == PlayerProfile(
        name="Luke Littler",
        country="England",
        photo="https://example.invalid/littler.webp",
        rank=1,
        slug="luke-littler",
    )
    assert players[2].photo is None  # no photo: never invented
    assert players[4].country is None  # empty country stays unknown
    assert parse_player_directory("<html>changed layout</html>") == []


def test_player_profile_round_trip() -> None:
    """Profiles survive storage; unusable items are dropped."""
    profile = PlayerProfile(name="Peter Wright", country="Scotland", rank=20)
    assert PlayerProfile.from_dict(profile.as_dict()) == profile
    assert PlayerProfile.from_dict({"name": " "}) is None
    assert PlayerProfile.from_dict({"name": "X", "rank": True}) == PlayerProfile(name="X")


async def test_get_players(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    """The directory is read as HTML; an empty page is an error."""
    aioclient_mock.get(PLAYERS_URL, text=load_text("players.html"))
    provider = DartScoresProvider(async_get_clientsession(hass))
    assert len(await provider.async_get_players()) == 5
    assert aioclient_mock.mock_calls[0][3]["Accept"] == "text/html"

    aioclient_mock.clear_requests()
    aioclient_mock.get(PLAYERS_URL, text="<html></html>")
    with pytest.raises(ApiResponseError):
        await provider.async_get_players()


def test_parse_competitions() -> None:
    """Editions are merged into one name per competition."""
    assert parse_competitions(load_text("events.html")) == [
        "German Darts Championship",
        "PDC World Darts Championship",
        "Players Championship",
        "Women's World Matchplay",
    ]
    assert parse_competitions("<html></html>") == []


async def test_get_competitions(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    """Both pages are merged; one failing page is tolerated, two are an error."""
    provider = DartScoresProvider(async_get_clientsession(hass))
    aioclient_mock.get(EVENTS_URL, text=load_text("events.html"))
    aioclient_mock.get(PAST_EVENTS_URL, text='<a href="/events/2026/x"><h2>The Masters</h2></a>')
    names = await provider.async_get_competitions()
    assert names[-1] == "Women's World Matchplay"
    assert "The Masters" in names

    aioclient_mock.clear_requests()
    aioclient_mock.get(EVENTS_URL, status=503)
    aioclient_mock.get(PAST_EVENTS_URL, status=403)
    with pytest.raises(ApiForbiddenError):
        await provider.async_get_competitions()

    aioclient_mock.clear_requests()
    aioclient_mock.get(EVENTS_URL, text="<html></html>")
    aioclient_mock.get(PAST_EVENTS_URL, text="<html></html>")
    with pytest.raises(ApiResponseError):
        await provider.async_get_competitions()
