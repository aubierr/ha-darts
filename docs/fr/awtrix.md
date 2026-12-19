# Afficher les scores sur AWTRIX NG (Ulanzi TC001)

*[English](../en/awtrix.md)*

AWTRIX est **facultatif** : l'intégration n'en dépend pas. Les exemples
ci-dessous pilotent un Ulanzi TC001 sous firmware
[AWTRIX NG](https://blueforcer.github.io/awtrix-ng/) via l'intégration MQTT de
Home Assistant, à partir des seules entités et événements de PDC Darts Live.

Vérifié le 19 décembre 2026 avec la documentation AWTRIX NG (référence ESP32 :
*MQTT*, *Payload*, *Migrating from AWTRIX 3*).

## Ce qui est affiché

| Élément AWTRIX | Contenu | Source |
|---|---|---|
| app `darts_match` | `GERWEN v MARQUES` (dernier mot de chaque nom) | `sensor.pdc_darts_current_match` |
| app `darts_sets` | `GER 1-0 MAR` (matchs en sets uniquement) | `home_sets` / `away_sets` |
| app `darts_legs` | `L 2-2  202/301` (legs et points restants) | `home_legs`, `home_remaining`… |
| notification `darts180` | `180! LITTLER` aux couleurs arc-en-ciel | événement `pdc_darts_180` |
| notification `darts_result` | `LUKE LITTLER  3-1` | événement `pdc_darts_match_ended` |

Les apps sont supprimées automatiquement quand aucun match suivi n'est en
direct. Elles sont envoyées avec `lifetimeMs: 180000` et
`lifetimeExpiry: "mark"` : si Home Assistant cesse de les mettre à jour
pendant 3 minutes, AWTRIX NG conserve l'app mais l'entoure d'un fin cadre
rouge sombre. Un score obsolète est donc visible directement sur l'horloge.

## Se caler sur la télé

L'intégration suit la salle avec quelques secondes de retard (environ 2 à
6 s), ce qui est souvent **en avance** sur la télé ou le stream : l'horloge
pourrait afficher « 180! » avant que la fléchette n'arrive à l'écran.

Le package crée le réglage `input_number.pdc_darts_tv_delay` (« Darts: TV
delay », 0 à 120 s). Mettez-y votre décalage télé : le score, les 180 et le
résultat sont alors affichés d'autant plus tard. Le temps déjà passé en file
d'attente est déduit, donc plusieurs événements rapprochés ne cumulent pas
leurs délais.

Pour mesurer le décalage : laissez le réglage à 0, notez l'écart entre
l'affichage d'un score sur l'horloge et sa mise à jour à l'écran, sur
quelques volées, et gardez la plus petite valeur (mieux vaut un peu tôt
qu'en retard).

## Installation

1. Connecter l'horloge au broker MQTT (interface web AWTRIX NG → MQTT) et
   noter son **préfixe** (par défaut l'identifiant de l'appareil).
2. Vérifier que l'intégration MQTT de Home Assistant utilise le même broker.
3. Activer les packages dans `configuration.yaml` :

   ```yaml
   homeassistant:
     packages: !include_dir_named packages
   ```

4. Copier [`examples/awtrix_ng_package.yaml`](../../examples/awtrix_ng_package.yaml)
   dans `<config>/packages/pdc_darts_awtrix.yaml` et remplacer chaque
   `awtrixNG` par votre préfixe.
5. Facultatif : envoyer une icône sur l'horloge (`/ICONS/<id>.gif`, par
   exemple dessinée avec l'éditeur *Studio* lié depuis la page d'accueil
   d'AWTRIX NG) et renseigner `icon: "<id>"` dans le script.
6. Redémarrer Home Assistant (ou recharger scripts et automatisations).

## Topics et clés utilisés

| Usage | Topic | Contenu |
|---|---|---|
| créer / mettre à jour une app | `<prefix>/cmd/apps/pushed/<nom>` | JSON de l'app |
| supprimer une app | `<prefix>/cmd/apps/pushed/<nom>` | vide |
| notification | `<prefix>/cmd/notify` | JSON de la notification |
| fermer une notification nommée | `<prefix>/cmd/notify/dismiss/<nom>` | ignoré |

Clés : `text` (texte ou liste de `{"text","color"}`), `textAlign`, `icon`,
`durationMs`, `lifetimeMs`, `lifetimeExpiry`, `palette` + `textColor:
"palette"` (arc-en-ciel), `name`, `stack`. AWTRIX NG répond sur
`<topic>/result` (`{"ok":true}` en cas de succès) et **refuse les clés
inconnues** : n'utilisez pas les clés AWTRIX 3 (`color`, `duration`,
`lifetime`, `rainbow`…).

## HTTP au lieu de MQTT

```yaml
rest_command:
  awtrix_darts_app:
    url: "http://<ip-horloge>/api/v1/apps/pushed/{{ name }}"
    method: PUT
    content_type: application/json
    payload: "{{ payload }}"
  awtrix_darts_app_delete:
    url: "http://<ip-horloge>/api/v1/apps/{{ name }}"
    method: DELETE
  awtrix_darts_notify:
    url: "http://<ip-horloge>/api/v1/notifications"
    method: POST
    content_type: application/json
    payload: "{{ payload }}"
```

En HTTP, un corps vide ne supprime **pas** une app : utilisez la commande
`DELETE`.

## Encore sous AWTRIX 3 ?

Les topics et clés diffèrent : `<prefix>/custom/<nom>` au lieu de
`<prefix>/cmd/apps/pushed/<nom>`, `<prefix>/notify` au lieu de
`<prefix>/cmd/notify`, `color` au lieu de `textColor`, `duration` / `lifetime`
en **secondes** au lieu de `durationMs` / `lifetimeMs`, `lifetimeMode: 1` au
lieu de `lifetimeExpiry: "mark"`, `rainbow: true` au lieu de la palette.
Adaptez le package ou mettez à jour le firmware.

## Charge

Les apps sont mises à jour à chaque changement de l'entité du match en cours
(au plus une fois par actualisation de l'intégration, 30 s par défaut en
direct). Rien n'est envoyé hors match, hormis la suppression des apps.
