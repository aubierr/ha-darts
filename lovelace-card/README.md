# pdc-darts-card

Lovelace card for the **PDC Darts Live** Home Assistant integration
(TypeScript + Lit). / Carte Lovelace de l'intégration **PDC Darts Live**.

It reads only Home Assistant entities and never calls the data provider.
La carte lit uniquement les entités Home Assistant, sans requête vers le fournisseur.

## Install / Installation

Bundled with the integration and loaded automatically: nothing to do.
Fournie avec l'intégration et chargée automatiquement : rien à faire.

Manual alternative / alternative manuelle: copy `dist/pdc-darts-card.js` to
`<config>/www/`, then add the resource `/local/pdc-darts-card.js`
(type *JavaScript module*) in *Settings → Dashboards → Resources*.

## Configuration

| Option | Default | |
|---|---|---|
| `title` | `PDC Darts` | |
| `show_stats` | `true` | averages, 180s, 140+, 100+, high checkout, checkout % |
| `show_set_board` | `true` | legs per set (sets format) |
| `show_last_visits` | `true` | last 6 visits (needs *Detailed statistics*) |
| `show_photos` | `true` | only if the integration's *Player photos* option is on |
| `show_schedule` / `show_results` | `true` | today's lists |
| `max_matches` / `max_schedule` / `max_results` | `4` / `5` / `5` | |
| `highlight_favorites` | `true` | ★ next to favourite players and an accent on their matches |
| `favorites_only` | `false` | show only matches with a favourite player |
| `live_entity`, `current_entity`, `schedule_entity`, `results_entity`, `api_entity`, `update_entity` | integration defaults | |

```yaml
type: custom:pdc-darts-card
title: PDC Darts
show_photos: false
max_matches: 2
```

A visual editor is available. Unknown values are shown as `—`; banners
explain unavailable, stale or delayed data. The dot next to a player is an
*estimate* of who throws next (the provider does not publish it).

## Development

```powershell
npm ci
npm run build   # type-check, bundle to dist/ and copy into the integration
npm run watch
```

## Troubleshooting

*Custom element doesn't exist: pdc-darts-card* after an install or update:
restart Home Assistant, then force-reload the page (Ctrl+F5) or reset the
Companion app frontend cache.
