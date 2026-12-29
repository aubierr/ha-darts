# Changelog

All notable changes are documented here. The project follows
[Semantic Versioning](https://semver.org/) and the format of
[Keep a Changelog](https://keepachangelog.com/).

## [Unreleased]

## [0.4.1] - 2026-12-29

### Added
- Manifest: `connectivity`, used by the Marketplace filters.
- READMEs: installation from the Home Assistant Marketplace.

### Changed
- Live interval defaults to 3 s (was 5 s) and the minimum allowed interval is
  now 3 s (was 5 s). Existing entries keep their saved intervals: lower them
  in the integration options.

### Fixed
- The options help showed outdated defaults for the live and imminent
  intervals.

## [0.4.0] - 2026-12-19

### Added
- TV delay: both blueprints have a "TV delay" input (0-120 s) and the AWTRIX
  NG package an `input_number.pdc_darts_tv_delay`, so 180s, scores and
  results can be lined up with a broadcast that runs behind the integration.
  Time already spent in the queue is deducted, so delays never add up.

## [0.3.3] - 2026-12-19

### Changed
- Live interval defaults to 5 s (was 10 s) and the minimum allowed interval
  is now 5 s (was 10 s): DartScores updates after almost every visit, so the
  card now trails the match by about 2-3 s on average. Existing entries keep
  their saved intervals: lower them in the integration options.

## [0.3.2] - 2026-12-19

### Changed
- Faster live updates: the live interval defaults to 10 s (was 30 s), the
  imminent interval to 30 s (was 60 s) and the minimum allowed interval is
  now 10 s (was 20 s). Existing entries keep their saved intervals: lower
  them in the integration options.
- Match details (visits, statistics) of several live matches are fetched in
  parallel instead of one after another.

## [0.3.1] - 2026-12-19

### Changed
- Lovelace card redesign: each player on a row of their own, highlighted
  while throwing and when they win; sets and legs in score pills; round and
  format as tags; 180s and checkouts stand out in the last visits;
  statistics as comparison bars; upcoming matches and results as rounded
  rows.

## [0.3.0] - 2026-12-19

### Added
- Favourites are shown first in the photo grid (★); picking one removes it.
- Lovelace card: ★ and an accent on favourites' matches
  (`highlight_favorites`) and a `favorites_only` option.
- Blueprints: phone notifications and actions on match events, importable
  in one click.
- `calendar.pdc_darts_matches`: today's followed matches (estimated ends).
- Competitions of the season and past tournaments (DartScores `/events` and
  `/past-tournaments` pages, at most once a day) offered in the options.
- Entity attributes: `favorite` on each player; photos missing from the live
  feed are taken from the saved player directory.
- Events: `favorite` (a favourite plays) and `player_favorite`.

## [0.2.1] - 2026-12-19

### Changed
- The favourites photo grid comes back after each pick, with *Save and close*
  and *Search* tiles first, so several favourites are added in a row.

## [0.2.0] - 2026-12-19

### Added
- Options menu with a photo grid to add favourite players (photo, country,
  PDC rank) and a search by name or country.
- Player directory read from the DartScores.co.uk `/players` page (at most
  once a day, kept in storage, used offline); favourites list now offers
  every directory player with their country.

### Changed
- The options form moved to *Settings* in the new options menu.

## [0.1.0] - 2026-12-19

### Added
- DartScores.co.uk provider (`live.php`, `match-visits.php`) behind a
  provider-agnostic interface.
- UI configuration: competitions, favourite players, only-favourites filter,
  four refresh intervals, detailed statistics, events, player photos,
  list sizes.
- 11 sensors and 2 binary sensors with stable ids; simultaneous matches in
  attributes; sets and legs formats.
- Adaptive refresh, exponential back-off, `Retry-After`, 10 min stale grace,
  provider delay detection.
- Events: match started/ended, score changed, leg won, set won, 180,
  favourite won, API unavailable/restored, with persistent de-duplication.
- Diagnostics with redacted favourites.
- `pdc-darts-card` Lovelace card (TypeScript + Lit), bundled and auto-loaded,
  visual editor, English and French.
- AWTRIX NG examples, automation and dashboard examples, EN/FR docs.
