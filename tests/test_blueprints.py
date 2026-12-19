"""The shipped blueprints are valid and behave as documented."""

from __future__ import annotations

import asyncio
from datetime import timedelta
from pathlib import Path
import shutil
from typing import Any

from freezegun.api import FrozenDateTimeFactory
from homeassistant.components.automation.config import AUTOMATION_BLUEPRINT_SCHEMA
from homeassistant.components.blueprint import models
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers.template import Template
from homeassistant.setup import async_setup_component
from homeassistant.util.yaml import load_yaml_dict
import pytest
from pytest_homeassistant_custom_component.common import async_fire_time_changed, async_mock_service

BLUEPRINTS = Path(__file__).parent.parent / "blueprints" / "automation" / "pdc_darts"


@pytest.mark.parametrize("name", ["notifications.yaml", "event_actions.yaml"])
def test_blueprint_schema(name: str) -> None:
    """Each blueprint passes Home Assistant's blueprint validation."""
    blueprint = _blueprint(name)
    assert blueprint.validate() is None
    assert blueprint.metadata["source_url"].endswith(name)


def _blueprint(name: str) -> models.Blueprint:
    return models.Blueprint(
        load_yaml_dict(BLUEPRINTS / name),
        expected_domain="automation",
        schema=AUTOMATION_BLUEPRINT_SCHEMA,
    )


def _install(hass: HomeAssistant, name: str) -> str:
    target = Path(hass.config.path("blueprints", "automation", "pdc_darts"))
    target.mkdir(parents=True, exist_ok=True)
    shutil.copy(BLUEPRINTS / name, target / name)
    return f"pdc_darts/{name}"


async def _setup(hass: HomeAssistant, path: str, inputs: dict[str, Any]) -> None:
    assert await async_setup_component(
        hass, "automation", {"automation": {"use_blueprint": {"path": path, "input": inputs}}}
    )
    await hass.async_block_till_done()


def _event(**data: Any) -> dict[str, Any]:
    return {
        "match_id": "1",
        "competition": "PDC World Darts Championship",
        "round": "Last 64",
        "format": "sets",
        "home": "Luke Littler",
        "away": "Peter Wright",
        "home_sets": 1,
        "away_sets": 0,
        "home_legs": 0,
        "away_legs": 0,
        "home_score": 1,
        "away_score": 0,
        "favorite": True,
        **data,
    }


async def test_event_actions_blueprint(hass: HomeAssistant, tmp_path: Path) -> None:
    """Actions run for the chosen events, filtered on favourites."""
    hass.config.config_dir = str(tmp_path)
    calls: list[ServiceCall] = async_mock_service(hass, "test", "darts")
    path = _install(hass, "event_actions.yaml")
    await _setup(
        hass,
        path,
        {
            "events": ["pdc_darts_180", "pdc_darts_set_won"],
            "favorites_only": True,
            "favorite_side_only": True,
            "actions": [
                {"action": "test.darts", "data": {"player": "{{ trigger.event.data.player }}"}}
            ],
        },
    )

    hass.bus.async_fire(
        "pdc_darts_180", _event(side="home", player="Luke Littler", count=1, player_favorite=True)
    )
    hass.bus.async_fire(
        "pdc_darts_180", _event(side="away", player="Peter Wright", count=1, player_favorite=False)
    )
    hass.bus.async_fire(
        "pdc_darts_180", _event(side="home", player="X", favorite=False, player_favorite=False)
    )
    hass.bus.async_fire(
        "pdc_darts_leg_won", _event(side="home", player="Luke Littler", player_favorite=True)
    )
    await hass.async_block_till_done()
    assert [c.data["player"] for c in calls] == ["Luke Littler"]


async def test_event_actions_tv_delay(
    hass: HomeAssistant, tmp_path: Path, freezer: FrozenDateTimeFactory
) -> None:
    """Actions wait for the TV delay; queued events do not add their delays up."""
    hass.config.config_dir = str(tmp_path)
    calls: list[ServiceCall] = async_mock_service(hass, "test", "darts")
    path = _install(hass, "event_actions.yaml")
    await _setup(
        hass,
        path,
        {
            "events": ["pdc_darts_180"],
            "tv_delay": 10,
            "actions": [
                {"action": "test.darts", "data": {"count": "{{ trigger.event.data.count }}"}}
            ],
        },
    )

    # async_block_till_done() would wait for the delayed runs: let the loop
    # spin instead while they are waiting.
    hass.bus.async_fire("pdc_darts_180", _event(side="home", player="A", count=1))
    hass.bus.async_fire("pdc_darts_180", _event(side="home", player="A", count=2))
    for _ in range(10):
        await asyncio.sleep(0)
    assert calls == []

    freezer.tick(timedelta(seconds=5))
    async_fire_time_changed(hass)
    for _ in range(10):
        await asyncio.sleep(0)
    assert calls == []

    # Both fire together: the queued run already waited 10 s, it does not wait again.
    freezer.tick(timedelta(seconds=6))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert [c.data["count"] for c in calls] == [1, 2]


@pytest.mark.parametrize(
    ("trigger_id", "data", "lang", "expected"),
    [
        ("started", {}, "en", "Luke Littler vs Peter Wright has started (Last 64)"),
        ("started", {}, "fr", "Luke Littler vs Peter Wright a commencé (Last 64)"),
        (
            "set",
            {"player": "Luke Littler"},
            "fr",
            "Set pour Luke Littler : Luke Littler 1-0 Peter Wright",
        ),
        (
            "180",
            {"player": "Peter Wright", "count": 2},
            "en",
            "180 ! Peter Wright (2 in the match)",
        ),
        (
            "ended",
            {"winner": "Luke Littler"},
            "en",
            "Luke Littler 1-0 Peter Wright · winner: Luke Littler",
        ),
        (
            "favorite_won",
            {"player": "Luke Littler", "loser": "Peter Wright"},
            "fr",
            "🏆 Luke Littler a gagné 1-0 contre Peter Wright",
        ),
        ("api_down", {}, "fr", "Fournisseur de données indisponible"),
        ("api_up", {}, "en", "Data provider back"),
    ],
)
async def test_notifications_blueprint(
    hass: HomeAssistant, trigger_id: str, data: dict[str, Any], lang: str, expected: str
) -> None:
    """The notification texts render for every trigger, in both languages."""
    blueprint = _blueprint("notifications.yaml")
    inputs = {"notify_device": "abc", "language": lang, "notify_api": True}
    config = models.BlueprintInputs(
        blueprint, {"use_blueprint": {"path": "pdc_darts/notifications.yaml", "input": inputs}}
    )
    config.validate()
    substituted = config.async_substitute()
    assert substituted["actions"][-1]["device_id"] == "abc"

    variables: dict[str, Any] = {"trigger": {"id": trigger_id, "event": {"data": _event(**data)}}}
    for key, value in substituted["variables"].items():
        variables[key] = (
            Template(value, hass).async_render(variables) if isinstance(value, str) else value
        )
    assert " ".join(str(variables["message"]).split()) == expected
    # "Set won" is off by default; everything else passes the conditions.
    passes = all(
        Template(c["value_template"], hass).async_render(variables) is True
        for c in substituted["conditions"]
    )
    assert passes is (trigger_id != "set")
