// pdc-darts-card: live PDC darts scores for Home Assistant.
// Reads only Home Assistant entities created by the PDC Darts Live
// integration; it never calls the data provider itself.

import { LitElement, css, html, nothing, type PropertyValues, type TemplateResult } from "lit";
import { EDITOR_LABELS, localize, type StringKey } from "./localize";
import type {
  HassEntity,
  HomeAssistant,
  LovelaceCardConfig,
  MatchAttr,
  SetAttr,
  Side,
  SideStatsAttr,
  VisitAttr,
} from "./types";

const CARD_VERSION = "0.3.0";

const DEFAULTS: Required<Omit<LovelaceCardConfig, "type" | "title">> = {
  live_entity: "sensor.pdc_darts_live_matches",
  current_entity: "sensor.pdc_darts_current_match",
  schedule_entity: "sensor.pdc_darts_today_schedule",
  results_entity: "sensor.pdc_darts_today_results",
  api_entity: "sensor.pdc_darts_api_status",
  update_entity: "sensor.pdc_darts_last_update",
  show_stats: true,
  show_set_board: true,
  show_schedule: true,
  show_results: true,
  show_photos: true,
  show_last_visits: true,
  max_matches: 4,
  max_schedule: 5,
  max_results: 5,
  highlight_favorites: true,
  favorites_only: false,
};

const OK_API_STATES = new Set(["ok", "delayed", "unknown"]);
const UNAVAILABLE = new Set(["unavailable"]);

type Config = LovelaceCardConfig & typeof DEFAULTS;

function fmt(value: number | null | undefined, digits = 0): string {
  if (value === null || value === undefined || Number.isNaN(value)) return "—";
  return digits ? value.toFixed(digits) : String(value);
}

function asMatches(entity: HassEntity | undefined): MatchAttr[] {
  const matches = entity?.attributes["matches"];
  return Array.isArray(matches) ? (matches as MatchAttr[]) : [];
}

function isFavorite(m: MatchAttr): boolean {
  return Boolean(m.home?.favorite || m.away?.favorite);
}

export class PdcDartsCard extends LitElement {
  static properties = {
    hass: { attribute: false },
    _config: { state: true },
  };

  hass?: HomeAssistant;
  private _config?: Config;

  // --- Lovelace API -----------------------------------------------------------
  setConfig(config: LovelaceCardConfig): void {
    if (!config || typeof config !== "object") throw new Error("Invalid configuration");
    this._config = { ...DEFAULTS, ...config } as Config;
  }

  static getStubConfig(): Partial<LovelaceCardConfig> {
    return { title: "PDC Darts" };
  }

  static getConfigForm() {
    const entity = { entity: { domain: "sensor" } };
    return {
      schema: [
        { name: "title", selector: { text: {} } },
        {
          type: "grid",
          name: "",
          schema: [
            { name: "show_stats", selector: { boolean: {} } },
            { name: "show_set_board", selector: { boolean: {} } },
            { name: "show_last_visits", selector: { boolean: {} } },
            { name: "show_photos", selector: { boolean: {} } },
            { name: "show_schedule", selector: { boolean: {} } },
            { name: "show_results", selector: { boolean: {} } },
            { name: "highlight_favorites", selector: { boolean: {} } },
            { name: "favorites_only", selector: { boolean: {} } },
          ],
        },
        {
          type: "grid",
          name: "",
          schema: [
            { name: "max_matches", selector: { number: { min: 1, max: 10, mode: "box" } } },
            { name: "max_schedule", selector: { number: { min: 0, max: 20, mode: "box" } } },
            { name: "max_results", selector: { number: { min: 0, max: 20, mode: "box" } } },
          ],
        },
        {
          type: "expandable",
          name: "",
          title: "Entities",
          schema: [
            { name: "live_entity", selector: entity },
            { name: "current_entity", selector: entity },
            { name: "schedule_entity", selector: entity },
            { name: "results_entity", selector: entity },
            { name: "api_entity", selector: entity },
            { name: "update_entity", selector: entity },
          ],
        },
      ],
      computeLabel: (schema: { name: string }, hass?: HomeAssistant) => {
        const lang = (hass?.locale?.language ?? hass?.language ?? "en").startsWith("fr")
          ? "fr"
          : "en";
        return EDITOR_LABELS[schema.name]?.[lang] ?? schema.name;
      },
    };
  }

  getCardSize(): number {
    return 3 + Math.min(this._liveMatches().length, this._config?.max_matches ?? 4) * 4;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6, rows: "auto" };
  }

  // Only re-render when one of the watched entities changed.
  protected shouldUpdate(changed: PropertyValues): boolean {
    if (changed.has("_config")) return true;
    const old = changed.get("hass") as HomeAssistant | undefined;
    if (!old || !this.hass || !this._config) return true;
    return this._entityIds().some((id) => old.states[id] !== this.hass!.states[id]);
  }

  // --- helpers --------------------------------------------------------------------
  private _entityIds(): string[] {
    const c = this._config!;
    return [
      c.live_entity,
      c.current_entity,
      c.schedule_entity,
      c.results_entity,
      c.api_entity,
      c.update_entity,
    ];
  }

  private _state(id: string): HassEntity | undefined {
    return this.hass?.states[id];
  }

  private _t(key: StringKey): string {
    return localize(this.hass?.locale?.language ?? this.hass?.language, key);
  }

  private _time(iso: string | null | undefined): string {
    if (!iso || !this.hass) return "—";
    const date = new Date(iso);
    if (Number.isNaN(date.getTime())) return "—";
    try {
      return new Intl.DateTimeFormat(this.hass.locale?.language ?? "en", {
        hour: "2-digit",
        minute: "2-digit",
        timeZone: this.hass.config.time_zone,
      }).format(date);
    } catch {
      return date.toLocaleTimeString();
    }
  }

  private _liveMatches(): MatchAttr[] {
    if (!this._config) return [];
    const matches = asMatches(this._state(this._config.live_entity));
    const current = this._state(this._config.current_entity);
    const currentAttrs = current?.attributes as Partial<MatchAttr> | undefined;
    return this._onlyFavorites(
      matches.map((m) =>
        currentAttrs && currentAttrs.id === m.id ? ({ ...m, ...currentAttrs } as MatchAttr) : m,
      ),
    );
  }

  private _onlyFavorites(matches: MatchAttr[]): MatchAttr[] {
    return this._config?.favorites_only ? matches.filter(isFavorite) : matches;
  }

  private _star(favorite: boolean | undefined): TemplateResult | typeof nothing {
    return favorite && this._config!.highlight_favorites
      ? html`<span class="fav" title=${this._t("favorite")}>★</span>`
      : nothing;
  }

  // --- render ------------------------------------------------------------------------
  protected render(): TemplateResult | typeof nothing {
    if (!this._config || !this.hass) return nothing;
    const c = this._config;
    const live = this._state(c.live_entity);
    const api = this._state(c.api_entity);
    const matches = this._liveMatches().slice(0, c.max_matches);

    return html`
      <ha-card>
        <div class="header">
          <div class="title">${c.title ?? "PDC Darts"}</div>
          ${matches.length
            ? html`<span class="live-badge"><span class="dot"></span>${this._t("live")}</span>`
            : nothing}
        </div>
        ${this._banners(live, api)}
        ${!live
          ? html`<div class="notice warning">${this._t("missing_entity")}: ${c.live_entity}</div>`
          : UNAVAILABLE.has(live.state)
            ? nothing
            : matches.length
              ? matches.map((m) => this._match(m))
              : html`<div class="empty">
                  ${this._t(c.favorites_only ? "no_favorite_live" : "no_live")}
                </div>`}
        ${c.show_schedule ? this._schedule() : nothing}
        ${c.show_results ? this._results() : nothing}
      </ha-card>
    `;
  }

  private _banners(live: HassEntity | undefined, api: HassEntity | undefined) {
    const out: TemplateResult[] = [];
    if (live && UNAVAILABLE.has(live.state)) {
      out.push(html`<div class="notice error">${this._t("unavailable")}</div>`);
    } else if (live?.attributes["stale"]) {
      out.push(html`<div class="notice warning">${this._t("stale")}</div>`);
    } else if (live?.attributes["provider_delayed"]) {
      out.push(html`<div class="notice warning">${this._t("delayed")}</div>`);
    }
    if (api && !OK_API_STATES.has(api.state)) {
      const updated = this._state(this._config!.update_entity);
      out.push(
        html`<div class="notice error">
          ${this._t("api_problem")} (${api.state})
          ${updated && !UNAVAILABLE.has(updated.state)
            ? html`· ${this._t("updated")} ${this._time(updated.state)}`
            : nothing}
        </div>`,
      );
    }
    return out;
  }

  private _match(m: MatchAttr): TemplateResult {
    const c = this._config!;
    const isSets = m.format === "sets";
    const thrower = m.leg_complete ? null : (m.next_thrower_estimate ?? null);
    const formatText = isSets
      ? `${this._t("first_to")} ${fmt(m.sets_to_win)} ${this._t("sets").toLowerCase()}`
      : m.legs_to_win
        ? `${this._t("first_to")} ${fmt(m.legs_to_win)} ${this._t("legs").toLowerCase()}`
        : "";
    const progress =
      m.current_leg != null
        ? `${isSets && m.current_set != null ? `${this._t("set")} ${m.current_set} · ` : ""}${this._t("leg")} ${m.current_leg}`
        : "";
    return html`
      <section
        class="match ${c.highlight_favorites && isFavorite(m) ? "favorite" : ""}"
      >
        <div class="meta">
          <span class="competition">${m.competition}</span>
          ${m.round ? html`<span>· ${m.round}</span>` : nothing}
          ${formatText ? html`<span>· ${formatText}</span>` : nothing}
        </div>
        <div class="board ${isSets ? "sets" : "legs"}">
          <div class="head"></div>
          <div class="head name"></div>
          ${isSets ? html`<div class="head">${this._t("sets")}</div>` : nothing}
          <div class="head">${this._t("legs")}</div>
          <div class="head">${this._t("remaining")}</div>
          ${this._playerRow(m, "home", thrower)} ${this._playerRow(m, "away", thrower)}
        </div>
        <div class="sub">
          ${progress ? html`<span>${progress}</span>` : nothing}
          ${m.visits_behind ? html`<span class="warn-text">${this._t("visits_behind")}</span>` : nothing}
        </div>
        ${c.show_set_board && isSets && m.set_board?.length ? this._setBoard(m) : nothing}
        ${c.show_last_visits && m.visits?.length ? this._visits(m) : nothing}
        ${c.show_stats && m.stats ? this._stats(m.stats.home, m.stats.away) : nothing}
      </section>
    `;
  }

  private _playerRow(m: MatchAttr, side: Side, thrower: Side | null): TemplateResult {
    const p = m[side];
    const isSets = m.format === "sets";
    const sets = side === "home" ? m.home_sets : m.away_sets;
    const legs = side === "home" ? m.home_legs : m.away_legs;
    const remaining = side === "home" ? m.home_remaining : m.away_remaining;
    const last = side === "home" ? m.home_last_visit : m.away_last_visit;
    const photo = this._config!.show_photos ? p.photo : null;
    return html`
      <div class="avatar">
        ${photo
          ? html`<img src=${photo} alt="" loading="lazy" referrerpolicy="no-referrer" />`
          : html`<span>${p.name.charAt(0)}</span>`}
      </div>
      <div class="name">
        <span class="player ${m.winner_side === side ? "winner" : ""}">
          ${p.name}${this._star(p.favorite)}
          ${thrower === side
            ? html`<span class="throw" title=${this._t("estimated_thrower")}>●</span>`
            : nothing}
        </span>
        <span class="detail">
          ${[p.country, last != null ? `${this._t("last_visit")}: ${last}` : null]
            .filter(Boolean)
            .join(" · ")}
        </span>
      </div>
      ${isSets ? html`<div class="num big">${fmt(sets)}</div>` : nothing}
      <div class="num ${isSets ? "" : "big"}">${fmt(legs)}</div>
      <div class="num remaining">${fmt(remaining)}</div>
    `;
  }

  private _setBoard(m: MatchAttr): TemplateResult {
    const sets: SetAttr[] = m.set_board ?? [];
    return html`
      <table class="setboard">
        <tr>
          <th></th>
          ${sets.map((s) => html`<th>${this._t("set")} ${s.set}</th>`)}
        </tr>
        ${(["home", "away"] as Side[]).map(
          (side) => html`<tr>
            <td class="who">${m[side].name}</td>
            ${sets.map((s) => {
              const mine = s[side];
              const other = s[side === "home" ? "away" : "home"];
              const won = s.complete && mine != null && other != null && mine > other;
              return html`<td class=${won ? "won" : ""}>${fmt(mine)}</td>`;
            })}
          </tr>`,
        )}
      </table>
    `;
  }

  private _visits(m: MatchAttr): TemplateResult {
    const visits: VisitAttr[] = (m.visits ?? []).slice(-6);
    return html`
      <div class="visits">
        ${visits.map(
          (v) =>
            html`<span
              class="chip ${v.side ?? ""} ${v.score === 180 ? "max" : ""} ${v.checkout
                ? "checkout"
                : ""}"
              title="${v.side ? m[v.side].name : ""}"
              >${fmt(v.score)}</span
            >`,
        )}
      </div>
    `;
  }

  private _stats(home: SideStatsAttr, away: SideStatsAttr): TemplateResult {
    const rows: [StringKey, keyof SideStatsAttr, number][] = [
      ["average", "average", 2],
      ["s180", "180s", 0],
      ["s140", "140_plus", 0],
      ["s100", "100_plus", 0],
      ["high_checkout", "high_checkout", 0],
      ["checkout_pct", "checkout_percentage", 1],
    ];
    const visible = rows.filter(([, key]) => home[key] != null || away[key] != null);
    if (!visible.length) return html``;
    return html`
      <details class="stats" open>
        <summary>${this._t("stats")}</summary>
        <table>
          ${visible.map(
            ([label, key, digits]) => html`<tr>
              <td class="num">${fmt(home[key], digits)}</td>
              <td class="label">${this._t(label)}</td>
              <td class="num">${fmt(away[key], digits)}</td>
            </tr>`,
          )}
        </table>
      </details>
    `;
  }

  private _schedule(): TemplateResult | typeof nothing {
    const c = this._config!;
    const entity = this._state(c.schedule_entity);
    if (!entity || UNAVAILABLE.has(entity.state) || c.max_schedule === 0) return nothing;
    const matches = this._onlyFavorites(asMatches(entity)).slice(0, c.max_schedule);
    return html`
      <div class="section-title">${this._t("upcoming")}</div>
      ${matches.length
        ? html`<ul class="list">
            ${matches.map(
              (m) => html`<li>
                <span class="time">${this._time(m.start)}</span>
                <span class="players"
                  >${m.home.name}${this._star(m.home.favorite)} –
                  ${m.away.name}${this._star(m.away.favorite)}</span
                >
                <span class="small">${m.round ?? ""}</span>
              </li>`,
            )}
          </ul>`
        : html`<div class="empty small">${this._t("no_schedule")}</div>`}
    `;
  }

  private _results(): TemplateResult | typeof nothing {
    const c = this._config!;
    const entity = this._state(c.results_entity);
    if (!entity || UNAVAILABLE.has(entity.state) || c.max_results === 0) return nothing;
    const matches = this._onlyFavorites(asMatches(entity)).slice(0, c.max_results);
    return html`
      <div class="section-title">${this._t("results")}</div>
      ${matches.length
        ? html`<ul class="list">
            ${matches.map(
              (m) => html`<li>
                <span class="players">
                  <span class=${m.winner_side === "home" ? "winner" : ""}
                    >${m.home.name}${this._star(m.home.favorite)}</span
                  >
                  <b class="score">${fmt(m.home_score)}–${fmt(m.away_score)}</b>
                  <span class=${m.winner_side === "away" ? "winner" : ""}
                    >${m.away.name}${this._star(m.away.favorite)}</span
                  >
                </span>
                <span class="small">${m.round ?? ""}</span>
              </li>`,
            )}
          </ul>`
        : html`<div class="empty small">${this._t("no_results")}</div>`}
    `;
  }

  static styles = css`
    :host {
      --pdc-accent: var(--primary-color, #03a9f4);
      --pdc-live: var(--error-color, #db4437);
      --pdc-win: var(--success-color, #43a047);
      --pdc-muted: var(--secondary-text-color, #727272);
      --pdc-line: var(--divider-color, rgba(127, 127, 127, 0.25));
      --pdc-soft: var(--secondary-background-color, rgba(127, 127, 127, 0.08));
      --pdc-fav: var(--warning-color, #ffa600);
    }
    ha-card {
      padding: 12px 16px 16px;
      container-type: inline-size;
    }
    .header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      margin-bottom: 8px;
    }
    .title {
      font-size: 1.25em;
      font-weight: 500;
    }
    .live-badge {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      color: var(--pdc-live);
      font-weight: 600;
      font-size: 0.85em;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }
    .dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--pdc-live);
      animation: pulse 1.6s infinite;
    }
    @keyframes pulse {
      50% {
        opacity: 0.3;
      }
    }
    @media (prefers-reduced-motion: reduce) {
      .dot {
        animation: none;
      }
    }
    .notice {
      border-radius: 8px;
      padding: 6px 10px;
      margin: 6px 0;
      font-size: 0.9em;
    }
    .notice.warning {
      background: color-mix(in srgb, var(--warning-color, #ffa600) 18%, transparent);
    }
    .notice.error {
      background: color-mix(in srgb, var(--error-color, #db4437) 18%, transparent);
    }
    .match {
      border: 1px solid var(--pdc-line);
      border-radius: 12px;
      padding: 10px 12px;
      margin: 10px 0;
    }
    .match.favorite {
      border-color: var(--pdc-fav);
      box-shadow: inset 3px 0 0 var(--pdc-fav);
    }
    .fav {
      color: var(--pdc-fav);
      margin-left: 4px;
      font-size: 0.9em;
    }
    .meta {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      color: var(--pdc-muted);
      font-size: 0.85em;
      margin-bottom: 6px;
    }
    .competition {
      color: var(--primary-text-color);
      font-weight: 500;
    }
    .board {
      display: grid;
      align-items: center;
      column-gap: 10px;
      row-gap: 4px;
    }
    .board.sets {
      grid-template-columns: 40px 1fr 48px 48px 56px;
    }
    .board.legs {
      grid-template-columns: 40px 1fr 56px 56px;
    }
    .head {
      font-size: 0.75em;
      color: var(--pdc-muted);
      text-align: center;
      text-transform: uppercase;
    }
    .avatar {
      width: 40px;
      height: 40px;
      border-radius: 50%;
      overflow: hidden;
      background: var(--pdc-soft);
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 600;
      color: var(--pdc-muted);
    }
    .avatar img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }
    .name {
      display: flex;
      flex-direction: column;
      min-width: 0;
    }
    .player {
      font-weight: 500;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .player.winner,
    .winner {
      color: var(--pdc-win);
      font-weight: 600;
    }
    .throw {
      color: var(--pdc-accent);
      font-size: 0.8em;
      margin-left: 4px;
    }
    .detail {
      color: var(--pdc-muted);
      font-size: 0.8em;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .num {
      text-align: center;
      font-variant-numeric: tabular-nums;
      font-size: 1.1em;
    }
    .num.big {
      font-size: 1.6em;
      font-weight: 700;
    }
    .num.remaining {
      color: var(--pdc-accent);
      font-weight: 600;
    }
    .sub {
      display: flex;
      gap: 10px;
      color: var(--pdc-muted);
      font-size: 0.8em;
      margin-top: 6px;
    }
    .warn-text {
      color: var(--warning-color, #ffa600);
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-variant-numeric: tabular-nums;
    }
    .setboard {
      margin-top: 8px;
      font-size: 0.85em;
    }
    .setboard th {
      color: var(--pdc-muted);
      font-weight: 400;
    }
    .setboard td,
    .setboard th {
      text-align: center;
      padding: 2px 4px;
      border-bottom: 1px solid var(--pdc-line);
    }
    .setboard td.who {
      text-align: left;
      max-width: 10em;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .setboard td.won {
      font-weight: 700;
      color: var(--pdc-win);
    }
    .visits {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      margin-top: 8px;
    }
    .chip {
      font-size: 0.8em;
      padding: 2px 8px;
      border-radius: 10px;
      background: var(--pdc-soft);
      font-variant-numeric: tabular-nums;
    }
    .chip.away {
      outline: 1px dashed var(--pdc-line);
    }
    .chip.max {
      background: var(--pdc-live);
      color: var(--text-primary-color, #fff);
    }
    .chip.checkout {
      background: var(--pdc-win);
      color: var(--text-primary-color, #fff);
    }
    .stats {
      margin-top: 8px;
    }
    .stats summary {
      cursor: pointer;
      color: var(--pdc-muted);
      font-size: 0.85em;
    }
    .stats td {
      padding: 3px 4px;
      border-bottom: 1px solid var(--pdc-line);
    }
    .stats td.label {
      text-align: center;
      color: var(--pdc-muted);
      font-size: 0.85em;
    }
    .section-title {
      margin: 14px 0 4px;
      font-weight: 500;
      color: var(--pdc-muted);
      text-transform: uppercase;
      font-size: 0.8em;
      letter-spacing: 0.05em;
    }
    .list {
      list-style: none;
      margin: 0;
      padding: 0;
    }
    .list li {
      display: flex;
      align-items: baseline;
      gap: 8px;
      padding: 5px 0;
      border-bottom: 1px solid var(--pdc-line);
    }
    .list li:last-child {
      border-bottom: none;
    }
    .time {
      font-variant-numeric: tabular-nums;
      color: var(--pdc-accent);
      min-width: 3.2em;
    }
    .players {
      flex: 1;
      min-width: 0;
    }
    .score {
      margin: 0 6px;
      font-variant-numeric: tabular-nums;
    }
    .small {
      font-size: 0.8em;
      color: var(--pdc-muted);
    }
    .empty {
      color: var(--pdc-muted);
      padding: 8px 0;
    }
    @container (max-width: 360px) {
      .board.sets {
        grid-template-columns: 32px 1fr 36px 36px 44px;
        column-gap: 6px;
      }
      .board.legs {
        grid-template-columns: 32px 1fr 44px 44px;
      }
      .avatar {
        width: 32px;
        height: 32px;
      }
      .num.big {
        font-size: 1.3em;
      }
      .list li {
        flex-wrap: wrap;
      }
    }
  `;
}

if (!customElements.get("pdc-darts-card")) {
  customElements.define("pdc-darts-card", PdcDartsCard);
  // eslint-disable-next-line no-console
  console.info(`%c PDC-DARTS-CARD %c v${CARD_VERSION} `, "background:#c62828;color:#fff", "");
}

declare global {
  interface Window {
    customCards?: { type: string; name: string; description: string; preview?: boolean }[];
  }
}

window.customCards = window.customCards ?? [];
if (!window.customCards.some((card) => card.type === "pdc-darts-card")) {
  window.customCards.push({
    type: "pdc-darts-card",
    name: "PDC Darts card",
    description: "Live PDC darts scores, statistics, schedule and results.",
    preview: true,
  });
}
