# Demolab

[Browse the templates and examples](https://demolab.eoinmurray.info/) for scientific experiments, figures, articles, blog posts, slides, animations and research homepages.

## Install in another project

Give your coding agent this prompt in the project you want to use.

> Install Demolab in this project using https://demolab.eoinmurray.info/AGENTS.md

Later, ask **Update Demolab**. After cloning, ask **Set up Demolab**.
The [agent instructions](demolab/docs/public/AGENTS.md) install the latest
stable release in an ignored `.demolab/`. Commit only the integration changes
to `.gitignore`, `AGENTS.md` and `demolab.yaml`. No project version pin is needed.
See the [upgrade guide](demolab/UPDATE.md) for recovery and legacy installations.

## Develop Demolab

Read the [platform guide](demolab/README.md) and [documentation guide](demolab/docs/README.md).
From this checkout, install uv, then run

```sh
uv run --locked --project demolab/publishing --group test python -m unittest discover -s demolab/docs
uv run --locked --project demolab/publishing python -m unittest discover -s demolab/publishing
uv run --locked --project demolab/publishing demolab/publishing/build.py
uv run --locked --project demolab/publishing demolab/docs/generate.py dev
```

Pushes to main publish the documentation on GitHub Pages. Tags of the form
`demolab-vX.Y.Z` test the installable tree and publish a release archive
with its SHA-256 checksum. Preserve historical evidence and catalogue
schema identifiers for compatibility with existing projects.
