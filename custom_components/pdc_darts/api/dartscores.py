"""DartScores.co.uk provider.

Uses two public, *undocumented* JSON endpoints of DartScores.co.uk:

* ``/api/live.php`` - live matches, today's results and today's schedule;
* ``/api/match-visits.php?match=<id>`` - visit-by-visit detail of one match.

There is no player or competition API, so the player directory and the list
of competitions are read from the public ``/players``, ``/events`` and
``/past-tournaments`` pages
(HTML, allowed by robots.txt). They are fetched at most once a day, only when
the options are opened (see ``players.py``).

The endpoints are not an official API: their format can change without notice.
Parsing is therefore defensive - unknown or malformed values become ``None``.
"""

from __future__ import annotations

import asyncio
from collections.abc import Mapping
from datetime import UTC, date, datetime, time
from email.utils import parsedate_to_datetime
from html import unescape
import logging
import re
from typing import Any, cast
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import aiohttp

from ..const import PROJECT_URL, REQUEST_TIMEOUT, VERSION
from ..exceptions import (
    ApiConnectionError,
    ApiForbiddenError,
    ApiHttpError,
    ApiNotFoundError,
    ApiRateLimitError,
    ApiResponseError,
    ApiServerError,
    ApiTimeoutError,
    PdcDartsError,
)
from ..models import (
    Leg,
    LiveState,
    Match,
    MatchDetail,
    MatchStatus,
    Player,
    PlayerProfile,
    SetScore,
    Side,
    SideStats,
    Snapshot,
    Visit,
)
from .base import DartsDataProvider

_LOGGER = logging.getLogger(__name__)

BASE_URL = "https://dartscores.co.uk"
LIVE_PATH = "/api/live.php"
DETAIL_PATH = "/api/match-visits.php"
PLAYERS_PATH = "/players"
EVENTS_PATH = "/events"
PAST_EVENTS_PATH = "/past-tournaments"
USER_AGENT = f"HomeAssistant-PDCDartsLive/{VERSION} (+{PROJECT_URL})"

_STATUS_MAP: dict[int, MatchStatus] = {
    -1: MatchStatus.LIVE,
    0: MatchStatus.SCHEDULED,
    1: MatchStatus.FINISHED,
}
_MONTHS = {
    m: i
    for i, m in enumerate(
        ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"),
        start=1,
    )
}
_DATE_RE = re.compile(r"(\d{1,2})\s+([A-Za-z]{3})")
_TIME_RE = re.compile(r"^\s*(\d{1,2}):(\d{2})\s*$")
_MAX_RETRY_AFTER = 3600.0


# --- Value helpers -----------------------------------------------------------
def as_int(value: Any) -> int | None:
    """Return an int, or None when the value is missing or not numeric."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value) if value.is_integer() else None
    if isinstance(value, str):
        try:
            return int(value.strip())
        except ValueError:
            return None
    return None


def as_float(value: Any) -> float | None:
    """Return a float, or None when the value is missing or not numeric."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, int | float):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value.strip())
        except ValueError:
            return None
    return None


def as_str(value: Any) -> str | None:
    """Return a stripped non-empty string or None."""
    if not isinstance(value, str):
        return None
    value = value.strip()
    return value or None


def as_bool(value: Any) -> bool | None:
    """Return a bool or None."""
    if isinstance(value, bool):
        return value
    if isinstance(value, int) and value in (0, 1):
        return bool(value)
    return None


def as_side(value: Any) -> Side | None:
    """Return 'home'/'away' or None."""
    if value in ("home", "away"):
        return cast("Side", value)
    return None


def as_mapping(value: Any) -> Mapping[str, Any]:
    """Return a mapping (empty when the value is not a dict)."""
    return value if isinstance(value, Mapping) else {}


def as_list(value: Any) -> list[Any]:
    """Return a list (empty when the value is not a list)."""
    return value if isinstance(value, list) else []


def as_url(value: Any) -> str | None:
    """Return an absolute https URL or None."""
    url = as_str(value)
    if url and url.startswith("https://"):
        return url
    return None


def as_site_url(value: Any) -> str | None:
    """Return an absolute URL for a site-relative path."""
    path = as_str(value)
    if path is None:
        return None
    if path.startswith("https://"):
        return path
    if path.startswith("/"):
        return f"{BASE_URL}{path}"
    return None


def parse_status(value: Any, default: MatchStatus = MatchStatus.UNKNOWN) -> MatchStatus:
    """Map the provider status code."""
    code = as_int(value)
    if code is None:
        return default
    return _STATUS_MAP.get(code, default)


def parse_datetime(value: Any) -> datetime | None:
    """Parse an ISO 8601 timestamp (timezone aware)."""
    text = as_str(value)
    if text is None:
        return None
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed


def parse_start(
    date_label: str | None, time_label: str | None, reference_date: date | None, tz: ZoneInfo | None
) -> datetime | None:
    """Build an aware start datetime from 'Fri 18 Dec' + '21:25'.

    The year is not part of the label: it is taken from the provider's
    reference date and corrected around new year.
    """
    if not date_label or not time_label or reference_date is None or tz is None:
        return None
    date_match = _DATE_RE.search(date_label)
    time_match = _TIME_RE.match(time_label)
    if date_match is None or time_match is None:
        return None
    month = _MONTHS.get(date_match.group(2).lower())
    if month is None:
        return None
    day = int(date_match.group(1))
    year = reference_date.year
    if month - reference_date.month > 6:
        year -= 1
    elif reference_date.month - month > 6:
        year += 1
    try:
        return datetime.combine(
            date(year, month, day),
            time(int(time_match.group(1)), int(time_match.group(2))),
            tzinfo=tz,
        )
    except ValueError:
        return None


def parse_retry_after(value: str | None, now: datetime | None = None) -> float | None:
    """Parse a Retry-After header (delta-seconds or HTTP-date)."""
    if not value:
        return None
    value = value.strip()
    seconds: float | None
    if value.isdigit():
        seconds = float(value)
    else:
        try:
            when = parsedate_to_datetime(value)
        except TypeError, ValueError:
            return None
        if when.tzinfo is None:
            when = when.replace(tzinfo=UTC)
        seconds = (when - (now or datetime.now(UTC))).total_seconds()
    return max(0.0, min(seconds, _MAX_RETRY_AFTER))


# --- Payload parsers -----------------------------------------------------------
def parse_set_board(value: Any) -> tuple[SetScore, ...]:
    """Parse ``set_board.sets``."""
    sets: list[SetScore] = []
    for raw in as_list(as_mapping(value).get("sets")):
        item = as_mapping(raw)
        number = as_int(item.get("set"))
        if number is None:
            continue
        sets.append(
            SetScore(
                number=number,
                home=as_int(item.get("home")),
                away=as_int(item.get("away")),
                complete=as_bool(item.get("complete")),
            )
        )
    sets.sort(key=lambda s: s.number)
    return tuple(sets)


def parse_live_state(value: Any) -> LiveState | None:
    """Parse ``visit_summary`` (live feed) or ``summary`` (detail feed)."""
    data = as_mapping(value)
    if not data or data.get("available") is False:
        return None
    set_board = as_mapping(data.get("set_board"))
    home_legs = as_int(data.get("home_legs"))
    away_legs = as_int(data.get("away_legs"))
    if home_legs is None:
        home_legs = as_int(set_board.get("home_legs"))
    if away_legs is None:
        away_legs = as_int(set_board.get("away_legs"))
    return LiveState(
        visit_count=as_int(data.get("visit_count")),
        current_set=as_int(data.get("current_set")),
        current_leg=as_int(data.get("current_leg")),
        start_score=as_int(data.get("start_score")),
        home_remaining=as_int(data.get("home_remaining")),
        away_remaining=as_int(data.get("away_remaining")),
        home_last_visit=as_int(data.get("home_last_visit")),
        away_last_visit=as_int(data.get("away_last_visit")),
        leg_complete=as_bool(data.get("leg_complete")),
        home_legs=home_legs,
        away_legs=away_legs,
        visits_behind=as_bool(data.get("visits_behind")),
        sets=parse_set_board(set_board),
    )


def parse_side_stats(stats: Any, side: Side) -> SideStats:
    """Parse the ``stats`` object for one side."""
    data = as_mapping(stats)
    return SideStats(
        average=as_float(data.get(f"average_{side}")),
        one_eighties=as_int(data.get(f"{side}_180s")),
        plus_140=as_int(data.get(f"{side}_140_plus")),
        plus_100=as_int(data.get(f"{side}_100_plus")),
        checkout_100_plus=as_int(data.get(f"{side}_checkout_100_plus")),
        high_checkout=as_int(data.get(f"{side}_high_checkout")),
        checkout_percentage=as_float(data.get(f"{side}_checkout_accuracy")),
    )


def parse_match(
    raw: Any, *, default_status: MatchStatus, reference_date: date | None, tz: ZoneInfo | None
) -> Match | None:
    """Parse one match of the live feed. Returns None when unusable."""
    data = as_mapping(raw)
    match_id = as_int(data.get("id"))
    home_name = as_str(data.get("home"))
    away_name = as_str(data.get("away"))
    if match_id is None or home_name is None or away_name is None:
        return None
    date_label = as_str(data.get("date"))
    time_label = as_str(data.get("time"))
    stats = data.get("stats")
    return Match(
        id=str(match_id),
        status=parse_status(data.get("status"), default_status),
        raw_status=as_int(data.get("status")),
        series=as_str(data.get("series")),
        event=as_str(data.get("event")) or "Unknown event",
        event_id=as_int(data.get("event_id")),
        event_url=as_site_url(data.get("event_url")),
        round=as_str(data.get("round")),
        start=parse_start(date_label, time_label, reference_date, tz),
        date_label=date_label,
        time_label=time_label,
        home=Player(
            name=home_name,
            country=as_str(data.get("home_country")),
            photo=as_url(data.get("home_photo")),
            provider_id=as_int(data.get("home_provider_player_id")),
            url=as_site_url(data.get("home_player_url")),
        ),
        away=Player(
            name=away_name,
            country=as_str(data.get("away_country")),
            photo=as_url(data.get("away_photo")),
            provider_id=as_int(data.get("away_provider_player_id")),
            url=as_site_url(data.get("away_player_url")),
        ),
        home_score=as_int(data.get("home_score")),
        away_score=as_int(data.get("away_score")),
        best_of_sets=as_int(data.get("best_of_sets")),
        best_of_legs=as_int(data.get("best_of_legs")),
        live=parse_live_state(data.get("visit_summary")),
        home_stats=parse_side_stats(stats, "home"),
        away_stats=parse_side_stats(stats, "away"),
    )


def parse_snapshot(payload: Any) -> Snapshot:
    """Parse the ``live.php`` payload."""
    data = as_mapping(payload)
    if not data:
        raise ApiResponseError("live feed is not a JSON object")
    if not any(key in data for key in ("matches", "today_results", "today_schedule")):
        raise ApiResponseError("live feed has no match lists")
    if data.get("configured") is False:
        raise ApiResponseError("live feed reports it is not configured")

    tz: ZoneInfo | None
    try:
        tz = ZoneInfo(as_str(data.get("display_timezone")) or "Europe/London")
    except ZoneInfoNotFoundError, ValueError:
        tz = None
    reference: date | None
    try:
        reference = date.fromisoformat(as_str(data.get("uk_date")) or "")
    except ValueError:
        reference = None

    def _parse_list(key: str, default: MatchStatus) -> tuple[Match, ...]:
        matches: list[Match] = []
        seen: set[str] = set()
        for raw in as_list(data.get(key)):
            match = parse_match(raw, default_status=default, reference_date=reference, tz=tz)
            if match is None:
                _LOGGER.debug("Ignoring malformed match in %s: %r", key, raw)
                continue
            if match.id in seen:
                continue
            seen.add(match.id)
            matches.append(match)
        return tuple(matches)

    live = _parse_list("matches", MatchStatus.LIVE)
    live_ids = {m.id for m in live}
    results = tuple(
        m for m in _parse_list("today_results", MatchStatus.FINISHED) if m.id not in live_ids
    )
    taken = live_ids | {m.id for m in results}
    schedule = tuple(
        m for m in _parse_list("today_schedule", MatchStatus.SCHEDULED) if m.id not in taken
    )
    return Snapshot(
        provider=DartScoresProvider.key,
        provider_version=as_str(data.get("version")),
        updated_at=parse_datetime(data.get("updated_at")),
        local_date=reference.isoformat() if reference else None,
        timezone=str(tz) if tz else None,
        live=live,
        results=results,
        schedule=schedule,
    )


def parse_detail(payload: Any, match_id: str) -> MatchDetail:
    """Parse the ``match-visits.php`` payload."""
    data = as_mapping(payload)
    if not data:
        raise ApiResponseError("match detail is not a JSON object")
    if data.get("ok") is False:
        error = as_str(data.get("error")) or "unknown error"
        if "not found" in error.lower():
            raise ApiNotFoundError(f"match {match_id}: {error}")
        raise ApiResponseError(f"match {match_id}: {error}")

    match = as_mapping(data.get("match"))
    summary = as_mapping(data.get("summary"))
    scoreboard = as_mapping(data.get("scoreboard"))
    quality = as_mapping(data.get("visit_quality") or summary.get("visit_quality"))
    diagnostic = as_mapping(data.get("live_diagnostic"))

    legs: list[Leg] = []
    for raw_leg in as_list(data.get("legs")):
        leg_data = as_mapping(raw_leg)
        set_no = as_int(leg_data.get("set"))
        leg_no = as_int(leg_data.get("leg"))
        visits = tuple(
            Visit(
                set=set_no,
                leg=leg_no,
                number=as_int(v.get("visit")),
                side=as_side(v.get("side")),
                score=as_int(v.get("score")),
                darts=as_int(v.get("darts")),
                home_remaining=as_int(v.get("home_remaining")),
                away_remaining=as_int(v.get("away_remaining")),
                checkout=as_bool(v.get("checkout")) is True,
            )
            for v in map(as_mapping, as_list(leg_data.get("visits")))
            if v
        )
        legs.append(
            Leg(
                set=set_no,
                leg=leg_no,
                start_score=as_int(leg_data.get("start_score")),
                complete=as_bool(leg_data.get("complete")),
                winner=as_side(leg_data.get("winner")),
                visits=visits,
            )
        )

    stats = scoreboard.get("stats")
    provider_ts = as_int(diagnostic.get("provider_updated_at"))
    return MatchDetail(
        match_id=str(as_int(match.get("id")) or match_id),
        status=parse_status(match.get("status") if match else scoreboard.get("status")),
        legs=tuple(legs),
        live=parse_live_state(summary),
        home_stats=parse_side_stats(stats, "home") if stats else None,
        away_stats=parse_side_stats(stats, "away") if stats else None,
        provider_updated_at=(datetime.fromtimestamp(provider_ts, UTC) if provider_ts else None),
        duplicates_excluded=as_int(quality.get("duplicates_excluded")),
        invalid_dart_counts=as_int(quality.get("invalid_dart_counts")),
    )


# --- Provider ------------------------------------------------------------------
_CARD_RE = re.compile(
    r'<a[^>]*class="[^"]*player-directory-card[^"]*"[^>]*href="/players/([a-z0-9-]+)"[^>]*>(.*?)</a>',
    re.S,
)
_INDEX_RE = re.compile(
    r'<a[^>]*href="/players/([a-z0-9-]+)"[^>]*>([^<]+)<small>([^<]*)</small></a>', re.S
)
_TAG_RE = re.compile(r"<[^>]+>")


def _text(fragment: str | None) -> str | None:
    if fragment is None:
        return None
    value = " ".join(unescape(_TAG_RE.sub(" ", fragment)).split())
    return value or None


def _first(pattern: str, text: str) -> str | None:
    found = re.search(pattern, text, re.S)
    return found.group(1) if found else None


def parse_player_directory(page: str) -> list[PlayerProfile]:
    """Parse the ``/players`` page into profiles, best-ranked first.

    The page has featured cards (rank, country, photo) and a complete A-Z
    index (name and country). Unknown markup yields an empty list.
    """
    profiles: dict[str, PlayerProfile] = {}
    for slug, body in _CARD_RE.findall(page):
        name = _text(_first(r"<h2[^>]*>(.*?)</h2>", body))
        if not name:
            continue
        rank = as_int(_first(r"PDC\s*#\s*(\d+)", _text(body) or ""))
        profiles[slug] = PlayerProfile(
            name=name,
            country=_text(_first(r"<p[^>]*>(.*?)</p>", body)),
            photo=as_url(_first(r'<img[^>]*src="([^"]+)"', body)),
            rank=rank,
            slug=slug,
        )
    for slug, raw_name, raw_country in _INDEX_RE.findall(page):
        name = _text(raw_name)
        if not name or slug in profiles:
            continue
        profiles[slug] = PlayerProfile(name=name, country=_text(raw_country), slug=slug)
    return sorted(profiles.values(), key=lambda p: (p.rank is None, p.rank or 0, p.name.casefold()))


_EVENT_LINK_RE = re.compile(r'<a[^>]*href="/events/\d{4}/[a-z0-9-]+"[^>]*>(.*?)</a>', re.S)
_EVENT_NUMBER_RE = re.compile(r"\s*(?:\(\d{4}\)|\d+)$")


def parse_competitions(page: str) -> list[str]:
    """Parse the ``/events`` page into competition names, without editions.

    Each event card has its title in an ``<h2>`` (the ``<strong>`` is the
    date). Numbers of a series are dropped
    (``Players Championship 15`` -> ``Players Championship``), so a name
    matches every edition, like the competition filter does.
    """
    names: dict[str, str] = {}
    for body in _EVENT_LINK_RE.findall(page):
        title = _text(_first(r"<h2[^>]*>(.*?)</h2>", body))
        if not title:
            continue
        name = _EVENT_NUMBER_RE.sub("", title).strip()
        if name:
            names.setdefault(name.casefold(), name)
    return sorted(names.values(), key=str.casefold)


class DartScoresProvider(DartsDataProvider):
    """Client for the DartScores.co.uk JSON endpoints."""

    key = "dartscores"
    name = "DartScores.co.uk"
    attribution = "Data provided by DartScores.co.uk"

    def __init__(
        self,
        session: aiohttp.ClientSession,
        *,
        base_url: str = BASE_URL,
        timeout: float = REQUEST_TIMEOUT,
    ) -> None:
        """Initialise with a shared aiohttp session."""
        self._session = session
        self._base_url = base_url.rstrip("/")
        self._timeout = aiohttp.ClientTimeout(total=timeout)

    async def _request(
        self, path: str, params: Mapping[str, str] | None = None, *, html: bool = False
    ) -> Any:
        """GET a JSON (or HTML) document and map every failure to a typed error."""
        url = f"{self._base_url}{path}"
        try:
            async with self._session.get(
                url,
                params=params,
                timeout=self._timeout,
                headers={
                    "Accept": "text/html" if html else "application/json",
                    "User-Agent": USER_AGENT,
                },
                allow_redirects=False,
            ) as resp:
                retry_after = parse_retry_after(resp.headers.get("Retry-After"))
                if resp.status == 429:
                    raise ApiRateLimitError(
                        "rate limited by provider", http_status=429, retry_after=retry_after
                    )
                if resp.status in (401, 403):
                    raise ApiForbiddenError(
                        f"access refused ({resp.status})",
                        http_status=resp.status,
                        retry_after=retry_after,
                    )
                if resp.status == 404:
                    raise ApiNotFoundError(f"{path} not found")
                if resp.status >= 500:
                    raise ApiServerError(
                        f"provider error {resp.status}",
                        http_status=resp.status,
                        retry_after=retry_after,
                    )
                if resp.status != 200:
                    raise ApiHttpError(
                        f"unexpected HTTP status {resp.status}",
                        http_status=resp.status,
                        retry_after=retry_after,
                    )
                if html:
                    try:
                        return await resp.text()
                    except UnicodeDecodeError as err:
                        raise ApiResponseError(f"undecodable page {path}") from err
                try:
                    return await resp.json(content_type=None)
                except (ValueError, aiohttp.ContentTypeError) as err:
                    raise ApiResponseError(f"invalid JSON from {path}") from err
        except TimeoutError as err:
            raise ApiTimeoutError(f"timeout while requesting {path}") from err
        except aiohttp.ClientError as err:
            raise ApiConnectionError(f"cannot reach provider: {err}") from err
        except asyncio.CancelledError:
            raise

    async def async_get_snapshot(self) -> Snapshot:
        """Return the live snapshot."""
        return parse_snapshot(await self._request(LIVE_PATH))

    async def async_get_match_detail(self, match_id: str) -> MatchDetail:
        """Return visit-level detail of a match."""
        if not match_id.isdigit():
            raise ApiNotFoundError(f"invalid match id {match_id!r}")
        payload = await self._request(DETAIL_PATH, {"match": match_id})
        return parse_detail(payload, match_id)

    async def async_get_players(self) -> list[PlayerProfile]:
        """Return the player directory read from the public ``/players`` page."""
        page = await self._request(PLAYERS_PATH, html=True)
        players = parse_player_directory(page if isinstance(page, str) else "")
        if not players:
            raise ApiResponseError("no player found on the players page")
        return players

    async def async_get_competitions(self) -> list[str]:
        """Return the competitions of the ``/events`` and ``/past-tournaments`` pages."""
        names: dict[str, str] = {}
        error: PdcDartsError | None = None
        for path in (EVENTS_PATH, PAST_EVENTS_PATH):
            try:
                page = await self._request(path, html=True)
            except PdcDartsError as err:
                error = err
                continue
            for name in parse_competitions(page if isinstance(page, str) else ""):
                names.setdefault(name.casefold(), name)
        if not names:
            raise error or ApiResponseError("no competition found on the events pages")
        return sorted(names.values(), key=str.casefold)
