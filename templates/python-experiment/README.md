# Python experiment template

The [worked tutorial](https://demolab.eoinmurray.info/python-experiment/) uses deterministic spike times. Its [source and commands](example/code/README.md) write to an isolated local directory.

The tutorial is readable without Python. Regenerate its evidence and run tests with the Python standard library. Only plotting needs Matplotlib. Compute providers and machine access instructions belong to the host project.

See [layout and configuration](#layout-and-configuration) for storage and the
[report tools](../../tools/README.md#create-and-bind) for evidence binding.
Scientific writing guidance is in [the design foundations](../../design/foundations.md).
Reporting targets are [HTML articles](../html-article/README.md),
[HTML slides](../html-slides/README.md) and [Matplotlib figures](../matplotlib-figures/README.md).

## Experiment Rules

<a id="execution-permission"></a>

### Execution and scope

1. Run simulations only with an explicit request or permission, including training,
   inference, sweeps, diagnostics and simulation-backed tests. Code, prose and
   diagram edits do not authorize execution. Existing authorization remains valid
   within scope; ask before expanding it. Compilation for diagrams is allowed.
2. Perform only requested stages. Compute → analyse → report plotting → validate → back up
   → publish → delete describes order, not automatic follow-up work.
3. Inspect source and diff for prose-only edits. For executable changes, use focused
   checks; broaden them when failures or scope justify it. Checks that simulate
   still require execution authorization. State when no simulation was run.

<a id="file-layout"></a>
<a id="structure-and-readability"></a>
<a id="configuration"></a>

### Layout and configuration

1. Keep experiment-specific source in `experiments/expXXX/code/` and article assets
   in `report/`, or use sibling `slides/` and `article/` for paired reports. Keep one Git-ignored workspace in
   `data/live/compute/` and `data/live/analyse/`. Prepare replacements in a temporary directory before replacing successful results. Group all conditions in the compute export.
   A compute replacement invalidates analysis. Revised analysis reuses current
   compute. Archive explicitly with a descriptive name only when needed.
   Never create or recreate numbered or flat run directories. Keep additional
   models, conditions and diagnostics inside the same live stages. Update old
   writers before executing them. Read existing legacy evidence in place.
   See [the tutorial helper](example/code/evidence.py) for a single-writer JSON example.
   In `code/`, `evidence.py` handles local files, `recipe.py` owns settings
   and network definitions; optional `dataset.py` owns preprocessing; `compute.py`,
   `analyse.py` own scientific stages; `report/figures.py` owns plotting, with no new
   `present.py` stage. `test.py` holds all experiment
   tests. Limit Python files directly in `code/` to these plus `__init__.py`. Keep imports free of execution effects.
2. Reserve `code/custom/` for genuine extensions and execution adapters, not ordinary
   stage code. Keep only work needed for the report and its evidence. `code/README.md`:
   brief goals, CLI files and arguments. Import stages as
   `experiments.expXXX.code.<stage>`; invoke files from the repository root as
   `uv run python experiments/expXXX/code/compute.py`. Keep source, adapters and
   code resources inside `code/`; keep report discovery paths unchanged.
3. `configuration(...)` returns a fresh resolved dictionary with defaults together
   in `dict(...)`. Validate explicit overrides before deriving dependent values;
   route CLI settings through it and record what execution actually uses. Explain
   scientific meaning, units and assumptions. `author_network(...)` compiles the bundle.
4. Scratch projects in `.scratch/<project>/` save all generated data in
   `.scratch/<project>/data/`. Each run overwrites its previous generated data;
   do not accumulate dated or numbered run directories. This disposable scratch
   workflow can omit the live and archive layout.

### Plotting

1. Follow [shared report tools](../../tools/README.md) for all new HTML reports and Matplotlib
   figures. For [paired reports](../../tools/README.md#paired-reports),
   `slides/figures.py` takes the role of `report/figures.py` for both formats.
   Each report has its own `index.html` and `assets/`.
   Use the repository environment and inline small plotting helpers; never import
   runtime code or assets from the platform.
2. `compute.py` records raw runs. `analyse.py` validates comparisons and records
   derived arrays, summaries and extracted native parameters with explicit compute
   dependencies. `report/figures.py` reads live or archived analysis and records fingerprints in
   `assets/evidence.json` and writes `assets/figures/`. It must not simulate,
   analyse, create scientific runs or copy arrays into the report.
3. For spike rasters, place inhibitory populations above excitatory populations.
   Draw spikes as dots. Use ink for E/control, restrained red for I/manipulation;
   explain separate population and condition encodings. Label quantities, units,
   populations, conditions and panels unambiguously.
4. Export readable reports with the reporting exporter: only `index.html` and
   `assets/`, independent of the repository and Python for reading. Regeneration
   uses the repository environment and canonical scientific runs. Standalone
   regeneration bundles are separate opt-in work.
5. Existing Astro/MDX consumers and historical presentation runs are legacy;
   preserve their provenance and immutable outputs. Do not migrate unrelated
   experiments merely to apply the new authoring standard.

### Identity and dependencies

Generated experiment source must follow the [Demolab independence contract](../../README.md#ownership-and-independence): no imports or runtime paths into `demolab/`. Include any required Demolab-derived helpers and assets within the experiment; declared SNNLab and maintained repository libraries remain allowed.

1. Allocate a never-used, zero-padded `expXXX`, checking directories, Git history
   and project allocation records, including deleted experiments.
2. Reuse maintained shared helpers directly in `experiments/`; obtain permission
   before adding one. Never import another experiment's code or scratch code.
   Consume external scientific inputs from named archives or pinned legacy runs.

<a id="snnlab-first"></a>
<a id="network-diagrams"></a>
<a id="network-snapshots"></a>

### Native evidence

1. Prefer installed SNNLab features over custom scientific machinery. Save the
   native bundle, one compiled circuit diagram per architecture, and native
   snapshots: simulation-start for simulation/inference; final-training and
   best-validation for training. Make each diagram visually clear, with readable
   layout, unambiguous populations and connections, and LaTeX/KaTeX labels for
   weights. Follow the host project’s retention rules for additional evidence.
