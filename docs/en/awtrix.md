# Showing darts scores on AWTRIX NG (Ulanzi TC001)

*[Français](../fr/awtrix.md)*

AWTRIX is **optional**: the integration does not depend on it. The examples
below drive an Ulanzi TC001 running the
[AWTRIX NG](https://blueforcer.github.io/awtrix-ng/) firmware through
Home Assistant's MQTT integration. They only use entities and events of PDC
Darts Live.

Checked against the AWTRIX NG documentation (ESP32 reference: *MQTT*,
*Payload*, *Migrating from AWTRIX 3*) on 19 December 2026.

## What is displayed

| AWTRIX item | Content | Source |
|---|---|---|
| app `darts_match` | `GERWEN v MARQUES` (last word of each name) | `sensor.pdc_darts_current_match` |
| app `darts_sets` | `GER 1-0 MAR` (sets matches only) | `home_sets` / `away_sets` |
| app `darts_legs` | `L 2-2  202/301` (legs and points left) | `home_legs`, `home_remaining`… |
| notification `darts180` | `180! LITTLER` in rainbow colours | event `pdc_darts_180` |
| notification `darts_result` | `LUKE LITTLER  3-1` | event `pdc_darts_match_ended` |

The apps are removed automatically when no followed match is live. They are
pushed with `lifetimeMs: 180000` and `lifetimeExpiry: "mark"`: if Home
Assistant stops sending updates for 3 minutes, AWTRIX NG keeps the app but
draws a thin dark-red frame around it, so out-of-date scores are visible on
the clock itself.

## Syncing with the TV

The integration follows the venue a few seconds behind (about 2-6 s), which
is often **ahead** of the TV or stream: the clock could show "180!" before
the dart lands on screen.

The package creates `input_number.pdc_darts_tv_delay` ("Darts: TV delay",
0-120 s). Set it to your broadcast delay and the score, the 180s and the
result are shown that much later. Time already spent in the queue is
deducted, so events close together do not add up their delays.

To measure the delay: leave it at 0, note the gap between a score on the
clock and the same score on screen over a few visits, and keep the smallest
value (a little early beats late).

## Installation

1. Connect the clock to your MQTT broker (AWTRIX NG web UI → MQTT) and note
   its **prefix** (by default the device uid).
2. Make sure Home Assistant's MQTT integration uses the same broker.
3. Enable packages in `configuration.yaml`:

   ```yaml
   homeassistant:
     packages: !include_dir_named packages
   ```

4. Copy [`examples/awtrix_ng_package.yaml`](../../examples/awtrix_ng_package.yaml)
   to `<config>/packages/pdc_darts_awtrix.yaml` and replace every
   `awtrixNG` with your prefix.
5. Optional: upload an icon to the clock (`/ICONS/<id>.gif`, e.g. drawn with
   the AWTRIX *Studio* editor linked from the AWTRIX NG home page) and set
   `icon: "<id>"` in the script.
6. Restart Home Assistant (or reload scripts and automations).

## Topics and keys used

| Purpose | Topic | Payload |
|---|---|---|
| create / update an app | `<prefix>/cmd/apps/pushed/<name>` | app JSON |
| delete an app | `<prefix>/cmd/apps/pushed/<name>` | empty |
| notification | `<prefix>/cmd/notify` | notification JSON |
| dismiss a named notification | `<prefix>/cmd/notify/dismiss/<name>` | ignored |

Keys: `text` (string or list of `{"text","color"}`), `textAlign`, `icon`,
`durationMs`, `lifetimeMs`, `lifetimeExpiry`, `palette` + `textColor:
"palette"` (rainbow), `name`, `stack`. AWTRIX NG answers on
`<topic>/result` (`{"ok":true}` on success). It **rejects unknown keys**, so
AWTRIX 3 keys (`color`, `duration`, `lifetime`, `rainbow`…) must not be used.

## HTTP instead of MQTT

AWTRIX NG also has an HTTP API. Equivalent `rest_command`:

```yaml
rest_command:
  awtrix_darts_app:
    url: "http://<clock-ip>/api/v1/apps/pushed/{{ name }}"
    method: PUT
    content_type: application/json
    payload: "{{ payload }}"
  awtrix_darts_app_delete:
    url: "http://<clock-ip>/api/v1/apps/{{ name }}"
    method: DELETE
  awtrix_darts_notify:
    url: "http://<clock-ip>/api/v1/notifications"
    method: POST
    content_type: application/json
    payload: "{{ payload }}"
```

On HTTP an empty body does **not** delete an app: use the `DELETE` command.

## Still on AWTRIX 3?

Topics and keys differ: `<prefix>/custom/<name>` instead of
`<prefix>/cmd/apps/pushed/<name>`, `<prefix>/notify` instead of
`<prefix>/cmd/notify`, `color` instead of `textColor`, `duration` /
`lifetime` in **seconds** instead of `durationMs` / `lifetimeMs`,
`lifetimeMode: 1` instead of `lifetimeExpiry: "mark"`, `rainbow: true`
instead of the palette. Adapt the package accordingly or update the firmware.

## Load on the clock and the network

The apps are refreshed whenever the current match entity changes (at most
once per integration refresh, 30 s by default while live). Nothing is sent
when no match is live, apart from the removal of the apps.
