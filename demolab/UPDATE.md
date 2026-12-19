# Installing and updating Demolab

A Demolab release contains the replaceable `demolab/` tree. It requires Bun,
uv and Git. The publisher and docs use their own locked dependencies.
Pinglab-specific experiment storage and compute providers are separate integrations.

## Before replacing anything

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
bun install --cwd demolab/docs --frozen-lockfile
bun install --cwd demolab/publishing --frozen-lockfile
bun run --cwd demolab/docs test
bun run --cwd demolab/publishing test
bun run --cwd demolab/publishing build
bun run --cwd demolab/publishing preview --no-build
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
