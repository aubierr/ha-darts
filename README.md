# PDC Darts Live for Home Assistant

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/)
[![CI](https://github.com/aubierr/ha-darts/actions/workflows/ci.yml/badge.svg)](https://github.com/aubierr/ha-darts/actions/workflows/ci.yml)

*[Version française](README.fr.md)*

[![Open in the Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=aubierr&repository=ha-darts&category=integration)
[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=aubierr&repository=ha-darts&category=integration)
[![Add integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=pdc_darts)

Follow professional darts (PDC) live in Home Assistant: live scores in sets and
legs, points remaining, last visits, statistics, today's schedule and results,
events for your automations, a dedicated Lovelace card and AWTRIX NG examples.

- 100 % UI configuration (config flow + options flow), no YAML.
- One shared request for all entities, adaptive refresh, back-off on errors.
- Works for sets competitions (World Championship…) and legs competitions
  (Players Championship, European Tour, Premier League nights…).
- No subscription, no account, no API key.

<p align="center">
  <img src="docs/images/card-light.png" width="400" alt="pdc-darts-card, light theme: a sets match and a legs match live, today's schedule and results">
  <img src="docs/images/card-dark.png" width="400" alt="pdc-darts-card, dark theme">
</p>
<p align="center"><sub>The bundled <code>pdc-darts-card</code> in light and dark themes (example data).</sub></p>

> **Important - data source.** Data comes from two *undocumented* JSON
> endpoints of [DartScores.co.uk](https://dartscores.co.uk). They are not an
> official API, they can change or disappear without notice, and the site's
> terms of service do not mention their reuse (checked on 19 December 2026).
> This project is not affiliated with DartScores.co.uk or the PDC. Keep refresh
> intervals reasonable, do not redistribute the data, and contact the site
> owner before any public or commercial use. The integration never bypasses a
> protection: an HTTP 403 or 429 makes it back off.

## Contents

- [Installation](#installation)
- [Configuration](#configuration)
- [Entities](#entities)
- [Events](#events)
- [Blueprints](#blueprints)
- [Lovelace card](#lovelace-card)
- [AWTRIX NG](#awtrix-ng)
- [Refresh strategy and errors](#refresh-strategy-and-errors)
- [Limitations](#limitations)
- [Troubleshooting](#troubleshooting)
- [Development](#development)

## Installation

Requires Home Assistant **2026.10** or newer.

<!-- ha-marketplace:exclude-start -->
### Marketplace (Home Assistant 2026.11 or newer)

Click the *Open in the Marketplace* button above, install **PDC Darts Live**,
restart Home Assistant, then *Add integration*.

### HACS (older versions)

One click: the *Open in HACS* button above, then *Add integration*. Or by hand:

1. HACS → ⋮ → *Custom repositories* → add `https://github.com/aubierr/ha-darts`,
   type **Integration**.
2. Install **PDC Darts Live**, then restart Home Assistant.
3. *Settings → Devices & services → Add integration → PDC Darts Live*.

### Manual

1. Download `pdc_darts.zip` from the latest
   [release](https://github.com/aubierr/ha-darts/releases) (or copy
   `custom_components/pdc_darts` from this repository).
2. Extract it to `<config>/custom_components/pdc_darts/` so that
   `<config>/custom_components/pdc_darts/manifest.json` exists.
3. Restart Home Assistant and add the integration from the UI.

<!-- ha-marketplace:exclude-end -->

The Lovelace card is bundled: the integration serves and loads it
automatically, nothing else to install.

## Configuration

During setup the integration contacts the provider, lists the competitions
seen today and the players of the DartScores.co.uk directory, and lets you
choose what to follow. *Configure* (options) then opens a menu:

- **Add or remove favourite players (photos):** a grid of player cards with
  photo, country and PDC rank, best-ranked first, plus a *Search another
  player* tile (name or country). Pick a player and submit: the grid comes
  back for the next one, until you choose *Save and close*. Your favourites
  (★) come first in the grid: pick one to remove it. (Home Assistant shows pictures
  only for a single choice, hence one player per submit.)
- **Settings:** every option below.

The player list comes from the public `/players` page of DartScores.co.uk
(read at most once a day, only while the options are open, and kept for
offline use) completed with the players seen in matches. Any other name can be
typed in *Settings → Favourite players*.

| Option | Default | Description |
|---|---|---|
| Competitions | all | A value matches every competition whose name contains it (`Players Championship` matches `Players Championship 34`). The list offers today's competitions and every competition of the DartScores `/events` and `/past-tournaments` pages (editions merged); others can be typed. |
| Favourite players | none | Full names, with the country in the list. Their matches come first and trigger `pdc_darts_favorite_won`. |
| Only favourites | off | Ignore other matches when favourites are set. |
| Live interval | 3 s | While a followed match is live. |
| Imminent interval | 30 s | From 20 min before a scheduled match (and while it is late). |
| Idle interval | 300 s | Match day, nothing live. |
| Off-season interval | 1800 s | Nothing today. |
| Detailed statistics | on | Visit history from the detail endpoint (only for live matches whose visits changed). |
| Events | on | Fire Home Assistant events. |
| Player photos | off | Expose photo URLs (hosted by a third party: check the rights before showing them publicly). |
| Results / upcoming kept | 10 / 10 | Size of the list attributes. |

## Entities

All entities belong to one *PDC Darts* service device. Ids are stable and
language independent.

| Entity | State | Main attributes |
|---|---|---|
| `sensor.pdc_darts_live_matches` | number of followed live matches | `matches` (every live match, compact), `untracked_live`, `stale`, `provider_delayed` |
| `sensor.pdc_darts_current_match` | `Home vs Away` of the priority match (favourites first) | full match: scores, `set_board`, remaining, last visits, `stats`, `visits` (last 12), `legs_history`, `next_thrower_estimate`, `other_live_matches` |
| `sensor.pdc_darts_current_tournament` | competition of the current / next / last match | `round`, `event_url`, `competitions_today` |
| `sensor.pdc_darts_sets` | `2-1` (sets matches only) | `home_sets`, `away_sets`, `best_of_sets`, `sets_to_win`, `current_set`, `set_board` |
| `sensor.pdc_darts_legs` | `3-2` (legs of the current set, or of the match in legs format) | `scope` (`set`/`match`), `legs_to_win`, remaining, last visits |
| `sensor.pdc_darts_next_match` | start time (timestamp) | players, competition, round, format |
| `sensor.pdc_darts_last_result` | `Home 3-1 Away` | full match incl. `winner` |
| `sensor.pdc_darts_today_schedule` | number of upcoming matches | `matches` |
| `sensor.pdc_darts_today_results` | number of results | `matches` |
| `sensor.pdc_darts_last_update` | provider timestamp | `stale`, `provider_delayed`, `provider_version` |
| `sensor.pdc_darts_api_status` | `ok`, `delayed`, `timeout`, `connection_error`, `server_error`, `forbidden`, `rate_limited`, `invalid_response`… | `consecutive_errors`, `last_error`, `retry_after`, `refresh_mode`, `refresh_interval` |
| `binary_sensor.pdc_darts_live` | on while a followed match is live | `match_ids` |
| `binary_sensor.pdc_darts_api_available` | connectivity | `status` |
| `calendar.pdc_darts_matches` | on while a followed match is live | today's followed matches as calendar events (★ for favourites); end times are estimated |

Notes:

- Simultaneous matches are all in `sensor.pdc_darts_live_matches` → `matches`;
  no entity is created per match, so nothing accumulates over time.
- Unknown values are `null` / *unknown*, never `0` (an average that is not
  known yet is not 0).
- "No live match" (`binary_sensor.pdc_darts_live` off, API available) is
  distinct from "API problem" (`binary_sensor.pdc_darts_api_available` off).
- Large or fast-changing attributes (`matches`, `stats`, `visits`, remaining
  points…) are excluded from the recorder. To keep the database even smaller,
  you can exclude the whole integration:

  ```yaml
  recorder:
    exclude:
      entity_globs:
        - sensor.pdc_darts_current_match
        - sensor.pdc_darts_live_matches
  ```

## Events

Each event carries: `match_id`, `competition`, `round`, `format`, `status`,
`home`, `away`, `home_score`, `away_score`, `home_sets`, `away_sets`,
`home_legs`, `away_legs`, `best_of_sets`, `best_of_legs`, `favorite` (a
favourite player is in the match). Events about one player (`leg_won`,
`set_won`, `180`) also carry `player_favorite`.

| Event | Extra data |
|---|---|
| `pdc_darts_match_started` | - |
| `pdc_darts_match_ended` | `winner`, `winner_side`, `loser` |
| `pdc_darts_score_changed` | - (fired with a leg/set won) |
| `pdc_darts_leg_won` | `side`, `player`, `set` (null in legs format), `leg`, `legs_won` |
| `pdc_darts_set_won` | `side`, `player`, `sets_won` |
| `pdc_darts_180` | `side`, `player`, `count` (player's 180s in the match) |
| `pdc_darts_favorite_won` | same as `match_ended` + `player` |
| `pdc_darts_api_unavailable` | `provider`, `status`, `error`, `retry_in` |
| `pdc_darts_api_restored` | `provider`, `last_error` |

Duplicates are avoided across restarts, reloads and reconnections: the last
seen state of every followed match is stored, only forward changes fire, and
provider corrections (a score going back) are silent. A fresh install fires
nothing for matches already in progress.

Example:

```yaml
automation:
  - alias: "Darts - 180 flash"
    triggers:
      - trigger: event
        event_type: pdc_darts_180
    actions:
      - action: notify.mobile_app_phone
        data:
          message: "180! {{ trigger.event.data.player }} ({{ trigger.event.data.count }} in the match)"
```

More in [examples/automations.yaml](examples/automations.yaml).

## Blueprints

Ready-made automations, imported in one click:

| Blueprint | Import |
|---|---|
| **Notifications** on the phone (Companion app): match started, set won, 180, final result, favourite win, data provider down/back. English or French, favourites only or all matches. | [![Import blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Faubierr%2Fha-darts%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fpdc_darts%2Fnotifications.yaml) |
| **Actions on match events**: run your own actions (lights, sound, AWTRIX, TTS…) on a 180, leg, set, match start/end or favourite win, optionally only when a favourite scores. | [![Import blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Faubierr%2Fha-darts%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fpdc_darts%2Fevent_actions.yaml) |

Both have a **TV delay** setting (0-120 s) to line the events up with your
TV or stream, which is often a few seconds behind the integration.

Files: [blueprints/automation/pdc_darts](blueprints/automation/pdc_darts).

## Lovelace card

```yaml
type: custom:pdc-darts-card
title: PDC Darts
```

<img src="docs/images/card-mobile-fr.png" width="260" align="right" alt="pdc-darts-card on a phone, in French">

The card has a visual editor. Options: `show_stats`, `show_set_board`,
`show_last_visits`, `show_photos`, `show_schedule`, `show_results`,
`highlight_favorites` (★ and an accent on favourites' matches, on by
default), `favorites_only` (hide the other matches), `max_matches`,
`max_schedule`, `max_results` and the entity ids (defaults
match the integration). It only reads Home Assistant entities, follows light
and dark themes, adapts to phones, and says explicitly when data is
unavailable, stale or delayed. See [examples/dashboard.yaml](examples/dashboard.yaml)
and [lovelace-card/README.md](lovelace-card/README.md).

## AWTRIX NG

Optional. Examples for an Ulanzi TC001 running AWTRIX NG (MQTT): current
match, sets, legs, 180 notification, final result. See
[docs/en/awtrix.md](docs/en/awtrix.md).

## Refresh strategy and errors

- One coordinator does every request; entities never call the provider.
- Interval depends on the situation (live / imminent / idle / off-season) and
  never sleeps past the next scheduled match.
- The detail endpoint is called only for followed live matches whose visit
  count changed, at most 4 per cycle.
- Errors: exponential back-off (up to 30 min), `Retry-After` honoured,
  at least 30 min after a 403. The last good data is kept for 10 minutes and
  flagged `stale`; then entities become unavailable, except the API entities.
- `provider_delayed` / `delayed` when the provider's own timestamp is more than
  3 minutes old during a live match.

## Limitations

- **Player at the oche:** the provider does not publish it.
  `next_thrower_estimate` is the opponent of the last recorded visit; it is an
  estimate and is withheld when the provider reports delayed visits.
- **Competitions:** the provider currently exposes the `pdc` series only;
  competitions are detected from the data, there is no hard-coded list. A
  competition missing from the provider cannot be followed.
- **Legs format:** structure verified on real Players Championship detail data;
  no legs-format match was live during development, so the live feed of such a
  match was reproduced from the observed structure.
- **Schedule:** only today's schedule and results are available (UK day).
- **Checkout %** comes from the live feed only; the detail feed does not have it.
- **Photos:** URLs point to a third-party host; rights are unknown, hence off by
  default in the entities. The favourites grid of the options shows them in
  your browser only (nothing is stored).
- **Calendar:** today only (the provider publishes nothing further), with
  estimated end times (the provider has none).
- **Competition list:** read from the HTML `/events` and `/past-tournaments`
  pages; if they change, the list falls back to the competitions seen in
  matches and free typing.
- **Player directory:** DartScores has no player API; the directory is parsed
  from its HTML `/players` page (180 ranked players, about 640 in all: the
  site's A–Z index stops at P). If the page changes, the picker falls back to
  the players seen in matches and free typing.
- **Competition logos:** not available. The provider publishes none, and the
  PDC logos are trademarks that the integration does not redistribute.
  Competitions are a multiple choice, and Home Assistant shows no images in
  multiple-choice lists.
- **Photo grid:** it relies on the *box* display of the Home Assistant
  frontend, which the backend does not officially offer for integrations.
  A frontend without it shows a plain list.

## Troubleshooting

| Symptom | What to check |
|---|---|
| Setup fails with *cannot connect* | Internet / DNS from Home Assistant; open `https://dartscores.co.uk/api/live.php` from the HA host. |
| `api_status` = `forbidden` | The provider refused access. The integration waits ≥ 30 min. Increase intervals; do not try to bypass it. |
| `api_status` = `rate_limited` | Too many requests: increase intervals. |
| `api_status` = `invalid_response` | The provider format probably changed: open an issue with diagnostics. |
| `delayed` / stale banner | Provider data is late; nothing to do on your side. |
| A competition is missing | Check the *Competitions* option (empty = all) and that it appears on DartScores. |
| Events missing | Option *Events* on; the match must be followed; nothing fires on the first cycle after install. |
| Card error *Custom element doesn't exist: pdc-darts-card* (after an install or update) | Restart Home Assistant, then force-reload the page (Ctrl+F5 / Cmd+Shift+R) or reset the frontend cache in the Companion app settings. The browser still has the old page. If it persists, open `http://<your-HA>:8123/pdc_darts_static/pdc-darts-card.js`: a 404 means the integration did not load. |

Download diagnostics from the integration page (favourite players are
redacted) and enable debug logs with:

```yaml
logger:
  logs:
    custom_components.pdc_darts: debug
```

## Development

```bash
python -m venv .venv && . .venv/bin/activate
pip install pytest-homeassistant-custom-component ruff mypy
ruff format --check . && ruff check . && mypy custom_components/pdc_darts
pytest
cd lovelace-card && npm ci && npm run build
```

The test suite needs Linux or macOS (Home Assistant's test harness does not
run on Windows; use WSL or the CI). Architecture:

```
custom_components/pdc_darts/
  api/base.py         provider interface (swap the data source here)
  api/dartscores.py   DartScores.co.uk client + defensive parsing
  models.py           provider-agnostic dataclasses
  coordinator.py      refresh, filters, back-off, events dispatch
  events.py           event detection with persistent de-duplication
  sensor.py / binary_sensor.py / entity.py
  config_flow.py / diagnostics.py
  frontend/pdc-darts-card.js   bundled card (built from lovelace-card/)
```

To add a provider, implement `DartsDataProvider` (`async_get_snapshot`,
`async_get_match_detail`) returning the models, then select it in
`__init__.py`.

Publishing and updating: [docs/en/release.md](docs/en/release.md).

## License

MIT for the original code of this repository ([LICENSE](LICENSE)). No right is
claimed on the data, names or photos provided by third parties.
