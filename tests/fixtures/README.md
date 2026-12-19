# Test fixtures

| File | Origin |
|---|---|
| `live_schedule.json` | Real `live.php` response, 19 Dec 2026 04:49 UTC (schedule only, nothing live). |
| `match_visits_sets.json` | Real `match-visits.php?match=104673` (World Championship, sets format, finished). |
| `match_visits_legs.json` | Real `match-visits.php?match=104000` (Players Championship 34, legs format). |
| `match_visits_not_found.json` | Real answer for an unknown match id. |
| `live_in_play.json` | Assembled: the real response above, plus the live World Championship match given as an example in the specification (18 Dec 2026), plus a legs-format live match built from the structure observed in the legs detail and the live feed. |

Provider data is used for testing only and is not covered by this project's license.
