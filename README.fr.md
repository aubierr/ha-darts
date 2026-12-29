# PDC Darts Live pour Home Assistant

*[English version](README.md)*

[![Ouvrir dans le Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=aubierr&repository=ha-darts&category=integration)
[![Ouvrir dans HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=aubierr&repository=ha-darts&category=integration)
[![Ajouter l'intégration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=pdc_darts)

Suivez les fléchettes professionnelles (PDC) en direct dans Home Assistant :
scores en sets et en legs, points restants, dernières volées, statistiques,
programme et résultats du jour, événements pour vos automatisations, carte
Lovelace dédiée et exemples AWTRIX NG.

- Configuration 100 % graphique (config flow + options), aucun YAML.
- Une seule requête partagée par toutes les entités, actualisation adaptative,
  temporisation progressive en cas d'erreur.
- Compatible avec les compétitions en sets (Championnat du monde…) et en legs
  (Players Championship, European Tour, soirées de Premier League…).
- Aucun abonnement, aucun compte, aucune clé d'API.

<p align="center">
  <img src="docs/images/card-mobile-fr.png" width="300" alt="pdc-darts-card en français, largeur smartphone">
  <img src="docs/images/card-dark.png" width="400" alt="pdc-darts-card, thème sombre">
</p>
<p align="center"><sub>La carte <code>pdc-darts-card</code> fournie : version française sur smartphone et thème sombre (données d'exemple).</sub></p>

> **Important - source des données.** Les données proviennent de deux
> endpoints JSON *non documentés* de [DartScores.co.uk](https://dartscores.co.uk).
> Ce n'est pas une API officielle : ils peuvent changer ou disparaître sans
> préavis, et les conditions d'utilisation du site ne mentionnent pas leur
> réutilisation (vérifié le 19 décembre 2026). Ce projet n'est affilié ni à
> DartScores.co.uk ni à la PDC. Gardez des intervalles raisonnables, ne
> redistribuez pas les données et contactez le propriétaire du site avant toute
> utilisation publique ou commerciale. L'intégration ne contourne aucune
> protection : un HTTP 403 ou 429 la fait patienter.

## Installation

Nécessite Home Assistant **2026.10** ou plus récent.

<!-- ha-marketplace:exclude-start -->
### Marketplace (Home Assistant 2026.11 ou plus récent)

Cliquer sur le bouton *Ouvrir dans le Marketplace* ci-dessus, installer
**PDC Darts Live**, redémarrer Home Assistant, puis *Ajouter l'intégration*.

### HACS (versions plus anciennes)

En un clic : le bouton *Ouvrir dans HACS* ci-dessus, puis *Ajouter l'intégration*. Ou à la main :

1. HACS → ⋮ → *Dépôts personnalisés* → ajouter `https://github.com/aubierr/ha-darts`,
   type **Intégration**.
2. Installer **PDC Darts Live** puis redémarrer Home Assistant.
3. *Paramètres → Appareils et services → Ajouter une intégration → PDC Darts Live*.

### Installation manuelle

1. Télécharger `pdc_darts.zip` depuis la dernière
   [release](https://github.com/aubierr/ha-darts/releases) (ou copier
   `custom_components/pdc_darts` depuis ce dépôt).
2. Extraire dans `<config>/custom_components/pdc_darts/` de sorte que
   `<config>/custom_components/pdc_darts/manifest.json` existe.
3. Redémarrer Home Assistant puis ajouter l'intégration depuis l'interface.

<!-- ha-marketplace:exclude-end -->

La carte Lovelace est fournie avec l'intégration, qui la sert et la charge
automatiquement : rien d'autre à installer.

## Configuration

Lors de l'ajout, l'intégration interroge le fournisseur, liste les compétitions
du jour et les joueurs de l'annuaire DartScores.co.uk, et vous laisse choisir
quoi suivre. *Configurer* (options) ouvre ensuite un menu :

- **Ajouter ou retirer des joueurs favoris (photos) :** une grille de cartes
  joueur avec photo, pays et classement PDC, les mieux classés d'abord, plus
  une case *Rechercher un autre joueur* (nom ou pays). Choisissez un joueur
  et validez : la grille revient pour le suivant, jusqu'à *Enregistrer et
  fermer*. Vos favoris (★) sont en tête de grille : choisissez-en un pour le
  retirer. (Home Assistant n'affiche les images que pour un choix unique,
  d'où un joueur par validation.)
- **Réglages :** toutes les options ci-dessous.

La liste des joueurs vient de la page publique `/players` de DartScores.co.uk
(lue au plus une fois par jour, seulement quand les options sont ouvertes, et
conservée hors ligne), complétée par les joueurs vus dans les matchs. Tout
autre nom peut être saisi dans *Réglages → Joueurs favoris*.

| Option | Défaut | Description |
|---|---|---|
| Compétitions suivies | toutes | Une valeur correspond à toute compétition dont le nom la contient (`Players Championship` couvre `Players Championship 34`). La liste propose les compétitions du jour et toutes celles des pages `/events` et `/past-tournaments` de DartScores (éditions regroupées) ; on peut aussi en saisir d'autres. |
| Joueurs favoris | aucun | Noms complets, avec le pays dans la liste. Leurs matchs passent en premier et déclenchent `pdc_darts_favorite_won`. |
| Uniquement les favoris | non | Ignore les autres matchs si des favoris sont définis. |
| Intervalle en direct | 3 s | Pendant un match suivi en cours. |
| Intervalle match imminent | 30 s | Dès 20 min avant un match programmé (et tant qu'il est en retard). |
| Intervalle sans match en cours | 300 s | Jour de compétition, rien en direct. |
| Intervalle hors compétition | 1800 s | Rien aujourd'hui. |
| Statistiques détaillées | oui | Historique des volées via l'endpoint détaillé (seulement pour les matchs en direct dont les volées ont changé). |
| Événements | oui | Déclenche des événements Home Assistant. |
| Photos des joueurs | non | Expose les URL des photos (hébergées par un tiers : vérifiez les droits avant un affichage public). |
| Résultats / prochains matchs conservés | 10 / 10 | Taille des listes en attributs. |

## Entités

Toutes les entités appartiennent à un appareil de service *PDC Darts*. Les
identifiants sont stables et indépendants de la langue.

| Entité | État | Attributs principaux |
|---|---|---|
| `sensor.pdc_darts_live_matches` | nombre de matchs suivis en direct | `matches` (tous les matchs en direct), `untracked_live`, `stale`, `provider_delayed` |
| `sensor.pdc_darts_current_match` | `Joueur A vs Joueur B` du match prioritaire (favoris d'abord) | match complet : scores, `set_board`, points restants, dernières volées, `stats`, `visits` (12 dernières), `legs_history`, `next_thrower_estimate`, `other_live_matches` |
| `sensor.pdc_darts_current_tournament` | compétition du match en cours / suivant / dernier | `round`, `event_url`, `competitions_today` |
| `sensor.pdc_darts_sets` | `2-1` (matchs en sets uniquement) | `home_sets`, `away_sets`, `best_of_sets`, `sets_to_win`, `current_set`, `set_board` |
| `sensor.pdc_darts_legs` | `3-2` (legs du set en cours, ou du match au format legs) | `scope` (`set`/`match`), `legs_to_win`, points restants, dernières volées |
| `sensor.pdc_darts_next_match` | heure de début (horodatage) | joueurs, compétition, tour, format |
| `sensor.pdc_darts_last_result` | `Joueur A 3-1 Joueur B` | match complet dont `winner` |
| `sensor.pdc_darts_today_schedule` | nombre de matchs à venir | `matches` |
| `sensor.pdc_darts_today_results` | nombre de résultats | `matches` |
| `sensor.pdc_darts_last_update` | horodatage du fournisseur | `stale`, `provider_delayed`, `provider_version` |
| `sensor.pdc_darts_api_status` | `ok`, `delayed`, `timeout`, `connection_error`, `server_error`, `forbidden`, `rate_limited`, `invalid_response`… | `consecutive_errors`, `last_error`, `retry_after`, `refresh_mode`, `refresh_interval` |
| `binary_sensor.pdc_darts_live` | actif pendant un match suivi | `match_ids` |
| `binary_sensor.pdc_darts_api_available` | connectivité | `status` |
| `calendar.pdc_darts_matches` | allumé pendant un match suivi | matchs suivis du jour en événements de calendrier (★ pour les favoris) ; heures de fin estimées |

- Les matchs simultanés sont tous dans `sensor.pdc_darts_live_matches` →
  `matches` ; aucune entité n'est créée par match, rien ne s'accumule.
- Une donnée inconnue vaut `null` / *inconnu*, jamais `0`.
- « Aucun match en cours » (`binary_sensor.pdc_darts_live` éteint, API
  disponible) est distinct d'un « problème d'API »
  (`binary_sensor.pdc_darts_api_available` éteint).
- Les attributs volumineux ou très changeants sont exclus du Recorder. Pour
  alléger encore la base :

  ```yaml
  recorder:
    exclude:
      entity_globs:
        - sensor.pdc_darts_current_match
        - sensor.pdc_darts_live_matches
  ```

## Événements

Chaque événement contient : `match_id`, `competition`, `round`, `format`,
`status`, `home`, `away`, `home_score`, `away_score`, `home_sets`, `away_sets`,
`home_legs`, `away_legs`, `best_of_sets`, `best_of_legs`, `favorite` (un
joueur favori est dans le match). Les événements liés à un joueur (`leg_won`,
`set_won`, `180`) portent aussi `player_favorite`.

| Événement | Données supplémentaires |
|---|---|
| `pdc_darts_match_started` | - |
| `pdc_darts_match_ended` | `winner`, `winner_side`, `loser` |
| `pdc_darts_score_changed` | - (émis avec un leg/set remporté) |
| `pdc_darts_leg_won` | `side`, `player`, `set` (null au format legs), `leg`, `legs_won` |
| `pdc_darts_set_won` | `side`, `player`, `sets_won` |
| `pdc_darts_180` | `side`, `player`, `count` (nombre de 180 du joueur dans le match) |
| `pdc_darts_favorite_won` | comme `match_ended` + `player` |
| `pdc_darts_api_unavailable` | `provider`, `status`, `error`, `retry_in` |
| `pdc_darts_api_restored` | `provider`, `last_error` |

Pas de doublon après un redémarrage, un rechargement ou une reconnexion : le
dernier état connu de chaque match suivi est enregistré, seules les
progressions déclenchent un événement, et les corrections du fournisseur
(score qui recule) sont silencieuses. Une première installation ne déclenche
rien pour les matchs déjà commencés.

Exemples : [examples/automations.yaml](examples/automations.yaml).

## Blueprints

Automatisations prêtes à l'emploi, importées en un clic :

| Blueprint | Import |
|---|---|
| **Notifications** sur le téléphone (application Companion) : début de match, set remporté, 180, résultat final, victoire d'un favori, fournisseur indisponible/rétabli. En français ou en anglais, favoris uniquement ou tous les matchs. | [![Importer le blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Faubierr%2Fha-darts%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fpdc_darts%2Fnotifications.yaml) |
| **Actions sur les événements de match** : lancez vos propres actions (lumières, son, AWTRIX, TTS…) sur un 180, un leg, un set, un début/une fin de match ou une victoire de favori, éventuellement seulement quand un favori marque. | [![Importer le blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Faubierr%2Fha-darts%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fpdc_darts%2Fevent_actions.yaml) |

Les deux ont un réglage **Décalage télé** (0 à 120 s) pour caler les
événements sur la télé ou le stream, souvent quelques secondes en retard sur
l'intégration.

Fichiers : [blueprints/automation/pdc_darts](blueprints/automation/pdc_darts).

## Carte Lovelace

```yaml
type: custom:pdc-darts-card
title: PDC Darts
```

<img src="docs/images/card-light.png" width="300" align="right" alt="pdc-darts-card, thème clair">

La carte dispose d'un éditeur graphique et respecte les thèmes clairs et
sombres. Options des favoris : `highlight_favorites` (★ et liseré sur les
matchs des favoris, activé par défaut) et `favorites_only` (masque les autres
matchs). Voir [examples/dashboard.yaml](examples/dashboard.yaml) et
[lovelace-card/README.md](lovelace-card/README.md).

## AWTRIX NG

Facultatif. Exemples pour un Ulanzi TC001 sous AWTRIX NG (MQTT) : match en
cours, sets, legs, notification de 180, résultat final. Voir
[docs/fr/awtrix.md](docs/fr/awtrix.md).

## Actualisation et erreurs

- Un seul coordinateur effectue toutes les requêtes.
- L'intervalle dépend de la situation (direct / imminent / sans match /
  hors compétition) et ne dépasse jamais le début du prochain match.
- L'endpoint détaillé n'est appelé que pour les matchs suivis en direct dont le
  nombre de volées a changé, 4 au maximum par cycle.
- Erreurs : temporisation exponentielle (jusqu'à 30 min), respect de
  `Retry-After`, au moins 30 min après un 403. Les dernières données valides
  sont conservées 10 minutes (marquées `stale`), puis les entités deviennent
  indisponibles, sauf les entités d'état de l'API.

## Limites

- **Joueur au lancer :** non publié par le fournisseur.
  `next_thrower_estimate` est une estimation (adversaire de la dernière volée),
  non fournie quand le fournisseur signale des volées en retard.
- **Compétitions :** le fournisseur n'expose actuellement que la série `pdc` ;
  les compétitions sont détectées dans les données. Une compétition absente
  chez le fournisseur ne peut pas être suivie.
- **Format legs :** structure vérifiée sur des données détaillées réelles de
  Players Championship ; aucun match au format legs n'était en direct pendant
  le développement, le flux en direct de ce format a donc été reproduit à
  partir de la structure observée.
- **Programme :** uniquement celui du jour (journée britannique).
- **% de checkout :** disponible dans le flux en direct uniquement.
- **Photos :** hébergées par un tiers, droits inconnus, désactivées par défaut
  dans les entités. La grille des favoris des options les affiche seulement
  dans votre navigateur (rien n'est enregistré).
- **Calendrier :** uniquement le jour même (le fournisseur ne publie rien
  au-delà), avec des heures de fin estimées (le fournisseur n'en donne pas).
- **Liste des compétitions :** lue dans les pages HTML `/events` et
  `/past-tournaments` ; si elles changent, la liste se rabat sur les
  compétitions vues dans les matchs et la saisie libre.
- **Annuaire des joueurs :** DartScores n'a pas d'API de joueurs ; l'annuaire
  est lu dans sa page HTML `/players` (180 joueurs classés, environ 640 au
  total : l'index A–Z du site s'arrête à P). Si la page change, le choix se
  rabat sur les joueurs vus dans les matchs et la saisie libre.
- **Logos des compétitions :** indisponibles. Le fournisseur n'en publie aucun
  et les logos PDC sont des marques que l'intégration ne redistribue pas. Les
  compétitions sont un choix multiple, et Home Assistant n'affiche pas
  d'images dans ces listes.
- **Grille de photos :** elle s'appuie sur l'affichage *box* du frontend de
  Home Assistant, que le backend ne propose pas officiellement aux
  intégrations. Un frontend qui ne l'a pas affiche une simple liste.

## Dépannage

| Symptôme | À vérifier |
|---|---|
| L'ajout échoue (*connexion impossible*) | Internet / DNS depuis Home Assistant ; ouvrir `https://dartscores.co.uk/api/live.php` depuis l'hôte. |
| `api_status` = `forbidden` | Accès refusé par le fournisseur. L'intégration attend ≥ 30 min. Augmentez les intervalles ; ne tentez pas de contourner. |
| `api_status` = `rate_limited` | Trop de requêtes : augmentez les intervalles. |
| `api_status` = `invalid_response` | Le format a probablement changé : ouvrez un ticket avec les diagnostics. |
| Bandeau « retardées » / « obsolètes » | Données du fournisseur en retard ; rien à faire. |
| Compétition absente | Option *Compétitions suivies* (vide = toutes) et présence sur DartScores. |
| Pas d'événement | Option *Événements* activée ; match suivi ; rien au premier cycle après installation. |
| Erreur de carte *Custom element doesn't exist: pdc-darts-card* (après une installation ou une mise à jour) | Redémarrez Home Assistant, puis forcez le rechargement de la page (Ctrl+F5 / Cmd+Maj+R) ou réinitialisez le cache du frontend dans les paramètres de l'application Companion. Le navigateur garde l'ancienne page. Si l'erreur persiste, ouvrez `http://<votre-HA>:8123/pdc_darts_static/pdc-darts-card.js` : une erreur 404 signifie que l'intégration ne s'est pas chargée. |

Téléchargez les diagnostics depuis la page de l'intégration (les favoris sont
masqués) et activez les journaux de débogage :

```yaml
logger:
  logs:
    custom_components.pdc_darts: debug
```

## Développement et publication

Voir la section *Development* du [README anglais](README.md#development) et
[docs/fr/release.md](docs/fr/release.md).

## Licence

MIT pour le code original de ce dépôt ([LICENSE](LICENSE)). Aucun droit n'est
revendiqué sur les données, noms ou photos fournis par des tiers.
