# Equal rates, different timing

From the repository root, use Python 3.10 or later with uv. The recipe,
compute, analysis, archiving and tests use only the standard library.
Plotting needs Matplotlib. The tutorial writes under
`tmp/timing-tutorial/experiments/exp000/data/`. Use one writer at a time.

```sh
demo=demolab/templates/python-experiment/example
uv run --no-project python "$demo/code/compute.py"
uv run --no-project python "$demo/code/analyse.py"
uv run --no-project --with matplotlib python "$demo/report/figures.py"
uv run --no-project python "$demo/code/test.py"
```

Compute replaces the live recording and invalidates analysis. To freeze
the pair use `analyse.py --archive baseline` once. To plot a snapshot
use `figures.py --archive baseline`. Plotting defaults to the scratch
workspace. Maintainers can explicitly pass `--out "$demo/report/assets/figures"`
to refresh the article images. The article describes the fixed recipe.

Each stage records its configuration and the SHA-256 digest of its JSON
export in `run.json`. The workspace records the metadata digests in
`fingerprints.json`. Analysis also records the compute fingerprint.
The report includes its own copy of the read-only checks from `evidence.py`.
