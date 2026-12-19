"""Tests for refresh scheduling, error handling and bus events."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import Event, HomeAssistant
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_capture_events
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.pdc_darts.const import (
    EVENT_180,
    EVENT_API_RESTORED,
    EVENT_API_UNAVAILABLE,
    EVENT_LEG_WON,
    EVENT_MATCH_ENDED,
    EVENT_MATCH_STARTED,
)
from custom_components.pdc_darts.coordinator import (
    MODE_IDLE,
    MODE_IMMINENT,
    MODE_LIVE,
    MODE_OFFSEASON,
    PdcDartsCoordinator,
)

from .conftest import LIVE_URL

FROZEN = "2026-12-18 21:40:30+00:00"


def _respond(mock: AiohttpClientMocker, **kwargs: Any) -> None:
    mock.clear_requests()
    mock.get(LIVE_URL, **kwargs)


async def _setup(hass: HomeAssistant, entry: MockConfigEntry) -> PdcDartsCoordinator:
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry.runtime_data


@pytest.mark.freeze_time(FROZEN)
async def test_live_interval(
    hass: HomeAssistant, mock_entry: MockConfigEntry, mock_api: AiohttpClientMocker
) -> None:
    """Live matches use the live interval."""
    coordinator = await _setup(hass, mock_entry)
    assert coordinator.health.mode == MODE_LIVE
    assert coordinator.update_interval == timedelta(seconds=30)


@pytest.mark.freeze_time("2026-12-19 04:50:00+00:00")
async def test_idle_wakes_before_next_match(
    hass: HomeAssistant,
    mock_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
    schedule_payload: dict[str, Any],
) -> None:
    """Idle mode, but never sleeping past the next start."""
    _respond(aioclient_mock, json=schedule_payload)
    coordinator = await _setup(hass, mock_entry)
    assert coordinator.health.mode == MODE_IDLE
    assert coordinator.update_interval == timedelta(minutes=5)


@pytest.mark.freeze_time("2026-12-19 12:30:00+00:00")
async def test_imminent_interval(
    hass: HomeAssistant,
    mock_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
    schedule_payload: dict[str, Any],
) -> None:
    """A match starting within 20 minutes uses the imminent interval."""
    _respond(aioclient_mock, json=schedule_payload)
    coordinator = await _setup(hass, mock_entry)
    assert coordinator.health.mode == MODE_IMMINENT
    assert coordinator.update_interval == timedelta(seconds=60)


async def test_offseason_interval(
    hass: HomeAssistant,
    mock_entry: MockConfigEntry,
    aioclient_mock: AiohttpClientMocker,
    schedule_payload: dict[str, Any],
) -> None:
    """Nothing today: off-season interval."""
    schedule_payload["today_schedule"] = []
    _respond(aioclient_mock, json=schedule_payload)
    coordinator = await _setup(hass, mock_entry)
    assert coordinator.health.mode == MODE_OFFSEASON
    assert coordinator.update_interval == timedelta(minutes=30)


@pytest.mark.freeze_time(FROZEN)
async def test_stale_then_unavailable_then_restored(
    hass: HomeAssistant,
    mock_entry: MockConfigEntry,
    mock_api: AiohttpClientMocker,
    live_payload: dict[str, Any],
    freezer: FrozenDateTimeFactory,
) -> None:
    """Errors keep data briefly, then entities go unavailable; events fire once."""
    coordinator = await _setup(hass, mock_entry)
    down = async_capture_events(hass, EVENT_API_UNAVAILABLE)
    up = async_capture_events(hass, EVENT_API_RESTORED)

    _respond(mock_api, status=500)
    await coordinator.async_refresh()
    await hass.async_block_till_done()
    # First error: last data is served, flagged stale; API not yet "down".
    assert hass.states.get("sensor.pdc_darts_live_matches").state == "2"
    assert hass.states.get("sensor.pdc_darts_current_match").attributes["stale"] is True
    assert hass.states.get("sensor.pdc_darts_api_status").state == "server_error"
    assert coordinator.update_interval == timedelta(seconds=60)
    assert down == []

    freezer.tick(timedelta(minutes=11))
    await coordinator.async_refresh()
    await hass.async_block_till_done()
    assert len(down) == 1
    assert down[0].data["status"] == "server_error"
    assert hass.states.get("binary_sensor.pdc_darts_api_available").state == "off"
    assert hass.states.get("sensor.pdc_darts_live_matches").state == "unavailable"
    # API entities stay available to explain the problem.
    assert hass.states.get("sensor.pdc_darts_api_status").state == "server_error"
    assert coordinator.update_interval == timedelta(seconds=120)

    await coordinator.async_refresh()
    assert len(down) == 1  # no duplicate

    _respond(mock_api, json=live_payload)
    await coordinator.async_refresh()
    await hass.async_block_till_done()
    assert len(up) == 1
    assert hass.states.get("binary_sensor.pdc_darts_api_available").state == "on"
    assert hass.states.get("sensor.pdc_darts_live_matches").state == "2"
    assert coordinator.update_interval == timedelta(seconds=30)


@pytest.mark.freeze_time(FROZEN)
async def test_retry_after_and_forbidden(
    hass: HomeAssistant, mock_entry: MockConfigEntry, mock_api: AiohttpClientMocker
) -> None:
    """Retry-After is honoured; 403 backs off for at least 30 minutes."""
    coordinator = await _setup(hass, mock_entry)
    _respond(mock_api, status=429, headers={"Retry-After": "600"})
    await coordinator.async_refresh()
    assert coordinator.update_interval == timedelta(seconds=600)
    assert coordinator.health.available is False
    assert hass.states.get("sensor.pdc_darts_api_status").state == "rate_limited"

    _respond(mock_api, status=403)
    await coordinator.async_refresh()
    assert coordinator.update_interval == timedelta(minutes=30)


@pytest.mark.freeze_time(FROZEN)
async def test_invalid_json_is_an_error(
    hass: HomeAssistant, mock_entry: MockConfigEntry, mock_api: AiohttpClientMocker
) -> None:
    """Invalid JSON is reported, not crashing."""
    coordinator = await _setup(hass, mock_entry)
    _respond(mock_api, text="not json")
    await coordinator.async_refresh()
    await hass.async_block_till_done()
    assert hass.states.get("sensor.pdc_darts_api_status").state == "invalid_response"


async def test_provider_delay_flag(
    hass: HomeAssistant, mock_entry: MockConfigEntry, mock_api: AiohttpClientMocker
) -> None:
    """Old provider data during a live match is reported as delayed."""
    # No freeze: the fixture timestamp is in the past.
    coordinator = await _setup(hass, mock_entry)
    assert coordinator.data.provider_delayed is True
    assert hass.states.get("sensor.pdc_darts_api_status").state == "delayed"


@pytest.mark.freeze_time(FROZEN)
async def test_match_events_on_bus(
    hass: HomeAssistant,
    mock_entry: MockConfigEntry,
    mock_api: AiohttpClientMocker,
    live_payload: dict[str, Any],
) -> None:
    """Score changes fire events once, including across a reload."""
    coordinator = await _setup(hass, mock_entry)
    events: list[Event] = []
    for event_type in (EVENT_LEG_WON, EVENT_180, EVENT_MATCH_ENDED, EVENT_MATCH_STARTED):
        events.extend(async_capture_events(hass, event_type))
    leg_events = async_capture_events(hass, EVENT_LEG_WON)
    ended = async_capture_events(hass, EVENT_MATCH_ENDED)
    oneeighty = async_capture_events(hass, EVENT_180)

    legs_match = live_payload["matches"][0]
    legs_match["home_score"] = 5
    legs_match["stats"]["away_180s"] = 4
    _respond(mock_api, json=live_payload)
    await coordinator.async_refresh()
    await hass.async_block_till_done()
    assert len(leg_events) == 1
    assert leg_events[0].data["player"] == "Carl Sneyd"
    assert len(oneeighty) == 1 and oneeighty[0].data["count"] == 4

    # Reload: no duplicate.
    assert await hass.config_entries.async_reload(mock_entry.entry_id)
    await hass.async_block_till_done()
    assert len(leg_events) == 1

    # The match finishes (moves to results).
    legs_match["home_score"] = 6
    legs_match["status"] = 1
    live_payload["today_results"].append(live_payload["matches"].pop(0))
    _respond(mock_api, json=live_payload)
    await mock_entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert len(ended) == 1
    assert ended[0].data["winner"] == "Carl Sneyd"
    assert hass.states.get("sensor.pdc_darts_live_matches").state == "1"


@pytest.mark.freeze_time(FROZEN)
async def test_events_disabled(
    hass: HomeAssistant, mock_api: AiohttpClientMocker, live_payload: dict[str, Any]
) -> None:
    """No event is fired when the option is off."""
    entry = MockConfigEntry(
        domain="pdc_darts",
        unique_id="pdc_darts",
        options={"fire_events": False, "detailed_stats": False},
    )
    entry.add_to_hass(hass)
    coordinator = await _setup(hass, entry)
    captured = async_capture_events(hass, EVENT_LEG_WON)
    live_payload["matches"][0]["home_score"] = 5
    _respond(mock_api, json=live_payload)
    await coordinator.async_refresh()
    await hass.async_block_till_done()
    assert captured == []
