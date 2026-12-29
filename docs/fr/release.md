# Publication et mise à jour

*[English](../en/release.md)*

## Avant la première publication

1. En cas de fork, remplacer `aubierr/ha-darts` par votre dépôt dans : `manifest.json`
   (`codeowners`, `documentation`, `issue_tracker`), `const.py`
   (`PROJECT_URL`, utilisé dans le User-Agent) et les deux README.
2. Relire l'avertissement sur la source de données. Les endpoints DartScores ne
   sont pas documentés : demandez l'autorisation du propriétaire du site avant
   de promouvoir publiquement l'intégration.
3. Créer le dépôt GitHub et pousser :

   ```powershell
   git init -b main
   git add .
   git commit -m "Initial release 0.1.0"
   git remote add origin https://github.com/aubierr/ha-darts.git
   git push -u origin main
   ```

4. Dans les paramètres du dépôt, ajouter une description (exigée par HACS) et
   les topics `home-assistant`, `hacs`, `darts`.
5. Vérifier que les workflows **CI** et **Validate** (hassfest + HACS) sont verts.

## Publier une version (SemVer)

- `PATCH` (0.1.1) : corrections. `MINOR` (0.2.0) : nouveautés compatibles.
  `MAJOR` (1.0.0) : changements incompatibles (entités renommées, options
  supprimées, contenu d'événements modifié).

1. Mettre à jour la version à **quatre** endroits (le workflow de release
   vérifie qu'ils correspondent au tag) :
   - `custom_components/pdc_darts/manifest.json` → `version`
   - `custom_components/pdc_darts/const.py` → `VERSION`
   - `lovelace-card/package.json` → `version`
   - `lovelace-card/src/pdc-darts-card.ts` → `CARD_VERSION`
   (ainsi que `pyproject.toml` → `version`).
2. Recompiler la carte pour mettre à jour la copie intégrée :

   ```powershell
   cd lovelace-card; npm ci; npm run build; cd ..
   ```

3. Déplacer les entrées `[Unreleased]` du `CHANGELOG.md` sous la nouvelle version.
4. Commiter, pousser, puis pousser le tag :

   ```powershell
   git tag vX.Y.Z
   git push origin vX.Y.Z
   ```

   Le tag lance `release.yml`, qui exécute les vérifications CI et Validate,
   puis publie la release GitHub avec les notes du `CHANGELOG.md`,
   `pdc_darts.zip` (utilisé par HACS, `zip_release`) et `pdc-darts-card.js`.
   Ne pas créer la release à la main.

Les utilisateurs HACS se voient proposer la mise à jour ; en installation
manuelle, remplacer le dossier `custom_components/pdc_darts` par le contenu
du nouveau zip puis redémarrer Home Assistant.

## Distribuer la carte séparément (facultatif)

La carte est intégrée et chargée automatiquement : une distribution séparée
n'est pas nécessaire. Pour la proposer aussi comme dépôt HACS *Dashboard* :

1. Créer un dépôt contenant `lovelace-card/` à sa racine (le `hacs.json` avec
   `filename: pdc-darts-card.js` est déjà présent).
2. Joindre `dist/pdc-darts-card.js` à chaque release GitHub.
3. Les deux copies peuvent coexister : la carte ne se déclare qu'une fois.

## Si le fournisseur change

1. Télécharger les diagnostics et enregistrer une réponse brute de
   `https://dartscores.co.uk/api/live.php` comme nouvelle fixture.
2. Adapter `api/dartscores.py` (parsing uniquement), ajouter un test, publier
   une version PATCH.
3. Pour changer de fournisseur, implémenter `api/base.py:DartsDataProvider`
   dans un nouveau module et l'instancier dans `__init__.py` ; entités,
   événements et carte restent inchangés.
