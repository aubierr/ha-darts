"""Config and options flow for PDC Darts Live (UI only, no YAML)."""

from __future__ import annotations

import logging
from typing import Any, cast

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
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
)

from .api import DartScoresProvider
from .api.base import DartsDataProvider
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
    PLAYER_GRID_SIZE,
)
from .exceptions import ApiConnectionError, ApiForbiddenError, ApiRateLimitError, PdcDartsError
from .models import PlayerProfile, Snapshot
from .players import async_get_competition_directory, async_get_player_directory

_LOGGER = logging.getLogger(__name__)


SEARCH_OPTION = "search-another"
DONE_OPTION = "save-and-close"
#: Prefix of the grid values that remove a favourite (never a player name).
REMOVE_PREFIX = "remove:"


class PictureSelectSelector(SelectSelector):
    """Single-choice grid of pictures.

    The frontend renders a select in ``box`` mode as a grid of cards that can
    carry an image and a description, but the backend schema only accepts the
    ``list`` and ``dropdown`` modes and plain ``value``/``label`` options. The
    options are validated as plain options, then the extra keys are put back in
    the serialised config. A frontend without box mode shows a plain list.
    """

    def __init__(self, options: list[dict[str, str]], translation_key: str) -> None:
        """Build the grid from options carrying ``image``/``description``."""
        super().__init__(
            SelectSelectorConfig(
                options=[SelectOptionDict(value=o["value"], label=o["label"]) for o in options],
                mode=SelectSelectorMode.LIST,
                translation_key=translation_key,
            )
        )
        self.config = cast(
            "SelectSelectorConfig",
            {**self.config, "mode": "box", "options": options, "box_max_columns": 3},
        )


def _player_label(name: str, profiles: dict[str, PlayerProfile]) -> str:
    profile = profiles.get(name.casefold())
    if profile and profile.country:
        return f"{name} ({profile.country})"
    return name


def _player_select(names: list[str], profiles: dict[str, PlayerProfile]) -> SelectSelector:
    unique = {name.casefold(): name for name in names}
    options = [
        SelectOptionDict(value=name, label=_player_label(name, profiles))
        for name in sorted(unique.values(), key=str.casefold)
    ]
    return SelectSelector(
        SelectSelectorConfig(
            options=options,
            multiple=True,
            custom_value=True,
            sort=True,
            mode=SelectSelectorMode.DROPDOWN,
        )
    )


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
    defaults: dict[str, Any],
    competitions: list[str],
    players: list[str],
    directory: list[PlayerProfile] | None = None,
) -> dict[vol.Marker, Any]:
    profiles = {p.name.casefold(): p for p in directory or []}
    return {
        vol.Optional(CONF_COMPETITIONS, default=defaults[CONF_COMPETITIONS]): _multi_select(
            [*competitions, *defaults[CONF_COMPETITIONS]]
        ),
        vol.Optional(
            CONF_FAVORITE_PLAYERS, default=defaults[CONF_FAVORITE_PLAYERS]
        ): _player_select(
            [*(p.name for p in directory or []), *players, *defaults[CONF_FAVORITE_PLAYERS]],
            profiles,
        ),
        vol.Optional(CONF_ONLY_FAVORITES, default=defaults[CONF_ONLY_FAVORITES]): BooleanSelector(),
    }


def _options_schema(
    defaults: dict[str, Any],
    competitions: list[str],
    players: list[str],
    directory: list[PlayerProfile] | None = None,
) -> vol.Schema:
    return vol.Schema(
        {
            **_filters_schema(defaults, competitions, players, directory),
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


def _grid_candidates(
    players: list[PlayerProfile], favorites: list[str], query: str
) -> list[PlayerProfile]:
    """Players for the photo grid: search matches, else the best ranked."""
    taken = {name.casefold() for name in favorites}
    needle = query.strip().casefold()
    found = [
        p
        for p in players
        if p.name.casefold() not in taken
        and (
            not needle
            or needle in p.name.casefold()
            or (p.country is not None and needle in p.country.casefold())
        )
    ]
    if not needle:
        found.sort(key=lambda p: p.photo is None)  # stable: keeps the ranking order
    return found[:PLAYER_GRID_SIZE]


def _grid_option(player: PlayerProfile) -> dict[str, str]:
    option = {"value": player.name, "label": player.name}
    details = [d for d in (player.country, f"PDC #{player.rank}" if player.rank else None) if d]
    if details:
        option["description"] = " · ".join(details)
    if player.photo:
        option["image"] = player.photo
    return option


def _favorite_option(
    name: str, profiles: dict[str, PlayerProfile], remove_text: str
) -> dict[str, str]:
    """A tile for a chosen favourite: picking it removes the favourite."""
    option = {"value": f"{REMOVE_PREFIX}{name}", "label": f"★ {name}", "description": remove_text}
    profile = profiles.get(name.casefold())
    if profile and profile.photo:
        option["image"] = profile.photo
    return option


async def _async_directory(
    hass: HomeAssistant, provider: DartsDataProvider | None
) -> list[PlayerProfile]:
    provider = provider or DartScoresProvider(async_get_clientsession(hass))
    return await async_get_player_directory(hass, provider)


async def _async_competitions(hass: HomeAssistant, provider: DartsDataProvider | None) -> list[str]:
    provider = provider or DartScoresProvider(async_get_clientsession(hass))
    return await async_get_competition_directory(hass, provider)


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
        self._directory: list[PlayerProfile] | None = None
        self._season: list[str] = []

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
        if self._directory is None:
            self._directory = await _async_directory(self.hass, None)
            self._season = await _async_competitions(self.hass, None)
        competitions, players = _detected(self._snapshot)
        competitions = [*competitions, *self._season]
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                _filters_schema(dict(DEFAULT_OPTIONS), competitions, players, self._directory)
            ),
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
    """Change what is followed and how often it is refreshed.

    A menu leads to a photo grid to add favourites one by one, and to the
    settings form. Changes are kept in the flow until they are saved.
    """

    def __init__(self) -> None:
        """Initialise the flow."""
        self._options: dict[str, Any] = {}
        self._directory: list[PlayerProfile] | None = None
        self._query = ""

    @property
    def _coordinator(self) -> Any:
        return getattr(self.config_entry, "runtime_data", None)

    def _known(self) -> tuple[list[str], list[str]]:
        coordinator = self._coordinator
        if coordinator is None:
            return [], []
        return list(coordinator.known_competitions), list(coordinator.known_players)

    async def _async_players(self) -> list[PlayerProfile]:
        """Directory players, completed with players seen in matches."""
        if self._directory is None:
            coordinator = self._coordinator
            provider = coordinator.provider if coordinator is not None else None
            directory = await _async_directory(self.hass, provider)
            names = {p.name.casefold() for p in directory}
            seen = [
                PlayerProfile(name=name)
                for name in sorted(self._known()[1], key=str.casefold)
                if name.casefold() not in names
            ]
            self._directory = [*directory, *seen]
        return self._directory

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Show the menu."""
        if not self._options:
            self._options = {**DEFAULT_OPTIONS, **self.config_entry.options}
        favorites = self._options[CONF_FAVORITE_PLAYERS]
        return self.async_show_menu(
            step_id="init",
            menu_options=["add_favorite", "settings", "save"],
            description_placeholders={"favorites": ", ".join(favorites) or "-"},
        )

    async def async_step_add_favorite(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Pick favourites in a grid of photos, one after the other.

        The frontend only shows pictures for a single choice, so the grid comes
        back after each pick until *Save and close* is chosen.
        """
        if user_input is not None:
            choice = user_input.get("player", "")
            if choice == DONE_OPTION:
                return await self.async_step_save()
            if choice == SEARCH_OPTION:
                return await self.async_step_search()
            if choice.startswith(REMOVE_PREFIX):
                removed = choice.removeprefix(REMOVE_PREFIX).casefold()
                self._options[CONF_FAVORITE_PLAYERS] = [
                    name
                    for name in self._options[CONF_FAVORITE_PLAYERS]
                    if name.casefold() != removed
                ]
            else:
                self._options[CONF_FAVORITE_PLAYERS] = _clean_list(
                    [*self._options[CONF_FAVORITE_PLAYERS], choice]
                )

        favorites: list[str] = self._options[CONF_FAVORITE_PLAYERS]
        players = await self._async_players()
        candidates = _grid_candidates(players, favorites, self._query)
        if not candidates and self._query:
            self._query = ""  # every match was picked: back to the best ranked
            candidates = _grid_candidates(players, favorites, "")
        profiles = {p.name.casefold(): p for p in players}
        remove_text = (
            "Choisir pour retirer"
            if self.hass.config.language.startswith("fr")
            else "Choose to remove"
        )
        options = [
            {"value": DONE_OPTION, "label": "Save and close"},
            {"value": SEARCH_OPTION, "label": "Search"},
            *(_favorite_option(name, profiles, remove_text) for name in favorites),
            *(_grid_option(p) for p in candidates),
        ]
        return self.async_show_form(
            step_id="add_favorite",
            data_schema=vol.Schema(
                {vol.Required("player"): PictureSelectSelector(options, "player_grid")}
            ),
            description_placeholders={
                "favorites": ", ".join(favorites) or "-",
                "query": self._query or "-",
                "count": str(len(players)),
            },
        )

    async def async_step_search(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Search the directory by name or country."""
        errors: dict[str, str] = {}
        if user_input is not None:
            query = str(user_input.get("query", "")).strip()
            favorites = self._options[CONF_FAVORITE_PLAYERS]
            if _grid_candidates(await self._async_players(), favorites, query):
                self._query = query
                return await self.async_step_add_favorite()
            errors["query"] = "no_match"
        return self.async_show_form(
            step_id="search",
            data_schema=vol.Schema({vol.Required("query"): TextSelector()}),
            errors=errors,
        )

    async def async_step_settings(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Edit every option, then save."""
        if user_input is not None:
            return self.async_create_entry(data=_normalise({**self._options, **user_input}))
        competitions, players = self._known()
        coordinator = self._coordinator
        competitions = [
            *competitions,
            *await _async_competitions(
                self.hass, coordinator.provider if coordinator is not None else None
            ),
        ]
        return self.async_show_form(
            step_id="settings",
            data_schema=_options_schema(
                self._options, competitions, players, await self._async_players()
            ),
        )

    async def async_step_save(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Save the favourites added from the grid."""
        return self.async_create_entry(data=_normalise(self._options))
