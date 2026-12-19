"""Tests for the config and options flows."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.pdc_darts.config_flow import DONE_OPTION, REMOVE_PREFIX, SEARCH_OPTION
from custom_components.pdc_darts.const import DEFAULT_OPTIONS, DOMAIN

from .conftest import EVENTS_URL, LIVE_URL, PAST_EVENTS_URL, PLAYERS_URL, load_text


async def test_user_flow(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, live_payload: dict[str, Any]
) -> None:
    """The user picks competitions and favourites; defaults fill the rest."""
    aioclient_mock.get(LIVE_URL, json=live_payload)
    aioclient_mock.get(PLAYERS_URL, text=load_text("players.html"))
    aioclient_mock.get(EVENTS_URL, text=load_text("events.html"))
    aioclient_mock.get(PAST_EVENTS_URL, text=load_text("events.html"))
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    assert "PDC World Darts Championship" in result["description_placeholders"]["competitions"]
    favorites = _selector(result, "favorite_players").config["options"]
    labels = {o["value"]: o["label"] for o in favorites}
    assert labels["Luke Littler"] == "Luke Littler (England)"  # from the directory
    assert labels["Carl Sneyd"] == "Carl Sneyd (England)"
    competitions = _selector(result, "competitions").config["options"]
    assert "Players Championship" in competitions  # from the events pages
    assert "Women's World Matchplay" in competitions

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
    aioclient_mock.get(PLAYERS_URL, status=500)  # directories optional
    aioclient_mock.get(EVENTS_URL, status=500)
    aioclient_mock.get(PAST_EVENTS_URL, exc=TimeoutError())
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


def _selector(result: Any, key: str) -> Any:
    for marker, value in result["data_schema"].schema.items():
        if str(marker) == key:
            return value
    raise KeyError(key)


async def _open_options(hass: HomeAssistant, entry: MockConfigEntry) -> Any:
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.MENU
    assert result["menu_options"] == ["add_favorite", "settings", "save"]
    return result


async def test_options_flow_reloads(
    hass: HomeAssistant, mock_entry: MockConfigEntry, mock_api: AiohttpClientMocker
) -> None:
    """Changing options reloads the entry with the new values."""
    result = await _open_options(hass, mock_entry)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "settings"}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "settings"
    schema_keys = {str(key) for key in result["data_schema"].schema}
    assert {"competitions", "scan_interval_live", "show_photos", "max_results"} <= schema_keys
    competitions = _selector(result, "competitions").config["options"]
    assert {"Players Championship", "German Darts Championship"} <= set(competitions)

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


async def test_options_photo_grid(
    hass: HomeAssistant, mock_entry: MockConfigEntry, mock_api: AiohttpClientMocker
) -> None:
    """Several favourites are picked in a row in the photo grid, then saved."""
    result = await _open_options(hass, mock_entry)
    flow_id = result["flow_id"]
    result = await hass.config_entries.options.async_configure(
        flow_id, {"next_step_id": "add_favorite"}
    )
    assert result["step_id"] == "add_favorite"
    grid = _selector(result, "player")
    assert grid.config["mode"] == "box"
    assert grid.serialize()["selector"]["select"]["mode"] == "box"
    options = grid.config["options"]
    # Save and search tiles first, then players with a photo, best ranked first.
    assert [o["value"] for o in options[:5]] == [
        DONE_OPTION,
        SEARCH_OPTION,
        "Luke Littler",
        "Michael van Gerwen",
        "Peter Wright",
    ]
    assert options[2]["image"] == "https://example.invalid/littler.webp"
    assert options[2]["description"] == "England · PDC #1"
    assert "image" not in options[4]
    # Players seen in today's matches complete the directory.
    assert "Jose Marques" in {o["value"] for o in options}

    # The grid comes back after each pick, without the players already chosen.
    result = await hass.config_entries.options.async_configure(
        flow_id, {"player": "Michael van Gerwen"}
    )
    assert result["step_id"] == "add_favorite"
    assert result["description_placeholders"]["favorites"] == "Michael van Gerwen"
    values = {o["value"] for o in _selector(result, "player").config["options"]}
    assert "Michael van Gerwen" not in values
    result = await hass.config_entries.options.async_configure(flow_id, {"player": "Luke Littler"})
    assert result["description_placeholders"]["favorites"] == "Michael van Gerwen, Luke Littler"
    # Chosen favourites come first, with their photo, and can be removed.
    options = _selector(result, "player").config["options"]
    assert options[2] == {
        "value": f"{REMOVE_PREFIX}Michael van Gerwen",
        "label": "★ Michael van Gerwen",
        "description": "Choose to remove",
        "image": "https://example.invalid/mvg.webp",
    }
    assert options[3]["value"] == f"{REMOVE_PREFIX}Luke Littler"
    result = await hass.config_entries.options.async_configure(
        flow_id, {"player": f"{REMOVE_PREFIX}Luke Littler"}
    )
    assert result["description_placeholders"]["favorites"] == "Michael van Gerwen"
    values = [o["value"] for o in _selector(result, "player").config["options"]]
    assert "Luke Littler" in values  # back among the players to add
    result = await hass.config_entries.options.async_configure(flow_id, {"player": "Luke Littler"})

    result = await hass.config_entries.options.async_configure(flow_id, {"player": DONE_OPTION})
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert mock_entry.options["favorite_players"] == ["Michael van Gerwen", "Luke Littler"]
    assert mock_entry.options["scan_interval_live"] == DEFAULT_OPTIONS["scan_interval_live"]


async def test_options_search(
    hass: HomeAssistant, mock_entry: MockConfigEntry, mock_api: AiohttpClientMocker
) -> None:
    """The search narrows the grid by name or country."""
    result = await _open_options(hass, mock_entry)
    flow_id = result["flow_id"]
    await hass.config_entries.options.async_configure(flow_id, {"next_step_id": "add_favorite"})
    result = await hass.config_entries.options.async_configure(flow_id, {"player": SEARCH_OPTION})
    assert result["step_id"] == "search"

    result = await hass.config_entries.options.async_configure(flow_id, {"query": "zzz"})
    assert result["errors"] == {"query": "no_match"}

    result = await hass.config_entries.options.async_configure(flow_id, {"query": "scotland"})
    assert result["step_id"] == "add_favorite"
    assert result["description_placeholders"]["query"] == "scotland"
    values = [o["value"] for o in _selector(result, "player").config["options"]]
    assert values == [DONE_OPTION, SEARCH_OPTION, "Peter Wright"]

    # Once every match is picked, the grid goes back to the best ranked.
    result = await hass.config_entries.options.async_configure(flow_id, {"player": "Peter Wright"})
    assert result["description_placeholders"]["query"] == "-"
    values = [o["value"] for o in _selector(result, "player").config["options"]]
    assert values[2:4] == [f"{REMOVE_PREFIX}Peter Wright", "Luke Littler"]


async def test_player_directory_cached(
    hass: HomeAssistant, mock_entry: MockConfigEntry, mock_api: AiohttpClientMocker, freezer: Any
) -> None:
    """The directory page is fetched at most once a day; failures keep the copy."""

    def page_calls() -> int:
        return sum(1 for call in mock_api.mock_calls if str(call[1]) == PLAYERS_URL)

    result = await _open_options(hass, mock_entry)
    await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "add_favorite"}
    )
    assert page_calls() == 1

    result = await hass.config_entries.options.async_init(mock_entry.entry_id)
    await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "add_favorite"}
    )
    assert page_calls() == 1  # cached

    freezer.tick(timedelta(hours=25))
    mock_api.clear_requests()
    mock_api.get(PLAYERS_URL, status=503)
    result = await hass.config_entries.options.async_init(mock_entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "add_favorite"}
    )
    assert page_calls() == 1  # retried once, failed
    values = {o["value"] for o in _selector(result, "player").config["options"]}
    assert "Luke Littler" in values  # saved copy still used

    await hass.config_entries.async_remove(mock_entry.entry_id)
    await hass.async_block_till_done()


async def test_player_directory_restored(
    hass: HomeAssistant,
    mock_entry: MockConfigEntry,
    mock_api: AiohttpClientMocker,
    hass_storage: dict[str, Any],
) -> None:
    """After a restart, a recent saved directory is used without a request."""
    hass_storage["pdc_darts.players"] = {
        "version": 1,
        "key": "pdc_darts.players",
        "data": {
            "fetched_at": dt_util.utcnow().isoformat(),
            "players": [{"name": "Stored Player", "country": "Wales", "rank": 3}, {"name": ""}],
        },
    }
    result = await _open_options(hass, mock_entry)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "add_favorite"}
    )
    values = [o["value"] for o in _selector(result, "player").config["options"]]
    assert values[2] == "Stored Player"
    assert not any(str(call[1]) == PLAYERS_URL for call in mock_api.mock_calls)
