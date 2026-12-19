"""Config and options flow for PDC Darts Live (UI only, no YAML)."""

from __future__ import annotations

import logging
from typing import Any

try:  # Home Assistant 2026.10+ validates schemas with probatio.
    import probatio as vol
except ImportError:  # pragma: no cover - older Home Assistant releases
    import voluptuous as vol  # type: ignore[no-redef]

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    BooleanSelector,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .api import DartScoresProvider
from .const import (
    CONF_COMPETITIONS,
    CONF_DETAILED_STATS,
    CONF_FAVORITE_PLAYERS,
    CONF_FIRE_EVENTS,
    CONF_MAX_RESULTS,
    CONF_MAX_SCHEDULE,
    CONF_ONLY_FAVORITES,
    CONF_SCAN_INTERVAL_IDLE,
    CONF_SCAN_INTERVAL_IMMINENT,
    CONF_SCAN_INTERVAL_LIVE,
    CONF_SCAN_INTERVAL_OFFSEASON,
    CONF_SHOW_PHOTOS,
    DEFAULT_OPTIONS,
    DOMAIN,
    MAX_LIST_SIZE,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
    NAME,
)
from .exceptions import ApiConnectionError, ApiForbiddenError, ApiRateLimitError, PdcDartsError
from .models import Snapshot

_LOGGER = logging.getLogger(__name__)


def _multi_select(options: list[str]) -> SelectSelector:
    return SelectSelector(
        SelectSelectorConfig(
            options=sorted(set(options), key=str.casefold),
            multiple=True,
            custom_value=True,
            sort=True,
            mode=SelectSelectorMode.DROPDOWN,
        )
    )


def _seconds(minimum: int = MIN_SCAN_INTERVAL) -> NumberSelector:
    return NumberSelector(
        NumberSelectorConfig(
            min=minimum,
            max=MAX_SCAN_INTERVAL,
            step=1,
            mode=NumberSelectorMode.BOX,
            unit_of_measurement="s",
        )
    )


def _count() -> NumberSelector:
    return NumberSelector(
        NumberSelectorConfig(min=0, max=MAX_LIST_SIZE, step=1, mode=NumberSelectorMode.BOX)
    )


def _clean_list(value: Any) -> list[str]:
    """Normalise a list of names (trim, drop blanks and duplicates)."""
    if isinstance(value, str):
        value = value.split(",")
    result: list[str] = []
    seen: set[str] = set()
    for item in value or []:
        if not isinstance(item, str):
            continue
        name = item.strip()
        if name and name.casefold() not in seen:
            seen.add(name.casefold())
            result.append(name)
    return result


def _filters_schema(
    defaults: dict[str, Any], competitions: list[str], players: list[str]
) -> dict[vol.Marker, Any]:
    return {
        vol.Optional(CONF_COMPETITIONS, default=defaults[CONF_COMPETITIONS]): _multi_select(
            [*competitions, *defaults[CONF_COMPETITIONS]]
        ),
        vol.Optional(CONF_FAVORITE_PLAYERS, default=defaults[CONF_FAVORITE_PLAYERS]): _multi_select(
            [*players, *defaults[CONF_FAVORITE_PLAYERS]]
        ),
        vol.Optional(CONF_ONLY_FAVORITES, default=defaults[CONF_ONLY_FAVORITES]): BooleanSelector(),
    }


def _options_schema(
    defaults: dict[str, Any], competitions: list[str], players: list[str]
) -> vol.Schema:
    return vol.Schema(
        {
            **_filters_schema(defaults, competitions, players),
            vol.Required(
                CONF_SCAN_INTERVAL_LIVE, default=defaults[CONF_SCAN_INTERVAL_LIVE]
            ): _seconds(),
            vol.Required(
                CONF_SCAN_INTERVAL_IMMINENT, default=defaults[CONF_SCAN_INTERVAL_IMMINENT]
            ): _seconds(),
            vol.Required(
                CONF_SCAN_INTERVAL_IDLE, default=defaults[CONF_SCAN_INTERVAL_IDLE]
            ): _seconds(60),
            vol.Required(
                CONF_SCAN_INTERVAL_OFFSEASON, default=defaults[CONF_SCAN_INTERVAL_OFFSEASON]
            ): _seconds(300),
            vol.Required(
                CONF_DETAILED_STATS, default=defaults[CONF_DETAILED_STATS]
            ): BooleanSelector(),
            vol.Required(CONF_FIRE_EVENTS, default=defaults[CONF_FIRE_EVENTS]): BooleanSelector(),
            vol.Required(CONF_SHOW_PHOTOS, default=defaults[CONF_SHOW_PHOTOS]): BooleanSelector(),
            vol.Required(CONF_MAX_RESULTS, default=defaults[CONF_MAX_RESULTS]): _count(),
            vol.Required(CONF_MAX_SCHEDULE, default=defaults[CONF_MAX_SCHEDULE]): _count(),
        }
    )


def _normalise(user_input: dict[str, Any]) -> dict[str, Any]:
    data = {**DEFAULT_OPTIONS, **user_input}
    data[CONF_COMPETITIONS] = _clean_list(data[CONF_COMPETITIONS])
    data[CONF_FAVORITE_PLAYERS] = _clean_list(data[CONF_FAVORITE_PLAYERS])
    for key in (
        CONF_SCAN_INTERVAL_LIVE,
        CONF_SCAN_INTERVAL_IMMINENT,
        CONF_SCAN_INTERVAL_IDLE,
        CONF_SCAN_INTERVAL_OFFSEASON,
        CONF_MAX_RESULTS,
        CONF_MAX_SCHEDULE,
    ):
        data[key] = int(data[key])
    return data


def _detected(snapshot: Snapshot | None) -> tuple[list[str], list[str]]:
    if snapshot is None:
        return [], []
    competitions = sorted({m.event for m in snapshot.all_matches})
    players = sorted(
        {p.name for m in snapshot.all_matches for p in (m.home, m.away)}, key=str.casefold
    )
    return competitions, players


async def _async_probe(hass: HomeAssistant) -> tuple[Snapshot | None, str | None]:
    """Check the provider answers. Returns (snapshot, error_key)."""
    provider = DartScoresProvider(async_get_clientsession(hass))
    try:
        return await provider.async_get_snapshot(), None
    except ApiForbiddenError:
        return None, "forbidden"
    except ApiRateLimitError:
        return None, "rate_limited"
    except ApiConnectionError:
        return None, "cannot_connect"
    except PdcDartsError:
        _LOGGER.exception("Unexpected answer from the provider")
        return None, "invalid_response"


class PdcDartsConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle the initial setup."""

    VERSION = 1
    MINOR_VERSION = 1

    def __init__(self) -> None:
        """Initialise the flow."""
        self._snapshot: Snapshot | None = None

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Check the provider and choose what to follow."""
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()

        if user_input is not None and self._snapshot is not None:
            return self.async_create_entry(title=NAME, data={}, options=_normalise(user_input))

        if self._snapshot is None:
            # First display, or the user retries after an error.
            self._snapshot, error = await _async_probe(self.hass)
            if error:
                return self.async_show_form(
                    step_id="user", data_schema=vol.Schema({}), errors={"base": error}
                )
        competitions, players = _detected(self._snapshot)
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(_filters_schema(dict(DEFAULT_OPTIONS), competitions, players)),
            description_placeholders={
                "competitions": ", ".join(competitions) or "-",
                "live": str(len(self._snapshot.live)) if self._snapshot else "0",
            },
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> PdcDartsOptionsFlow:
        """Return the options flow."""
        return PdcDartsOptionsFlow()


class PdcDartsOptionsFlow(OptionsFlowWithReload):
    """Change what is followed and how often it is refreshed."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Manage the options."""
        if user_input is not None:
            return self.async_create_entry(data=_normalise(user_input))

        defaults = {**DEFAULT_OPTIONS, **self.config_entry.options}
        competitions: list[str] = []
        players: list[str] = []
        coordinator = getattr(self.config_entry, "runtime_data", None)
        if coordinator is not None:
            competitions = list(coordinator.known_competitions)
            players = list(coordinator.known_players)
        return self.async_show_form(
            step_id="init", data_schema=_options_schema(defaults, competitions, players)
        )
