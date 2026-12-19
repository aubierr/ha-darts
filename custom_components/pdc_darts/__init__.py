"""The PDC Darts Live integration."""

from __future__ import annotations

import logging
from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.storage import Store
from homeassistant.helpers.typing import ConfigType

from .api import DartScoresProvider
from .const import CARD_FILENAME, CARD_URL_BASE, DOMAIN, STORAGE_KEY, STORAGE_VERSION, VERSION
from .coordinator import PdcDartsCoordinator
from .players import async_remove_directories

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.BINARY_SENSOR, Platform.CALENDAR, Platform.SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

type PdcDartsConfigEntry = ConfigEntry[PdcDartsCoordinator]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the bundled Lovelace card (no YAML needed)."""
    await _async_register_card(hass)
    return True


async def _async_register_card(hass: HomeAssistant) -> None:
    """Expose and auto-load pdc-darts-card.js if it is bundled."""
    card = Path(__file__).parent / "frontend" / CARD_FILENAME
    if not await hass.async_add_executor_job(card.is_file):
        _LOGGER.debug("Bundled card not found at %s; skipping registration", card)
        return
    if "http" not in hass.config.components:
        return
    await hass.http.async_register_static_paths(
        [StaticPathConfig(CARD_URL_BASE, str(card.parent), cache_headers=True)]
    )
    add_extra_js_url(hass, f"{CARD_URL_BASE}/{CARD_FILENAME}?v={VERSION}")


async def async_setup_entry(hass: HomeAssistant, entry: PdcDartsConfigEntry) -> bool:
    """Set up PDC Darts Live from a config entry."""
    provider = DartScoresProvider(async_get_clientsession(hass))
    coordinator = PdcDartsCoordinator(hass, entry, provider)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: PdcDartsConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Delete persisted event baselines and the cached directories."""
    await Store(hass, STORAGE_VERSION, f"{STORAGE_KEY}.{entry.entry_id}").async_remove()
    await async_remove_directories(hass)
