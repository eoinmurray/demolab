# Demolab documentation

Open [localhost:3009](http://localhost:3009/) for the template list.
The separate [publication catalogue](../publishing/README.md) uses port 3000
and lists the research reports selected in the repository configuration.

Run from the repository root with uv installed.

```sh
uv run --locked --project publishing docs/generate.py dev
```

1. The [homepage](http://localhost:3009/homepage/) renders the real Jinja2
   starter with a fictional catalogue. Its [guide](http://localhost:3009/homepage/guide/)
   explains how to customise and publish a copy.
2. The [article](http://localhost:3009/article/), [blog post](http://localhost:3009/blog/) and
   [slides](http://localhost:3009/slides/) demonstrate the three reading formats. The [scientific animation guide](http://localhost:3009/animation/) adds animation to slides.
   The [plot gallery](http://localhost:3009/matplotlib/) and
   [experiment tutorial](http://localhost:3009/python-experiment/) use them.
   Append `--port 3010` to the dev command to change the port.
3. Plain-text guides remain available at `/homepage.txt`, `/matplotlib.txt`
   and `/python-experiment.txt`. Each comes from its template README.
4. Run `uv run --locked --project publishing --group test python -m unittest discover -s docs` to build and check the static site.
   The build uses the shared Python exporter, without running
   figure generators or experiments. The result in `docs/dist/` can be
   served at the root of a static HTTP site.
5. Run `uv run --locked --project publishing docs/generate.py build` to rebuild without tests, then
   `uv run --locked --project publishing docs/generate.py preview --port 3010` to inspect that build.
6. The gallery order, routes and prompts live in `src/cards.json`. The build copies each guide from `templates/*/README.md`.
   The compatibility command `tools/serve_examples.py` starts the same server.

## Maintaining the guides

1. Edit each example in its owning template. The Python tutorial keeps code
   beside the report. The plot catalogue owns its generator independently of
   the HTML slide layout reference.
2. After editing a recipe or a tutorial source, run
   `uv run --no-project tools/guide_sources.py`. It copies the local
   source controls and synchronises the embedded code and text downloads.
   It parses Python without running the examples. For an explicit Demolab
   version refresh use `refresh_examples.py`, which also performs that step.
3. Regenerate images separately using the [plot guide](../templates/matplotlib-figures/README.md)
   or [tutorial commands](../templates/python-experiment/example/code/README.md).
   The docs server and static build only read existing examples.

## Maintaining the project homepage

1. Edit the shared installation guard in `src/layout.html` and template tasks in
   `src/cards.json`. The homepage reuses the slides task between installation
   and revision. Keep invented values confined to the optional example.
   The [Python starter guide](http://localhost:3009/templates/python-experiment/)
   uses `src/python-experiment.html` and links to the worked tutorial.
2. The plot preview uses an exported figure directly.
   The remaining previews are screenshots in `public/previews/`. Refresh them
   after visible changes to the examples. Use a 1080 × 675 browser viewport
   at normal zoom, with reduced motion enabled and fonts loaded.
3. Capture the top of the homepage, blog and article examples. For slides, capture
   the four-panel comparison. For animation, use the travelling wave scene.
   Check the resulting previews for code samples and update their descriptions.
4. Before publishing, check the [stable archive](https://github.com/eoinmurray/demolab/releases/latest)
   in a disposable Git project. Version 7.2.1 lacks the blog template and
   needs an Astro build that the current installer cannot verify. Keep the
   version check in setup prompts. Exercise fresh and existing projects,
   missing inputs, local preview and revision without publishing or running experiments.
5. Keep docs styles in `public/docs.css` and prompt behaviour in `public/prompts.js`.
   Every gallery entry uses an inline `src/art/<slug>.svg`. The hero illustrates the
   first 60 ms of the Matplotlib series recipe with a second trace delayed by 5 ms.
   Keep the preview anchors in `cards.json` aligned with the example slides.
6. Review at 390 × 844, 1280 × 800 and intermediate widths. Check all seven
   illustrated links, six previews and the Python tutorial. Test keyboard focus,
   step selection and copying the optional example. Setup starts unchecked on
   template pages. Compare clipboard text with the visible prompt before and
   after enabling setup, then deny clipboard access and check manual selection.
