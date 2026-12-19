// Minimal typings of the Home Assistant frontend objects used by the card,
// and of the attributes exposed by the PDC Darts Live integration.

export interface HassEntity {
  entity_id: string;
  state: string;
  attributes: Record<string, unknown>;
  last_changed: string;
  last_updated: string;
}

export interface HomeAssistant {
  states: Record<string, HassEntity | undefined>;
  locale?: { language: string; time_zone?: string };
  language?: string;
  config: { time_zone: string };
}

export interface LovelaceCardConfig {
  type: string;
  title?: string;
  live_entity?: string;
  current_entity?: string;
  schedule_entity?: string;
  results_entity?: string;
  api_entity?: string;
  update_entity?: string;
  show_stats?: boolean;
  show_set_board?: boolean;
  show_schedule?: boolean;
  show_results?: boolean;
  show_photos?: boolean;
  show_last_visits?: boolean;
  max_matches?: number;
  max_schedule?: number;
  max_results?: number;
  highlight_favorites?: boolean;
  favorites_only?: boolean;
}

export type Side = "home" | "away";

export interface PlayerAttr {
  name: string;
  country: string | null;
  photo?: string | null;
  favorite?: boolean;
}

export interface SetAttr {
  set: number;
  home: number | null;
  away: number | null;
  complete: boolean | null;
}

export interface SideStatsAttr {
  average: number | null;
  "180s": number | null;
  "140_plus": number | null;
  "100_plus": number | null;
  checkout_100_plus: number | null;
  high_checkout: number | null;
  checkout_percentage: number | null;
}

export interface VisitAttr {
  set: number | null;
  leg: number | null;
  visit: number | null;
  side: Side | null;
  score: number | null;
  darts: number | null;
  home_remaining: number | null;
  away_remaining: number | null;
  checkout: boolean;
}

export interface MatchAttr {
  id: string;
  status: "live" | "scheduled" | "finished" | "unknown";
  competition: string;
  round: string | null;
  start: string | null;
  format: "sets" | "legs" | "unknown";
  best_of_sets: number | null;
  best_of_legs: number | null;
  sets_to_win: number | null;
  legs_to_win: number | null;
  home: PlayerAttr;
  away: PlayerAttr;
  home_score: number | null;
  away_score: number | null;
  home_sets: number | null;
  away_sets: number | null;
  home_legs: number | null;
  away_legs: number | null;
  winner?: string | null;
  winner_side?: Side | null;
  current_set?: number | null;
  current_leg?: number | null;
  home_remaining?: number | null;
  away_remaining?: number | null;
  home_last_visit?: number | null;
  away_last_visit?: number | null;
  leg_complete?: boolean | null;
  visits_behind?: boolean | null;
  set_board?: SetAttr[];
  stats?: { home: SideStatsAttr; away: SideStatsAttr };
  next_thrower_estimate?: Side | null;
  visits?: VisitAttr[];
}
