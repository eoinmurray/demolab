# Installing and updating Demolab

A Demolab release contains the replaceable `demolab/` tree. It requires uv and Git. The publisher and docs share a locked Python environment.
Pinglab-specific experiment storage and compute providers are separate integrations.

## Migrating to Demolab 8

1. The homepage entry is now `index.html` rendered with Jinja2. If your
   project uses a custom `index.astro`, preserve it. Before switching versions,
   port a **copy** to a separate directory using the [homepage guide](templates/html-homepage/README.md).
   Point `publishing.homepage` at that directory once you have approval to migrate.
   The installer refuses an incompatible homepage and rolls back. Projects
   using the default starter need no homepage changes.
2. Replace the project’s Pages workflow with the new Python workflow when
   upgrading, preserving local settings. Older vendored revisions need their
   own matching toolchain for rollback. Existing report HTML and assets remain
   valid, and the YAML configuration still uses schema version 1.

## Managed installation

Follow the [agent instructions](https://demolab.eoinmurray.info/AGENTS.md).
The [installer](tools/install.py) verifies the latest stable archive, installs
it into the ignored `.demolab/` and records file hashes there. A fresh clone
gets the latest stable version. Existing installations update only on request.
Report snapshots retain their own versions. No global installation is used.

CI tests both targets. The installer validates host configuration and builds a
temporary empty catalogue. It leaves host builds alone. A failed verification
restores the prior installation and integration files. Successful upgrades
retain the previous directory in the Git metadata directory at the printed
path. After checking your project, remove that backup when no longer needed.
For manual rollback move the new installation aside and restore the whole
backup as `.demolab/`. Keep customisations outside the managed tree.

## Updating existing template instances

“Update Demolab” updates the platform only. Everything created from a template
belongs to the project, including copied styles, scripts and assets. Only
upgrade instances the user explicitly selects. “Update my slides to the latest
template” leaves the companion article and other decks alone.

1. Identify the selected files, their dependencies and their original template
   version if known. Read the target guide and release notes. Save a recoverable
   copy outside the working tree, including uncommitted changes, untracked files
   and custom assets. Leave scientific data in place.
2. Compare the original starter, the user's current copy and the new starter
   side by side. Generate starters in temporary directories. Apply only relevant
   upstream changes to the user's copy. Never regenerate over it. If the original
   is unavailable, treat existing differences as intentional and port only
   changes you can verify independently.
3. Preserve content, ordering, metadata, links, figures, custom styling,
   components, scripts and behaviour, including deliberate removals. For example,
   apply a navigation fix without replacing a custom slide footer or restoring a
   deleted logo. If changes overlap, preserve the user's version and ask only
   when a specific conflict blocks the requested upgrade.
4. Keep evidence, experiment logic, parameters and results intact. Do not rerun
   scientific stages. Retain report version labels for partial fixes. For a full
   asset upgrade, update the design snapshot, HTML meta tag and visible version
   together only when the corresponding assets have been migrated.
5. Review the diff against the saved copy, check content and custom features,
   and run the target's validation and preview or export checks. If verification
   fails, undo only your migration edits. Report what changed, what was preserved,
   any skipped changes and the backup location.

## Manual installation and legacy upgrades

The remaining steps describe vendored installations. For a managed project,
substitute `.demolab/` for platform paths in command examples.

### Before replacing anything

1. Read `demolab/VERSION`, the target release notes and its CHANGELOG. Use the
   newest compatible stable release from https://github.com/eoinmurray/demolab/releases
   tagged `demolab-vX.Y.Z`. Require an explicit decision before a major upgrade.
   Repository configuration uses a separate schema version.
2. Inspect `git status --short --untracked-files=all -- demolab` and compare
   with the original installed release for committed customisations. Preserve
   local edits before replacing anything. Checkpoint the current configuration,
   homepage and reports, including untracked files. Record their hashes.
3. Download the named Demolab archive and its checksum from that release into
   a separate temporary directory. Verify with
   `shasum -a 256 -c demolab-X.Y.Z.tar.gz.sha256`. Compare with the published
   checksum. Stop on mismatch. Use a trusted release source.
4. Inspect the archive with `tar -tzf demolab-X.Y.Z.tar.gz`. Extract into an empty
   directory. Confirm a single Demolab tree and matching VERSION. Review the
   incoming UPDATE.md before following version-specific instructions.

## Install, verify and roll back

1. Stop local servers. Move the old Demolab directory to a separate backup
   outside the checkout. Move the verified Demolab into its place. Never extract
   over the existing installation. Keep the backup until verification is complete.
2. Preserve the user homepage, configuration, experiments, reports and workflow
   files. Apply only explicitly selected migrations. Compare the installed
   workflow with `demolab/publishing/workflows/reports-pages.yml` separately.
3. Run the following in the repository root. For a fresh repository create a
   `demolab.yaml` containing `schema_version: 1` first.

```sh
uv run --locked --project demolab/publishing --group test python -m unittest discover -s demolab/docs
uv run --locked --project demolab/publishing python -m unittest discover -s demolab/publishing
uv run --locked --project demolab/publishing demolab/publishing/build.py
uv run --locked --project demolab/publishing demolab/publishing/serve.py preview --no-build
```

4. Check the homepage, report links and assets. Verify user file hashes and
   inspect the diff. Existing report versions must remain pinned. Never rerun
   scientific stages or refresh report assets during an update.
5. On failure stop the preview, move the failed installation aside, restore
   the backup and any explicitly migrated settings, then rebuild and retest.
   Do not publish a failed upgrade.

## Migration from System to Demolab 7

1. Back up the current checkout including untracked files. Use the existing
   `system/VERSION` for the preflight check. Historical releases retain their
   `system-vX.Y.Z` tags. Stop both development servers.
2. Check for the older Typst-based `demolab-cli`. It treats `demolab.yaml` as
   a project marker. Retire that dependency or isolate the legacy project
   before creating the new configuration. Never overwrite an existing
   `demolab/` directory or `demolab.yaml`.
3. Move the old `system/` tree to the backup and install the verified
   `demolab/` tree. Rename the repository’s `system.yaml` to `demolab.yaml`
   without changing schema version 1. Update instructions, scripts and CI
   paths. The publisher warns on the old filename and requires an explicit
   `--config` if both exist. The plot generator accepts `--demolab` in place
   of the deprecated `--system` argument.
4. Keep historical report files as shipped. The checker accepts both
   generations and rejects inconsistent pins. Version 7 writes
   `demolab_version` and `demolab-version`. The publication/v1 catalogue
   also supplies `system_version` at both levels for existing homepages.
5. Follow the frozen install and verification steps above. Rebuild generated
   output and check the original URLs. To roll back, move the new platform
   aside, restore the original directory, configuration, workflows and
   dependency files, then reinstall and rebuild from the backup.

## Migration to version 5

1. Before replacing a customised publisher, preserve its homepage and public
   assets. Copy the new homepage starter outside system and port local changes
   using the catalogue property described in templates/html-homepage/README.md.
   Set `publishing.homepage` to that directory. The default starter works
   without configuration.
2. Update report links from `/reports/<id>/` to `/<id>/`. Rename a report
   called `assets` before building. Use publishing.redirects for legacy links.
3. Change documentation commands from system/site to system/docs.
4. Rebuild static output. Do not reuse pre-v5 preview artifacts.

## Release maintainers

Run the Package Demolab workflow to test the tracked tree. For a release, tag
the tested revision as demolab-vX.Y.Z matching VERSION. The tag workflow verifies
the archive in isolation. Attach the archive and SHA-256 file from the workflow
artifact to the matching GitHub Release along with this version's CHANGELOG
entry, migration instructions and supported schema versions. Verify both
attachments before publishing. The automatic repository source downloads
contain unrelated research and are unsuitable for Demolab updates.
