# Demolab

For installation and upgrades follow [UPDATE.md](UPDATE.md). The platform owns
this directory. In managed projects use `.demolab/` wherever commands show the source prefix `demolab/`. Keep customisations in the repository outside it. Copy the
[homepage starter](templates/html-homepage/README.md) to create a user-owned website.

Browse the [Demolab documentation](docs/README.md) at [localhost:3009](http://localhost:3009/)
for the list of templates.
Run `uv run --locked --project demolab/publishing demolab/docs/generate.py dev`.

Use the [Python experiment template](templates/python-experiment/README.md) when designing, organising,
running or analysing scientific experiments and accessing compute resources.

Use [HTML slides](templates/html-slides/README.md) for fixed-canvas presentations,
[blog posts](templates/html-blog/README.md) to explain a single idea in prose, or
[HTML articles](templates/html-article/README.md) for detailed scientific reports.

Use [Matplotlib figures](templates/matplotlib-figures/README.md) when constructing plots for
any reporting target. **Copy the plotting helpers into the report's `figures.py`.
Never import them from `demolab/`.** The [report starter](tools/README.md#create-and-bind)
copies the helpers, style settings and assets for you.

Shared [foundations](design/foundations.md), [tokens](design/tokens.json) and [assets](design/assets/) define the visual language.
The [Python tools](tools/README.md) create, check and export reports.
Use the Python/Jinja2 [Publishing](publishing/README.md) target to build a static
homepage for selected reports in the repository’s
[demolab.yaml](../demolab.yaml), build a static catalogue and preview it on port 3000
or deploy it to GitHub Pages.
Additional targets, such as Typst, can be added under `templates/` with their own
instructions, templates and examples, reusing shared foundations where appropriate.

## Ownership and independence

1. Keep one current execution in
   `experiments/expXXX/data/live/{compute,analyse}/`. Each stage replaces its
   previous output on success. New compute invalidates earlier analysis.
   Freeze selected evidence explicitly in `data/archive/<name>/`. These are the
   only permitted result locations. Never create or restore numbered or flat run
   directories. Existing historical evidence remains readable. Follow the
   [experiment guidance](templates/python-experiment/README.md#identity-and-dependencies)
   for provenance and legacy inputs.
2. A report's authoring directory contains only `index.html`, `figures.py` and
   `assets/`. For paired reports,
   `slides/figures.py` can write both sets of figures and evidence manifests.
   In this case `article/` contains only `index.html` and `assets/`.
   The generator reads explicitly selected
   analysis evidence and writes figures into `assets/figures/`. A small
   `assets/evidence.json` records stage references and fingerprints. Do not copy recordings,
   checkpoints or analysis arrays into reports, or create scientific runs when
   changing presentation.
3. Repository reports use the repository Python environment. Inline small plotting
   helpers in `figures.py`; keep styles, fonts and display configuration in
   `assets/`. Do not create a report-specific environment, dependency manifest,
   lockfile or separate plotting-helper module. Never import or load assets from
   `demolab/` at runtime.
4. Exported readable reports contain only `index.html` and `assets/` and must work
   after relocation without Python, the repository or scientific data present.
   Verify the exported links and reading independently of authoring/regeneration.
5. A standalone regeneration bundle is a separate, explicitly requested artifact.
   Include its source, declared dependencies and scientific input references when
   requested; do not impose that packaging on every repository report. Scientific
   data remain in their recorded storage unless a data export is requested.

## Versioning

1. [VERSION](VERSION) is the single semantic version for Demolab, including
   all target conventions, instructions, templates and tools. The baseline
   is `1.0.0`. Bump PATCH for fixes, MINOR for compatible additions, and MAJOR for
   incompatible conventions, schemas or tooling contracts. Record the change in
   [CHANGELOG.md](CHANGELOG.md) when releasing a Demolab change. Report content edits
   do not change the Demolab version.
2. New and explicitly refreshed reports copy `demolab_version` into
   `assets/design.json`, an HTML meta tag and a subtle bottom-right `Demolab vX.Y.Z`
   label. Slides show the label outside the slide canvas in the lower white band;
   blog posts and articles show it at the bottom right of the viewport. On narrow screens posts put it after the text. It is also retained in print.
3. Generated reports keep their pinned version offline and after export. Never
   fetch the current version at runtime or relabel an old report without explicitly
   updating its Demolab assets. The checker verifies the HTML and snapshot agree.
