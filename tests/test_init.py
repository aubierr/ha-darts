"""Tests for setup, entities, reload and unload."""

from __future__ import annotations

from typing import Any

from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from .conftest import DETAIL_URL, LIVE_URL, load_json

FROZEN = "2026-12-18 21:40:30+00:00"

EXPECTED = [
    "sensor.pdc_darts_live_matches",
    "sensor.pdc_darts_current_match",
    "sensor.pdc_darts_current_tournament",
    "sensor.pdc_darts_sets",
    "sensor.pdc_darts_legs",
    "sensor.pdc_darts_next_match",
    "sensor.pdc_darts_last_result",
    "sensor.pdc_darts_today_schedule",
    "sensor.pdc_darts_today_results",
    "sensor.pdc_darts_last_update",
    "sensor.pdc_darts_api_status",
    "binary_sensor.pdc_darts_live",
    "binary_sensor.pdc_darts_api_available",
    "calendar.pdc_darts_matches",
]


async def _setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


@pytest.mark.freeze_time(FROZEN)
async def test_entities_and_states(
    hass: HomeAssistant,
    mock_entry: MockConfigEntry,
    mock_api: AiohttpClientMocker,
    entity_registry: er.EntityRegistry,
) -> None:
    """Every entity exists with a stable id and the expected state."""
    await _setup(hass, mock_entry)
    assert mock_entry.state is ConfigEntryState.LOADED

    for entity_id in EXPECTED:
        assert hass.states.get(entity_id) is not None, entity_id
        reg = entity_registry.async_get(entity_id)
        assert reg is not None and reg.unique_id.startswith(mock_entry.entry_id)

    assert hass.states.get("sensor.pdc_darts_live_matches").state == "2"
    assert hass.states.get("binary_sensor.pdc_darts_live").state == "on"
    assert hass.states.get("binary_sensor.pdc_darts_api_available").state == "on"
    assert hass.states.get("sensor.pdc_darts_api_status").state == "ok"

    # The earliest live match is first (no favourites set).
    current = hass.states.get("sensor.pdc_darts_current_match")
    assert current.state == "Carl Sneyd vs Peter Wright"
    assert current.attributes["format"] == "legs"
    assert current.attributes["home_legs"] == 4
    assert current.attributes["other_live_matches"] == 1
    # Photos are not exposed by default.
    assert "photo" not in current.attributes["home"]
    # Unknown statistics stay unknown.
    assert current.attributes["stats"]["away"]["average"] is None

    # Legs format: no sets.
    assert hass.states.get("sensor.pdc_darts_sets").state == "unknown"
    assert hass.states.get("sensor.pdc_darts_legs").state == "4-3"
    assert hass.states.get("sensor.pdc_darts_current_tournament").state == "Players Championship 34"

    live = hass.states.get("sensor.pdc_darts_live_matches")
    assert [m["id"] for m in live.attributes["matches"]] == ["104001", "104673"]

    assert hass.states.get("sensor.pdc_darts_today_schedule").state == "2"
    assert hass.states.get("sensor.pdc_darts_today_results").state == "1"
    assert hass.states.get("sensor.pdc_darts_last_result").state == "Dave Chisnall 3-1 Lisa Ashton"
    assert hass.states.get("sensor.pdc_darts_next_match").state == "2026-12-18T19:10:00+00:00"
    assert hass.states.get("sensor.pdc_darts_last_update").state == "2026-12-18T21:40:00+00:00"


@pytest.mark.freeze_time(FROZEN)
async def test_favourite_first_and_sets(hass: HomeAssistant, mock_api: AiohttpClientMocker) -> None:
    """A favourite's match becomes the current match."""
    entry = MockConfigEntry(
        domain="pdc_darts",
        unique_id="pdc_darts",
        options={"favorite_players": ["Michael van Gerwen"], "detailed_stats": True},
    )
    entry.add_to_hass(hass)
    await _setup(hass, entry)
    current = hass.states.get("sensor.pdc_darts_current_match")
    assert current.state == "Michael van Gerwen vs Jose Marques"
    assert hass.states.get("sensor.pdc_darts_sets").state == "0-0"
    assert hass.states.get("sensor.pdc_darts_legs").state == "2-2"
    sets = hass.states.get("sensor.pdc_darts_sets")
    assert sets.attributes["set_board"][0] == {"set": 1, "home": 2, "away": 2, "complete": False}
    # The mocked detail endpoint always answers match 104673: it must not be
    # attached to the other live match.
    live = hass.states.get("sensor.pdc_darts_live_matches").attributes["matches"]
    legs_match = next(m for m in live if m["id"] == "104001")
    assert legs_match["stats"]["away"]["average"] is None
    assert "next_thrower_estimate" not in legs_match
    # Detail endpoint used for the visit history.
    assert "visits" in current.attributes
    assert any(str(call[1]).startswith(DETAIL_URL) for call in mock_api.mock_calls)


@pytest.mark.freeze_time(FROZEN)
async def test_competition_filter(hass: HomeAssistant, mock_api: AiohttpClientMocker) -> None:
    """Only the selected competitions are tracked (substring match)."""
    entry = MockConfigEntry(
        domain="pdc_darts",
        unique_id="pdc_darts",
        options={"competitions": ["world darts championship"], "detailed_stats": False},
    )
    entry.add_to_hass(hass)
    await _setup(hass, entry)
    live = hass.states.get("sensor.pdc_darts_live_matches")
    assert live.state == "1"
    assert live.attributes["untracked_live"] == 1


async def test_no_live_match(
    hass: HomeAssistant,
    mock_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
    schedule_payload: dict[str, Any],
) -> None:
    """No live match is not an API problem."""
    aioclient_mock.get(LIVE_URL, json=schedule_payload)
    await _setup(hass, mock_entry)
    assert hass.states.get("binary_sensor.pdc_darts_live").state == "off"
    assert hass.states.get("binary_sensor.pdc_darts_api_available").state == "on"
    assert hass.states.get("sensor.pdc_darts_current_match").state == "unknown"
    assert hass.states.get("sensor.pdc_darts_today_schedule").state == "8"


async def test_setup_retry_when_api_down(
    hass: HomeAssistant, mock_entry: MockConfigEntry, aioclient_mock: AiohttpClientMocker
) -> None:
    """The entry is retried later when the provider is down at startup."""
    aioclient_mock.get(LIVE_URL, status=503)
    await hass.config_entries.async_setup(mock_entry.entry_id)
    await hass.async_block_till_done()
    assert mock_entry.state is ConfigEntryState.SETUP_RETRY


@pytest.mark.freeze_time(FROZEN)
async def test_unload_and_reload(
    hass: HomeAssistant,
    mock_entry: MockConfigEntry,
    mock_api: AiohttpClientMocker,
    freezer: FrozenDateTimeFactory,
) -> None:
    """The entry unloads and reloads cleanly."""
    await _setup(hass, mock_entry)
    assert await hass.config_entries.async_reload(mock_entry.entry_id)
    await hass.async_block_till_done()
    assert mock_entry.state is ConfigEntryState.LOADED
    assert hass.states.get("sensor.pdc_darts_live_matches").state == "2"
    assert await hass.config_entries.async_unload(mock_entry.entry_id)
    await hass.async_block_till_done()
    assert mock_entry.state is ConfigEntryState.NOT_LOADED


async def test_remove_entry_deletes_storage(
    hass: HomeAssistant,
    mock_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
    schedule_payload: dict[str, Any],
    hass_storage: dict[str, Any],
) -> None:
    """Removing the entry removes its persisted baselines."""
    aioclient_mock.get(LIVE_URL, json=schedule_payload)
    await _setup(hass, mock_entry)
    await hass.config_entries.async_unload(mock_entry.entry_id)
    key = f"pdc_darts.state.{mock_entry.entry_id}"
    assert key in hass_storage
    await hass.config_entries.async_remove(mock_entry.entry_id)
    await hass.async_block_till_done()
    assert key not in hass_storage


def test_fixture_detail_matches_live() -> None:
    """Sanity check of the fixtures used above."""
    assert load_json("match_visits_sets.json")["match"]["id"] == 104673
