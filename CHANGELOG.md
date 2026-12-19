# Changelog

All notable changes are documented here. The project follows
[Semantic Versioning](https://semver.org/) and the format of
[Keep a Changelog](https://keepachangelog.com/).

## [Unreleased]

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
