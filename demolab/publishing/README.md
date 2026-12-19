# Publishing

Use this target to index selected HTML articles and slide decks, develop the
homepage with Bun/Astro components on port 3000, and build a static GitHub Pages
publication. Python validates the YAML and prepares portable report exports;
Astro owns the homepage markup and styling. Publishing never simulates experiments,
analyses data, regenerates figures or reads scientific run folders.

Read the shared [ownership contract](../README.md#ownership-and-independence) and
[report export rules](../tools/README.md#validate-and-export).

## Repository configuration

The repository owns [demolab.yaml](../../demolab.yaml). The reusable code belongs
here. Every configured file path is relative to that YAML file, not the working
directory. Other Demolab features may add their own top-level configuration sections;
the publisher reads only schema_version, publishing and reports.

If only `system.yaml` exists, the publisher reads it with a deprecation warning.
If both files exist, pass `--config` explicitly. The v1 publication catalogue
exposes `demolab_version` and the compatibility alias `system_version` for both
the publisher and each report. See the [migration guide](../UPDATE.md#migration-from-system-to-demolab-7).

```yaml
schema_version: 1

publishing:
  homepage: homepage
  title: Pinglab
  description: Scientific articles and presentations from Pinglab.
  output_dir: .build/site
  base_path: /
  custom_domain: pinglab.eoinmurray.info
  preview_port: 3000

reports:
  - id: exp183
    path: experiments/exp183/report
    title: Entrainment in PING networks
    description: How two neural circuits with different rhythms fall into step.
    format: slides
    date: 2026-12-16
    publish: true
```

1. `schema_version` versions the configuration structure; it is independent of
   `demolab/VERSION`, which versions Demolab’s implementation and conventions.
2. Each report needs a unique lowercase URL slug in id, a source path, and format
   article or slides. Set publish: true to include it; omitted/false means excluded.
   Draft entries may point to folders that do not exist yet. The builder does not
   scan the repository or publish new reports implicitly.
3. Title and description are optional per report. Missing values use the HTML
   title and description. This overrides only the catalogue entry, not report prose.
4. A report lives at `/<id>/` under the configured base path. For example,
   open [exp183](http://localhost:3000/exp183) in development or preview.
   The IDs `assets` and `cname` are reserved for catalogue files. The catalogue lists articles and
   decks together. The starter shows the date below each linked title.
   Use YYYY-MM-DD or YYYY-MM. Entries are newest first,
   with undated entries last. Missing dates show “Undated”, never a file modification
   date. Versions and slide counts remain in the publication metadata and reports.
   The [optional profile](../templates/html-homepage/README.md#researcher-profile)
   adds a name, affiliation and links via `publishing.profile`. All supplied
   fields appear in the public v1 catalogue, including on custom sites.
5. For a repository Pages site, omit custom_domain and use base_path: /pinglab/.
   For a custom domain or user/organisation Pages site, use base_path: /. The current
   config preserves the repository's existing custom domain and emits CNAME.
6. Paths must stay inside the configuration directory; output cannot overlap a
   report source. Duplicate YAML keys, duplicate IDs and invalid types fail clearly.
   Keep credentials outside this repository configuration.

## Homepage ownership

Copy the [homepage starter](../templates/html-homepage/README.md) outside the
Demolab directory for customisation. Omit publishing.homepage to use the default starter.
An explicit missing path fails validation. Configure optional redirects as a
mapping of relative legacy paths to published IDs, for example
`redirects: {old/talk: exp183}` inside the publishing mapping. Each redirect
reserves its first path segment. Local servers issue HTTP redirects and Pages
uses static HTML refresh pages with ordinary fallback links.

## Develop, build and preview

```sh
bun install --cwd demolab/publishing --frozen-lockfile
bun run --cwd demolab/publishing dev
bun run --cwd demolab/publishing build
bun run --cwd demolab/publishing preview
```

The publisher reuses one Git-ignored `.build/` directory beside `demolab.yaml`.
Development reads `.build/dev/` while running. Preview serves the static export in `.build/site/`. Builds use `.build/staging/`
under a writer lock. Stop the servers before clearing `.build/`.

Dev serves selected reports directly from their configured authoring directories at
<http://localhost:3000/>. HTML, styles and figures are read fresh on every request;
report edits automatically reload the browser, preserving slide hashes. No export
or rebuild is required. Homepage components also hot-reload. Edit the configured homepage and its public assets directly.
Restart dev when changing the homepage directory.

Build exports the selected reports, renders the Astro homepage and replaces the
owned output only after success. Preview builds first and serves that exact static
output through Vite, without development tooling. Production output has no Astro
server or client-side framework dependency. Scoped component styles are inlined so
catalogue links and styles remain portable under a Pages prefix or after relocation.

Use `--config /absolute/path/to/demolab.yaml` with any command, `--port N` on dev or
preview, or `--no-build` on preview to inspect an existing matching build. Stop dev
or preview with Ctrl-C. The wrapper keeps the prepared assets for the full server
lifetime and removes its temporary directory on exit.

Saving `demolab.yaml` refreshes the catalogue, report routes and open browser tabs.
Invalid edits leave the last valid catalogue running and log the error in the terminal.
Restart dev to change the server port or base path. To refresh catalogue metadata
derived from a report’s HTML title, save the YAML again.
Report HTML/assets edits appear live without restarting. For a /pinglab/ prefix,
open /pinglab/ locally. Development prepares [report figures](../tools/README.md#report-figures)
at startup and refreshes the cached HTML when report files change. Static
exports apply the same rules. Development exposes only selected reports' index.html,
assets/ and optional figures.py as plain text; paths outside those reports are
not served. Private source-directory mappings stay outside the public directory.
Build and preview still use exported snapshots; rebuild those to update them.
The static production package contains only the generated site and no reload client.

```text
.build/site/
  index.html
  assets/
  exp183/
    index.html
    assets/
  publication.json
  .nojekyll
  CNAME                 # only when custom_domain is configured
```

1. The builder uses the shared exporter. Each report contains only index.html and
   assets/; a linked figures.py becomes a text source download. Python projects,
   raw recordings and checkpoints are excluded by validation.
2. Reports retain their own pinned Demolab versions and evidence manifests. The
   homepage identifies the publisher's version separately. No scientific evidence
   is substituted or regenerated during publication.
3. Relative links work at the domain root, under a repository prefix and after
   relocation. The static catalogue needs no Astro server, client-side JavaScript
   framework or remote font service; slide navigation still uses each deck's bundled JavaScript.
4. Builds are staged under a local writer lock. Failure leaves the previous output
   unchanged. A successful build replaces only an empty directory or a publication
   carrying the publisher's schema marker. Removed catalogue entries leave no stale
   report files behind. Never manually put source work inside the generated output.
5. publication.json records build time, publisher version, base path and public
   report metadata. It is not a scientific backup. `.nojekyll` keeps the static
   package suitable for GitHub Pages without Jekyll processing.

## GitHub Pages

Copy [the workflow](workflows/reports-pages.yml) into the repository's
.github/workflows directory. The repository owns this copy. Select GitHub
Actions in Pages settings and configure the custom domain and HTTPS there.

1. Pushes to main validate and build the checked-in site. Each successful
   run retains its Pages artifact for seven days. No push deploys.
2. Run “Publish report catalogue” manually on main to rebuild and deploy
   that run's verified artifact. The deployment job alone can write Pages.
   Configure required reviewers on github-pages for additional approval.
3. For rollback supply a full prior main SHA that already supports this
   publisher. The job checks ancestry and builds that revision. Keep a
   separate backup for the pre-migration site. Disable any competing Pages
   workflow before cutover.

## Verification

```sh
bun run --cwd demolab/publishing test
```

Tests build the real Astro components and cover both report formats, excluded
drafts, pinned versions, safe configuration, failed rebuilds, stale-file removal
and subpath-safe static links. Inspect the rendered catalogue and open the exported reports before publishing.

The previous Python build.py command remains a compatibility entry point into the
same Astro build pipeline. serve.py delegates to Bun/Vite preview; it no longer
implements a Python HTTP server. New authoring workflows should use the Bun commands.
