# Matplotlib authoring

Open the [plot catalogue](https://demolab.eoinmurray.info/matplotlib/) for twelve recipes with Python source and SVG, PNG and PDF downloads. To regenerate this deck’s images, run `uv run python demolab/templates/matplotlib-figures/example/figures.py` from the repository root. Refresh code listings with `uv run --no-project demolab/tools/guide_sources.py`.

**Copy the plotting code into the destination. Never import it from `demolab/`.**
This applies whenever you use this template, including for standalone plots.
Import Matplotlib and other installed libraries normally.

1. Read [foundations](../../design/foundations.md). `report/figures.py` owns plotting and uses the repository
   Python environment: `uv run python experiments/expXXX/report/figures.py`.
   Never install an environment or dependency project inside the report.
2. For a new report, use the [report starter](../../tools/README.md#create-and-bind).
   It copies `style`, `subplots`, `label_panels`, `save_figure` and style defaults
   into `figures.py`, with tokens in `assets/design.json` and fonts in `assets/fonts/`.
   For an existing report, adapt its local copies. If anything is missing, generate
   a starter in an empty directory and copy only what you need into the report.
   Never add a separate helper module, change `sys.path` or read files from
   `demolab/` when regenerating plots.
3. Read verified analysis evidence through its manifest and
   recorded compute inputs. Raw recordings, snapshots and derived arrays stay in
   `data/live/` or an explicitly selected `data/archive/<name>/`. Never derive a new scientific measurement in plotting code or
   fall back to recipe defaults. Missing or invalid inputs fail explicitly.
4. Draw inside `with style("article"):` or `with style("slides"):`. Axes, ticks,
   legends and bold panel letters use IBM Plex Sans; maths uses Computer Modern.
   Captions stay in the serif HTML document. `subplots(1, 2)` returns a 2-D axes array.
5. Use native Matplotlib layouts when needed. Preserve data, uncertainty and scales;
   select colours semantically. Heatmaps use Greys with explicit comparable limits;
   rasters use small dots and clearly labelled populations/time units.
6. `save_figure(fig, ROOT / "assets/figures/name")` exports fixed-canvas SVG, PNG and
   PDF. Embed SVG, inspect the actual exports at their intended size, and split
   crowded figures rather than reducing labels. Number figures in HTML.
7. Synthetic design demonstrations may construct explicitly labelled toy arrays
   locally. This exception is not permission to move experiment analysis into reports.
8. Publishing exports index.html and assets/ only. Regeneration is a separate
   authoring concern requiring the repository environment and selected scientific
   runs. Build a complete standalone regeneration bundle only when requested.

## Maintaining the template

The imports in `make_examples.py` are for building Demolab's own examples.
For a working example of report code, see the generated
[`figures.py`](../html-article/example/figures.py). Run the generator from the
repository root with `uv run python demolab/templates/matplotlib-figures/make_examples.py`;
it uses the article’s own figures.py for its responsive plots and refreshes the slide figure source and assets.
Use the [shared tools](../../tools/README.md) to create reports and refresh browser assets.
