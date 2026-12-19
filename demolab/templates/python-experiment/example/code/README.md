# Equal rates, different timing

From the Pinglab checkout root, use the repository environment. Pingstore
records the enclosing Git revision. The isolated workspace is
`tmp/timing-tutorial/experiments/exp000/data/`. Only the tutorial uses it.

```sh
demo=demolab/templates/python-experiment/example
uv run python "$demo/code/compute.py"
uv run python "$demo/code/analyse.py"
uv run python "$demo/report/figures.py"
uv run python -m pytest --import-mode=importlib "$demo/code/test.py"
```

Compute replaces the live recording and invalidates analysis. To freeze
the pair use `analyse.py --archive baseline` once. To plot a snapshot
use `figures.py --archive baseline`. Plotting defaults to the scratch
workspace. Maintainers can explicitly pass `--out "$demo/report/assets/figures"`
to refresh the article images. The article describes the fixed recipe.
