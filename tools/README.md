# Shared report tools

Python tooling shared by [blog posts](../templates/html-blog/README.md), [HTML articles](../templates/html-article/README.md) and
[HTML slides](../templates/html-slides/README.md). Read the relevant target instructions and
[foundations](../design/foundations.md) before authoring. Commands below assume the repository
root of this checkout. In managed projects prefix tool paths with `.demolab/`.

## Create and bind

```sh
uv run --no-project tools/create_report.py --target html-blog --out X
uv run --no-project tools/create_report.py --target html-article --out X
uv run --no-project tools/create_report.py --target html-slides --out X
```

1. X must be absent or empty. The authoring root contains only index.html,
   figures.py and assets/. The starter copies browser assets, display tokens and
   fonts, inlines plotting helpers and marks evidence unbound. `--format article`,
   `--format blog` and `--format slides` are aliases. All templates link to
   local copies of the Gamma favicon in SVG and ICO formats for offline use.
2. Bind assets/evidence.json to existing analysis evidence and implement plotting
   in figures.py. Use the repository environment: `uv run python X/figures.py`.
   Never import Demolab code/assets or scientific execution stages at runtime.
3. The manifest uses schema `pinglab.report-evidence/v1` and kind experiment,
   synthetic or unbound. Experiment reports name their experiment, analysis_run
   (such as `exp183/live/analyse`) and compute_runs (such as `exp183/live/compute`).
   Use `archive/<name>` in place of `live` for a fixed snapshot. Record both SHA-256
   stage digests from the verified workspace’s `fingerprints.json` as `fingerprints`.
   See the [standalone example](../templates/python-experiment/example/code/README.md) for the file layout. Check local references
   against the workspace metadata when present. Reading exports requires no data.
   Legacy reports may retain numbered stage references.
   For direct compute inputs from other experiments still in flat storage, pin their
   original expXXX-rNNN-compute IDs and verify them against the analysis dependencies.
   Keep recordings, checkpoints and derived arrays in experiment data, not reports.
4. Plotting reads pinned scientific evidence and writes assets/figures/. It creates
   no scientific runs and never analyses or simulates implicitly. Missing evidence
   fails explicitly; never fall back to another run or recipe defaults.
5. Use the repository environment, without a per-report pyproject.toml, uv.lock,
   .venv or helper module. A standalone regeneration bundle is separately requested
   work. Generated reading packages remain independent of repository environments.

## Paired reports

Create sibling `slides/` and `article/` reports. When both use the same plots,
remove the article starter’s `figures.py`. Render once in `slides/figures.py`
and write the figures and matching evidence manifest into both local assets
directories. Check and export each report separately. The article needs its
sibling generator for authoring checks only. See `experiments/exp180/`.

## Equations

Mark display equations with `div.equation` and inline equations with a span.
Use a data-tex attribute, a plain-language aria-label and no dollar delimiters.
Escape HTML attribute characters, including `&amp;` in aligned equations. Then run:

```sh
uv run --project tools tools/render_math.py X/index.html
```

The Python tool runs bundled KaTeX through QuickJS and saves HTML, accessible
MathML and local CSS/fonts. No runtime math script, JavaScript tooling or CDN is
required. Define every term and unit in the prose. Number display equations with
TeX tags and keep numbering continuous across pages. Rerun after changing data-tex;
previous output is replaced. Unsupported TeX fails before rewriting the document.

## Report figures

Live previews, standalone exports and published reports automatically prepare
ordinary images under `assets/figures/`. Use the same name for two renderings
of the same plot and regenerate them together.

```html
<a href="assets/figures/raster.svg"><img src="assets/figures/raster.svg" alt="Spike raster across three trials"></a>
```

1. The tools read SVG and PNG headers to reserve space, request lazy loading
   and decode asynchronously. Explicit loading, decoding and dimensions take
   precedence. High-priority images, picture elements and srcset stay untouched.
2. For an article or blog SVG of at least 1 MiB linked to itself, the inline preview uses a
   smaller sibling PNG if it is at least 1400 pixels wide and its aspect ratio
   matches within 0.5%. The link still opens the SVG. The tools do not generate
   previews or verify that the two plots show the same data.
3. Slides use the same rules with a minimum PNG width of 2560 pixels for the
   larger canvas. Unlinked figures are eligible too. The original SVG remains
   in the assets folder. The deck prepares adjacent figures in advance and
   defers more distant figures until navigation or printing.
4. Source files are unchanged. Opening the authoring HTML directly
   bypasses this step. Open the exported HTML for the optimised offline version.

## Validate and export

```sh
uv run --no-project tools/check_report.py X
uv run --no-project tools/export_report.py X --out DESTINATION
uv run --no-project tools/check_report.py DESTINATION --published
```

1. The checker enforces the root layout, pinned version agreement, local links,
   anchors, image alternatives and basic Python dependency restrictions. It rejects
   copied scientific array files and runtime Demolab imports. Static checks do not
   prove scientific correctness or complete accessibility; inspect actual exports.
2. Exported reading packages contain only index.html and assets/. A linked plotting
   script becomes a text download. The exporter validates source and destination
   and refuses overwrite. Move the package outside the repository and verify reading.
3. Existing Astro/MDX consumers are legacy; do not migrate them implicitly. Keep
   legacy scientific runs immutable. Scientific data exports are explicit work.

## Inspect paragraph edges

1. Open a rendered article, post or deck. Run [check_rags.js](check_rags.js)
   as a browser DevTools snippet after layout settles. Repeat at phone and
   desktop widths and inspect print preview separately. Keep the snippet out
   of report assets.
2. The table links uneven paragraphs to their DOM elements. It flags single-word
   endings, lines below 70% of the block width, neighbouring widths differing by
   over 25 percentage points and three successive steps over four percentage
   points in one direction. Width tests exclude the final line. For balanced
   text the longest rendered line supplies the reference width.
3. Treat these as editorial prompts. The check estimates word boundaries from
   horizontal gaps in left-aligned prose. Review mixed maths, explicit breaks,
   split columns and run-in headings by eye as the snippet skips those cases.

## Catalogue and hosting

Use [Publishing](../publishing/README.md) and root `demolab.yaml` to select reports,
build a Jinja2 homepage and preview it on port 3000. That output is suitable for
GitHub Pages. The [Demolab documentation](../docs/README.md) presents the examples on port 3009.

## Examples and maintenance

1. Each HTML target owns an example/ directory beside its template and styles.
   Examples are synthetic demonstrations. Their report-owned figures.py scripts
   regenerate in the repository environment and never load Demolab code.
2. Shared tokens.json, foundations.md and assets/ live in `design/`. Target
   templates and styles live under `templates/html-article/`, `templates/html-blog/` or `templates/html-slides/`. Matplotlib
   authoring reference and the synthetic generator live in templates/matplotlib-figures/.
3. After shared visual changes, run `uv run --no-project tools/refresh_examples.py`.
   CSS/JS URLs use content hashes. Refresh explicitly adopts the current Demolab
   version; ordinary content editing and export preserve the pinned snapshot.
4. Regenerate synthetic figures with
   `uv run python templates/matplotlib-figures/make_examples.py`. Prerender changed
   example equations with the same render_math.py command above.
5. Preview with `uv run --locked --project publishing docs/generate.py dev`.
   The stable /article/, /blog/ and /slides/ paths route to the target-owned examples.
6. Run `uv run --project tools --group test python -m unittest discover -s tools -p 'test_*.py'`.
   Check actual browser/print output after layout changes, and scientific evidence
   after changes to data binding. Simulations require explicit authorization.
