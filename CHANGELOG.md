# Demolab changelog

## 8.1.0 — Unreleased

1. Improve native line wrapping in articles, blog posts and slides. Add an optional browser console check for uneven paragraph edges.

## 8.0.0 — 2026-12-21

1. Build, develop and preview publications and documentation with Python and Jinja2. Existing Astro homepages need an explicit migration. Replace legacy publishing workflows before upgrading.
2. Install and update verified releases in an ignored project-local directory and publish agent instructions on the documentation site.
3. Document how to upgrade selected template instances while preserving project content and customisations.
4. Add a portable HTML blog template, worked example and catalogue support for medium-length posts.
5. Make experiment recording, analysis, archiving and tests runnable with the Python standard library alone.
6. Introduce a seven-template illustrated gallery, a Python experiment planning guide and copyable prompts for setup, creation and revision. Make compatible setup optional on template pages.
7. Move platform sources to the repository root. Release archives retain their `demolab/` directory and managed installs still use `.demolab/`.
8. Stack slides vertically with one screen per slide. Keep arrow controls, the counter and slide links in sync with scrolling. Wait for fonts and opening figures before revealing the deck.

## 7.2.1 — 2026-12-19

1. Give article code listings a thin border, pale blue background, dark blue text and red keywords. Use blue for inline code.
2. Publish Demolab independently and keep host-specific compute instructions with the host project.

## 7.2.0 — Unreleased

1. Add an optional public researcher profile to the catalogue and a text-only portfolio starter with dates below each title. Existing homepage copies remain independent.
2. Place contact links alongside the affiliation and use regular serif report titles with smaller, lighter metadata and tighter spacing.

## 7.1.0 — Unreleased

1. Add a ten-slide spiking network animation example with offline playback and printable diagrams.
2. Introduce Demolab with rendered previews, copyable agent prompts and links to the existing technical guides.


## 7.0.1 — Unreleased

1. Use white article gutters and white top and bottom slide bars. Keep a light grey hover state on slide controls.

## 7.0.0 — 18 December 2026

1. Rename System to Demolab. See the [migration guide](UPDATE.md#migration-from-system-to-demolab-7) before installing.
2. Use `demolab/`, `demolab.yaml`, `demolab-vX.Y.Z` release tags and `demolab-X.Y.Z.tar.gz` archives.
3. Stamp new reports with Demolab metadata. Continue to read historical System reports and publish both version fields in the v1 catalogue.
4. Retain the v1 configuration and evidence schemas. Deprecate the legacy configuration filename and the generator’s `--system` flag.

## 6.1.0 — 18 December 2026

1. Add a working research homepage, a Matplotlib slide catalogue and a reproducible Python tutorial to the documentation. Preserve the plain-text guide URLs.

## 6.0.0 — 18 December 2026

1. Rename the template directories to `html-homepage` and `matplotlib-figures`. Update scripts that use the old paths. The documentation URLs and publishing configuration remain unchanged.

## 5.6.2 — 18 December 2026

1. Label the homepage and plotting guides as html-homepage and matplotlib-figures in the template list.

## 5.6.1 — 18 December 2026

1. Apply the standard article spacing when a paragraph follows a table or figure directly.

## 5.6.0 — 18 December 2026

1. Add compact, standard and wide article figures with inline caption numbers.
2. Refine article typography, spacing and tables while keeping the contents expanded.
3. Shorten the reference and size its plots for their desktop and mobile layouts.

## 5.5.0 — 18 December 2026

1. Align Contents with slide numbers and vertically centre central text.
2. Give one- and two-column slides larger type, shorter lines and natural
   height. Flag overflow and shorten both worked examples.

## 5.4.0 — 18 December 2026

1. Add article layouts for definitions, notes, derivations, algorithms, code and appendices.
2. Extend the reference with responsive rasters, aligned and asymmetric panels, a circuit diagram and tables for connectivity, uncertainty and grouped measurements.
3. Preserve the article-owned generator when regenerating template figures.

## 5.4.0 — 18 December 2026

1. Align slide headings with their content, centre standalone figures and
   refine typography, captions, tables, references and navigation.
2. Update the example deck and guidance for the new screen layout and print settings.

## 5.3.4 — 18 December 2026

1. Narrow the centred reading area on one- and two-column slides.

## 5.3.3 — 18 December 2026

1. Make the slide counter slightly larger and bold.

## 5.3.2 — 18 December 2026

1. Simplify the article header with a plain byline and a body-sized description.

## 5.3.1 — 18 December 2026

1. Match the slide side margins to the white canvas while keeping the top and bottom bars grey.

## 5.3.0 — 18 December 2026

1. Set article prose to a maximum of 660 px within a 900 px reading area.
   Strengthen the heading hierarchy and separate paragraphs without indents.
2. Tighten figure spacing and example plot margins. Match figure and table
   labels, support right-aligned numeric cells and refine A4 typography.

## 5.2.0 — 18 December 2026

1. Align article headers, contents, prose and wide material at the same left
   margin. Use the full reading width for the header and contents, and allow wider panel grids.

## 5.1.1 — 18 December 2026

1. Use system red for body links, captions, citations and references. Preserve navigation and contents colours.

## 5.1.0 — 18 December 2026

1. Align article titles and metadata with the prose column. Add an optional
   description and place the abstract after the contents in the starter and example.
2. Use the article example as a reference for content sections and layouts.
3. Add a responsive right-hand caption layout to the article template and Figure 4 in its example.
4. Set figure and table captions in muted grey while keeping labels and headings dark.

## 5.0.0 — 18 December 2026

1. Move published reports from `/reports/<id>/` to `/<id>/` in development and static builds. Reserve `assets` for catalogue files.
2. Rename the template documentation app from `system/site` to `system/docs`. It still runs on port 3009.
3. Add the user-owned homepage template and optional publishing.homepage path.
   Keep the publication/v1 catalogue interface and report version pins.
4. Support legacy redirects, validate generated local links and supply a Pages
   workflow with explicit deployment. Document verified archive upgrades.

## 4.4.0 — 18 December 2026

1. Defer hidden slide figures in live previews and static exports. Use matching
   high-resolution PNG previews for large SVGs on the presentation canvas.

## 4.3.0 — 18 December 2026

1. Automatically defer and size article figures in live previews and static
   exports. Use smaller high-resolution PNG previews for large linked SVGs
   when available, preserving the original vector links.

## 4.2.2 — 18 December 2026

1. Clarify how to copy Matplotlib helpers and assets into plotting projects
   and keep figure regeneration independent of the system directory.

## 4.2.1 — 18 December 2026

1. Reserve space for deferred article figures and load them as readers
   approach them in the worked example.

## 4.2.0 — 17 December 2026

1. Fit slide text to the available space within layout-specific size limits,
   with more generous leading for sparse methods columns.

## 4.1.2 — 17 December 2026

1. Restyle the publishing catalogue and make each report row clickable.

## 4.1.1 — 17 December 2026

1. Reuse a single ignored `.build/` workspace for catalogue development,
   preview and static builds.

## 4.1.0 — 17 December 2026

1. Allow an article to share a sibling slide deck’s figure generator while
   keeping both reading packages self-contained.

## 4.0.1 — 17 December 2026

1. Show four-digit years in the catalogue and link only report titles.

## 4.0.0 — 17 December 2026

1. Move HTML targets to `templates/html-article/` and `templates/html-slides/`.
   Move the figure generator and style to `templates/matplotlib/`.
2. Collect foundations, tokens and assets in `design/`. Move the Python
   experiment guidance to `templates/python-experiment/`.
3. Keep the report CLI targets, example URLs and published report paths stable.
   Existing reports retain their embedded assets and version.
4. Reduce the system homepage to a list of templates.

## 3.4.0 — 17 December 2026

1. Present the example reports in a Bun/Astro site with live previews, layout links
   and starter commands. Preserve the existing example URLs on port 3009.

## 3.3.1 — 17 December 2026

1. Allow horizontal trackpad gestures for browser Back and Forward in slide decks.

## 3.3.0 — 17 December 2026

1. Add responsive article contents with optional direct links to figures and tables.

## 3.2.1 — 17 December 2026

1. Include the Gamma favicon in new HTML articles, slide decks and their offline exports.


## 3.2.0 — 17 December 2026

1. Size article plots to their canvas and viewport. Add responsive panel grids
   and text-rich comparison tables to the article example.

## 3.1.1 — 17 December 2026

1. Add a gamma favicon to the report catalogue.

## 3.1.0 — 17 December 2026

1. Centre the catalogue and combine reports in one dated list. Accept month-only dates alongside full dates.

## 3.0.1 — 17 December 2026

1. Restrict new results to live and optional named archives. Remove instructions
   for creating numbered directories and guard workspace writes against legacy APIs.

## 3.0.0 — 17 December 2026

1. Replace numbered runs for new experiments with one live workspace and optional
   named archives. Keep flat and numbered experiments readable during migration.
2. Bind figures to workspace paths and SHA-256 fingerprints. Detect stale local
   reports while keeping exported reports independent of scientific storage.
3. Pilot the workflow in exp183 using the saved run017 evidence.

## 2.4.1 — 17 December 2026

1. Allow reports to pin original compute IDs from other experiments that still
   use flat storage. Local analysis and compute pins remain numbered.

## 2.4.0 — 17 December 2026

1. Serve selected report authoring directories directly in Astro development mode,
   with uncached assets and automatic browser reload when report files change.
2. Keep private development paths outside public artifacts and retain portable
   static exports for production builds and preview.

## 2.3.0 — 17 December 2026

1. Add explicit report dates and a compact Month Year / title homepage list with
   inline report IDs. Sort dated entries newest first and show undated entries last.

## 2.2.0 — 17 December 2026

1. Render the publication homepage with Bun/Astro layouts and report components;
   add development hot reload and Astro static preview on port 3000.
2. Keep Python for configuration validation, portable report export and safe staged
   builds. Remove Python HTML templates and HTTP hosting; retain CLI compatibility.
3. Install locked Bun dependencies in the manual Pages workflow. The production
   artifact remains static and standalone reports retain their pinned versions.

## 2.1.0 — 17 December 2026

1. Add repository-owned system.yaml with a versioned configuration schema, explicit
   report selection and publishing settings.
2. Add the publishing target: static catalogue builds, portable report exports,
   safe staged rebuilds and a port 3000 preview supporting Pages subpaths.
3. Prepare a manual GitHub Pages build/deploy workflow while preserving the legacy
   prebuilt-site deployment. No deployment happens during local build or preview.

## 2.0.1 — 16 December 2026

1. Remove the Data sources example slide and link selected bold labels in the
   References guidance to useful documentation and identifier resources.

## 2.0.0 — 16 December 2026

1. Replace the experiments/reports hierarchy with four explicit targets:
   python-experiments, html-slides, html-article and matplotlib-figures.
2. Move each HTML example beside its own template. Move shared Python tools,
   foundations, tokens and licensed assets to the system root.
3. Add explicit --target creation and a Python example server preserving /article/
   and /slides/ preview URLs. Update authoring links and commands to the new paths.
4. Generated reports keep their independent local assets and pinned versions;
   no scientific data or completed runs are moved or regenerated by this change.

## 1.3.5 — 16 December 2026

1. Place the general-purpose text example second and name it “Central text”.

## 1.3.4 — 16 December 2026

1. Guide captions towards telling the figure’s story in short, separated sentences,
   and demonstrate that style in the example figure captions.

## 1.3.3 — 16 December 2026

1. Make the example deck an authoring guide: captions, methods, references and
   source descriptions explain when and how to use each demonstrated layout.
2. Retain the synthetic figures and parameter values as visual examples, and
   replace fictional citations with practical citation guidance.

## 1.3.2 — 16 December 2026

1. Anchor caption footnotes to the bottom of their column and vertically centre
   the main caption in the remaining area, without fixed text heights.

## 1.3.1 — 16 December 2026

1. Soften navigation contrast and label weight while retaining clear arrows,
   generous click targets and the navigation hint.

## 1.3.0 — 16 December 2026

1. Emphasise slide navigation with larger Previous/Next buttons, a visible arrow
   navigation hint and a minimum 56-pixel top bar, with compact mobile controls.

## 1.2.1 — 16 December 2026

1. Give example slides concise layout names for reuse requests, and document the
   matching names and purposes in the HTML authoring guide.

## 1.2.0 — 16 December 2026

1. Add a general-purpose text slide with a centred reading area for author-written
   prose, headings, lists, quotations and prerendered equations.
2. Include the layout in the starter, example deck and authoring guidance.

## 1.1.1 — 16 December 2026

1. Match exp183’s superscript asterisk convention in the caption/footnote example
   and authoring guidance.

## 1.1.0 — 16 December 2026

1. Add a reusable slide layout with one image, a summary caption and a separate
   technical footnote, following the exp183 comparison slides.
2. Demonstrate the layout midway through the slide example, with accessible note
   references and unchanged synthetic inputs.

## 1.0.0 — 16 December 2026

1. Establish the versioned system baseline: experiment ownership, grouped compute
   and analysis runs, and portable HTML reports with report-owned Matplotlib plotting.
2. Include the scientific article and slide design, offline fonts and KaTeX, and
   Python tools for creation, validation and export.
3. Pin the system version in every generated report and show a subtle bottom-right
   label in articles and decks.
