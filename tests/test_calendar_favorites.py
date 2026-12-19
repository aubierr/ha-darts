"""Calendar, favourite flags and directory photos."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.pdc_darts.api.dartscores import parse_snapshot
from custom_components.pdc_darts.calendar import estimated_duration
from custom_components.pdc_darts.const import DEFAULT_OPTIONS, DOMAIN
from custom_components.pdc_darts.events import match_event_data

FROZEN = "2026-12-18 21:40:30+00:00"


def _entry(hass: HomeAssistant, **options: Any) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id=DOMAIN,
        options={**DEFAULT_OPTIONS, "detailed_stats": False, **options},
    )
    entry.add_to_hass(hass)
    return entry


@pytest.mark.freeze_time(FROZEN)
async def test_calendar(hass: HomeAssistant, mock_api: AiohttpClientMocker) -> None:
    """Today's matches are calendar events; the live one is the current event."""
    entry = _entry(hass, favorite_players=["Peter Wright"])
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    state = hass.states.get("calendar.pdc_darts_matches")
    assert state.state == "on"  # a match is live now
    assert state.attributes["message"] == "★ Carl Sneyd vs Peter Wright"
    assert "LIVE" in state.attributes["description"]

    response = await hass.services.async_call(
        "calendar",
        "get_events",
        {
            "entity_id": "calendar.pdc_darts_matches",
            "start_date_time": "2026-12-18T00:00:00+00:00",
            "end_date_time": "2026-12-19T00:00:00+00:00",
        },
        blocking=True,
        return_response=True,
    )
    events = response["calendar.pdc_darts_matches"]["events"]
    assert [e["summary"] for e in events] == [
        "Dave Chisnall vs Lisa Ashton",
        "Mike De Decker vs Nitin Kumar",
        "Ricardo Pietreczko vs Daniel Klose",
        "★ Carl Sneyd vs Peter Wright",
        "Michael van Gerwen vs Jose Marques",
    ]
    finished = events[0]
    assert "3-1 (Dave Chisnall)" in finished["description"]
    assert "estimated end" in finished["description"]


def test_estimated_duration(live_payload: dict[str, Any]) -> None:
    """Sets and legs formats get a duration from their length."""
    snap = parse_snapshot(live_payload)
    legs, sets = snap.live
    assert estimated_duration(sets).total_seconds() == 75 * 60  # first to 3 sets
    assert estimated_duration(legs).total_seconds() == 36 * 60  # first to 6 legs


def test_event_payload_favorite(live_payload: dict[str, Any]) -> None:
    """Events say whether a favourite plays."""
    match = parse_snapshot(live_payload).live[0]
    assert match_event_data(match, {"peter wright"})["favorite"] is True
    assert match_event_data(match, {"nobody"})["favorite"] is False
    assert match_event_data(match)["favorite"] is False


@pytest.mark.freeze_time(FROZEN)
async def test_favorite_flags_and_directory_photos(
    hass: HomeAssistant, mock_api: AiohttpClientMocker, hass_storage: dict[str, Any]
) -> None:
    """Players carry a favourite flag; missing photos come from the saved directory."""
    hass_storage["pdc_darts.players"] = {
        "version": 1,
        "key": "pdc_darts.players",
        "data": {
            "fetched_at": dt_util.utcnow().isoformat(),
            "items": [
                {"name": "Peter Wright", "photo": "https://example.invalid/wright.webp"},
                {"name": "Carl Sneyd", "photo": "https://example.invalid/other.webp"},
            ],
        },
    }
    entry = _entry(hass, favorite_players=["Peter Wright"], show_photos=True)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    match = hass.states.get("sensor.pdc_darts_live_matches").attributes["matches"][0]
    assert match["away"]["name"] == "Peter Wright"
    assert match["away"]["favorite"] is True
    assert match["home"]["favorite"] is False
    # The feed's own photo wins; the directory only fills the gap.
    assert match["home"]["photo"] == "https://example.invalid/sneyd.webp"
    assert match["away"]["photo"] == "https://example.invalid/wright.webp"
