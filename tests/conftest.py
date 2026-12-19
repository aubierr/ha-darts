"""Shared fixtures."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from homeassistant.core import HomeAssistant
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.pdc_darts.api.dartscores import (
    BASE_URL,
    DETAIL_PATH,
    EVENTS_PATH,
    LIVE_PATH,
    PAST_EVENTS_PATH,
    PLAYERS_PATH,
)
from custom_components.pdc_darts.const import DEFAULT_OPTIONS, DOMAIN, NAME

FIXTURES = Path(__file__).parent / "fixtures"
LIVE_URL = f"{BASE_URL}{LIVE_PATH}"
DETAIL_URL = f"{BASE_URL}{DETAIL_PATH}"
PLAYERS_URL = f"{BASE_URL}{PLAYERS_PATH}"
EVENTS_URL = f"{BASE_URL}{EVENTS_PATH}"
PAST_EVENTS_URL = f"{BASE_URL}{PAST_EVENTS_PATH}"


def load_text(name: str) -> str:
    """Load a text fixture."""
    return (FIXTURES / name).read_text(encoding="utf-8")


def load_json(name: str) -> Any:
    """Load a JSON fixture."""
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations: None) -> None:
    """Enable custom integrations in every test."""


@pytest.fixture
def live_payload() -> dict[str, Any]:
    """Live feed with two simultaneous matches (sets + legs)."""
    return load_json("live_in_play.json")


@pytest.fixture
def schedule_payload() -> dict[str, Any]:
    """Live feed with only today's schedule (real response)."""
    return load_json("live_schedule.json")


@pytest.fixture
def mock_entry(hass: HomeAssistant) -> MockConfigEntry:
    """A config entry with default options."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title=NAME,
        unique_id=DOMAIN,
        data={},
        options={**DEFAULT_OPTIONS, "detailed_stats": False},
    )
    entry.add_to_hass(hass)
    return entry


@pytest.fixture
def mock_api(
    aioclient_mock: AiohttpClientMocker, live_payload: dict[str, Any]
) -> AiohttpClientMocker:
    """Mock both endpoints."""
    aioclient_mock.get(LIVE_URL, json=live_payload)
    aioclient_mock.get(DETAIL_URL, json=load_json("match_visits_sets.json"))
    aioclient_mock.get(PLAYERS_URL, text=load_text("players.html"))
    aioclient_mock.get(EVENTS_URL, text=load_text("events.html"))
    aioclient_mock.get(PAST_EVENTS_URL, status=503)  # one page down: the other is enough
    return aioclient_mock
