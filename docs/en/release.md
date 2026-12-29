# Publishing and updating

*[Français](../fr/release.md)*

## Before the first publication

1. If you fork the project, replace `aubierr/ha-darts` with your own repository in:
   `manifest.json` (`codeowners`, `documentation`, `issue_tracker`),
   `const.py` (`PROJECT_URL`, used in the User-Agent), both READMEs.
2. Re-read the data-source warning in the README. The DartScores endpoints are
   undocumented; ask the site owner for permission before advertising the
   integration publicly.
3. Create the repository on GitHub and push:

   ```powershell
   git init -b main
   git add .
   git commit -m "Initial release 0.1.0"
   git remote add origin https://github.com/aubierr/ha-darts.git
   git push -u origin main
   ```

4. In the repository settings, add a description and the topics
   `home-assistant`, `hacs`, `darts`. HACS requires a description.
5. Check that the **CI** and **Validate** (hassfest + HACS) workflows are green.

## Releasing a version (SemVer)

- `PATCH` (0.1.1): fixes only. `MINOR` (0.2.0): new backwards-compatible
  features. `MAJOR` (1.0.0): breaking changes (renamed entities, removed
  options, changed event payloads).

1. Update the version in **four** places (the release workflow checks that
   they match the tag):
   - `custom_components/pdc_darts/manifest.json` → `version`
   - `custom_components/pdc_darts/const.py` → `VERSION`
   - `lovelace-card/package.json` → `version`
   - `lovelace-card/src/pdc-darts-card.ts` → `CARD_VERSION`
   (also `pyproject.toml` → `version`).
2. Rebuild the card so the bundled copy is current:

   ```powershell
   cd lovelace-card; npm ci; npm run build; cd ..
   ```

3. Move the `[Unreleased]` entries of `CHANGELOG.md` under the new version.
4. Commit, push, then push the tag:

   ```powershell
   git tag vX.Y.Z
   git push origin vX.Y.Z
   ```

   The tag runs `release.yml`, which runs the CI and Validate checks, then
   publishes the GitHub release with the notes from `CHANGELOG.md`,
   `pdc_darts.zip` (used by HACS, `zip_release`) and `pdc-darts-card.js`.
   Do not create the release by hand.

HACS users are offered the update automatically; manual users replace the
`custom_components/pdc_darts` folder with the content of the new zip and
restart Home Assistant.

## Publishing the card separately (optional)

The card is bundled with the integration and loaded automatically, so a
separate distribution is not needed. To also offer it as a HACS *Dashboard*
(plugin) repository:

1. Create a new repository with the content of `lovelace-card/` at its root
   (it already contains `hacs.json` with `filename: pdc-darts-card.js`).
2. Attach `dist/pdc-darts-card.js` to each of its GitHub releases.
3. Users install it in HACS → *Dashboard*; the card defines itself only once,
   so having both the bundled and the HACS copy does no harm.

## If the provider changes

1. Download diagnostics and save a raw response of
   `https://dartscores.co.uk/api/live.php` as a new fixture.
2. Adapt `api/dartscores.py` (parsing only), add a test, release a PATCH.
3. To switch provider, implement `api/base.py:DartsDataProvider` in a new
   module and instantiate it in `__init__.py`; entities, events and the card do
   not change.
