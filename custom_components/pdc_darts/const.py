"""Constants for the PDC Darts Live integration."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "pdc_darts"
NAME: Final = "PDC Darts Live"
MANUFACTURER: Final = "DartScores.co.uk"
ATTRIBUTION: Final = "Data provided by DartScores.co.uk"
VERSION: Final = "0.3.0"
PROJECT_URL: Final = "https://github.com/aubierr/ha-darts"

# --- Options -----------------------------------------------------------------
CONF_COMPETITIONS: Final = "competitions"
CONF_FAVORITE_PLAYERS: Final = "favorite_players"
CONF_ONLY_FAVORITES: Final = "only_favorites"
CONF_SCAN_INTERVAL_LIVE: Final = "scan_interval_live"
CONF_SCAN_INTERVAL_IMMINENT: Final = "scan_interval_imminent"
CONF_SCAN_INTERVAL_IDLE: Final = "scan_interval_idle"
CONF_SCAN_INTERVAL_OFFSEASON: Final = "scan_interval_offseason"
CONF_DETAILED_STATS: Final = "detailed_stats"
CONF_FIRE_EVENTS: Final = "fire_events"
CONF_SHOW_PHOTOS: Final = "show_photos"
CONF_MAX_RESULTS: Final = "max_results"
CONF_MAX_SCHEDULE: Final = "max_schedule"

# Default refresh intervals (seconds). Lower bounds protect the provider.
DEFAULT_SCAN_INTERVAL_LIVE: Final = 30
DEFAULT_SCAN_INTERVAL_IMMINENT: Final = 60
DEFAULT_SCAN_INTERVAL_IDLE: Final = 300
DEFAULT_SCAN_INTERVAL_OFFSEASON: Final = 1800
MIN_SCAN_INTERVAL: Final = 20
MAX_SCAN_INTERVAL: Final = 7200

DEFAULT_ONLY_FAVORITES: Final = False
DEFAULT_DETAILED_STATS: Final = True
DEFAULT_FIRE_EVENTS: Final = True
DEFAULT_SHOW_PHOTOS: Final = False
DEFAULT_MAX_RESULTS: Final = 10
DEFAULT_MAX_SCHEDULE: Final = 10
MAX_LIST_SIZE: Final = 50

DEFAULT_OPTIONS: Final[dict[str, object]] = {
    CONF_COMPETITIONS: [],
    CONF_FAVORITE_PLAYERS: [],
    CONF_ONLY_FAVORITES: DEFAULT_ONLY_FAVORITES,
    CONF_SCAN_INTERVAL_LIVE: DEFAULT_SCAN_INTERVAL_LIVE,
    CONF_SCAN_INTERVAL_IMMINENT: DEFAULT_SCAN_INTERVAL_IMMINENT,
    CONF_SCAN_INTERVAL_IDLE: DEFAULT_SCAN_INTERVAL_IDLE,
    CONF_SCAN_INTERVAL_OFFSEASON: DEFAULT_SCAN_INTERVAL_OFFSEASON,
    CONF_DETAILED_STATS: DEFAULT_DETAILED_STATS,
    CONF_FIRE_EVENTS: DEFAULT_FIRE_EVENTS,
    CONF_SHOW_PHOTOS: DEFAULT_SHOW_PHOTOS,
    CONF_MAX_RESULTS: DEFAULT_MAX_RESULTS,
    CONF_MAX_SCHEDULE: DEFAULT_MAX_SCHEDULE,
}

# --- Refresh behaviour -------------------------------------------------------
# A scheduled match is "imminent" when it starts within this window (or its
# start time has passed but the provider has not flagged it live yet).
IMMINENT_WINDOW: Final = timedelta(minutes=20)
IMMINENT_OVERDUE_WINDOW: Final = timedelta(hours=3)
# Exponential back-off after consecutive errors.
BACKOFF_MAX: Final = timedelta(minutes=30)
# Keep serving the last good snapshot (marked stale) for this long on errors.
STALE_GRACE: Final = timedelta(minutes=10)
# Provider data older than this while matches are live is flagged as delayed.
PROVIDER_DELAY_THRESHOLD: Final = timedelta(minutes=3)
# Max detail (match-visits) requests per refresh cycle.
MAX_DETAIL_REQUESTS_PER_CYCLE: Final = 4
# Minimum back-off after an HTTP 401/403 (access refused): never hammer.
FORBIDDEN_BACKOFF: Final = timedelta(minutes=30)
# Consecutive failures before the API is reported unavailable.
UNAVAILABLE_AFTER_ERRORS: Final = 2
# Number of visits kept in the visit history attribute.
MAX_VISIT_HISTORY: Final = 12

REQUEST_TIMEOUT: Final = 15

# --- Storage -----------------------------------------------------------------
STORAGE_VERSION: Final = 1
STORAGE_KEY: Final = f"{DOMAIN}.state"
PLAYERS_STORAGE_KEY: Final = f"{DOMAIN}.players"
COMPETITIONS_STORAGE_KEY: Final = f"{DOMAIN}.competitions"
#: The player directory (an HTML page) is fetched at most once a day.
PLAYER_DIRECTORY_TTL: Final = timedelta(hours=24)
#: Players shown at once in the favourites photo grid.
PLAYER_GRID_SIZE: Final = 24
STORE_SAVE_DELAY: Final = 10
# Forget per-match event baselines after this long without seeing the match.
BASELINE_RETENTION: Final = timedelta(days=3)
MAX_KNOWN_COMPETITIONS: Final = 100
MAX_KNOWN_PLAYERS: Final = 500

# --- Events ------------------------------------------------------------------
EVENT_MATCH_STARTED: Final = f"{DOMAIN}_match_started"
EVENT_MATCH_ENDED: Final = f"{DOMAIN}_match_ended"
EVENT_SCORE_CHANGED: Final = f"{DOMAIN}_score_changed"
EVENT_LEG_WON: Final = f"{DOMAIN}_leg_won"
EVENT_SET_WON: Final = f"{DOMAIN}_set_won"
EVENT_180: Final = f"{DOMAIN}_180"
EVENT_FAVORITE_WON: Final = f"{DOMAIN}_favorite_won"
EVENT_API_UNAVAILABLE: Final = f"{DOMAIN}_api_unavailable"
EVENT_API_RESTORED: Final = f"{DOMAIN}_api_restored"

ALL_EVENTS: Final = (
    EVENT_MATCH_STARTED,
    EVENT_MATCH_ENDED,
    EVENT_SCORE_CHANGED,
    EVENT_LEG_WON,
    EVENT_SET_WON,
    EVENT_180,
    EVENT_FAVORITE_WON,
    EVENT_API_UNAVAILABLE,
    EVENT_API_RESTORED,
)

# --- Frontend ----------------------------------------------------------------
CARD_FILENAME: Final = "pdc-darts-card.js"
CARD_URL_BASE: Final = f"/{DOMAIN}_static"
