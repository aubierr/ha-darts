"""Tests for the config and options flows."""

from __future__ import annotations

from typing import Any

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.pdc_darts.const import DEFAULT_OPTIONS, DOMAIN

from .conftest import LIVE_URL


async def test_user_flow(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, live_payload: dict[str, Any]
) -> None:
    """The user picks competitions and favourites; defaults fill the rest."""
    aioclient_mock.get(LIVE_URL, json=live_payload)
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    assert "PDC World Darts Championship" in result["description_placeholders"]["competitions"]

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            "competitions": [" PDC World Darts Championship ", "pdc world darts championship"],
            "favorite_players": ["Luke Littler", " ", "Michael van Gerwen"],
            "only_favorites": False,
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "PDC Darts Live"
    options = result["options"]
    assert options["competitions"] == ["PDC World Darts Championship"]
    assert options["favorite_players"] == ["Luke Littler", "Michael van Gerwen"]
    assert options["scan_interval_live"] == DEFAULT_OPTIONS["scan_interval_live"]


@pytest.mark.parametrize(
    ("kwargs", "error"),
    [
        ({"status": 403}, "forbidden"),
        ({"status": 429}, "rate_limited"),
        ({"exc": TimeoutError()}, "cannot_connect"),
        ({"text": "oops"}, "invalid_response"),
    ],
)
async def test_user_flow_errors_then_retry(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    live_payload: dict[str, Any],
    kwargs: dict[str, Any],
    error: str,
) -> None:
    """Errors are shown, and submitting retries the provider."""
    aioclient_mock.get(LIVE_URL, **kwargs)
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": error}

    aioclient_mock.clear_requests()
    aioclient_mock.get(LIVE_URL, json=live_payload)
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] is None
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["options"]["competitions"] == []


async def test_single_instance(hass: HomeAssistant) -> None:
    """Only one entry is allowed."""
    MockConfigEntry(domain=DOMAIN, unique_id=DOMAIN).add_to_hass(hass)
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "single_instance_allowed"


async def test_options_flow_reloads(
    hass: HomeAssistant, mock_entry: MockConfigEntry, mock_api: AiohttpClientMocker
) -> None:
    """Changing options reloads the entry with the new values."""
    assert await hass.config_entries.async_setup(mock_entry.entry_id)
    await hass.async_block_till_done()

    result = await hass.config_entries.options.async_init(mock_entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    schema_keys = {str(key) for key in result["data_schema"].schema}
    assert {"competitions", "scan_interval_live", "show_photos", "max_results"} <= schema_keys

    new = {
        **DEFAULT_OPTIONS,
        "competitions": ["Players Championship"],
        "favorite_players": ["Peter Wright"],
        "scan_interval_live": 45,
        "show_photos": True,
        "max_results": 3,
    }
    result = await hass.config_entries.options.async_configure(result["flow_id"], new)
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert mock_entry.options["scan_interval_live"] == 45

    coordinator = mock_entry.runtime_data
    assert coordinator.competitions == ["Players Championship"]
    assert hass.states.get("sensor.pdc_darts_live_matches").state == "1"
    current = hass.states.get("sensor.pdc_darts_current_match")
    assert current.attributes["home"]["photo"] == "https://example.invalid/sneyd.webp"
