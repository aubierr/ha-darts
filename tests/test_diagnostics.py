"""Tests for diagnostics."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.pdc_darts.diagnostics import async_get_config_entry_diagnostics


@pytest.mark.freeze_time("2026-12-18 21:40:30+00:00")
async def test_diagnostics(hass: HomeAssistant, mock_api: AiohttpClientMocker) -> None:
    """Diagnostics are JSON friendly and redact favourites."""
    entry = MockConfigEntry(
        domain="pdc_darts",
        unique_id="pdc_darts",
        options={"favorite_players": ["Michael van Gerwen"], "detailed_stats": True},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    diag = await async_get_config_entry_diagnostics(hass, entry)
    assert diag["options"]["favorite_players"] == "**REDACTED**"
    assert diag["favorites_count"] == 1
    assert diag["health"]["status"] == "ok"
    assert diag["counts"]["provider_live"] == 2
    assert "104673" in diag["details"]
    assert diag["snapshot"]["timezone"] == "Europe/London"
