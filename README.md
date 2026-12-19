# Demolab

[Browse the templates and examples](https://demolab.eoinmurray.info/) for scientific experiments, figures, articles, slides, animations and research homepages.

## Install in another project

Follow the [installation and upgrade guide](demolab/UPDATE.md). Only the
`demolab/` directory is installed. Keep your reports, homepage and
`demolab.yaml` in the host project. The configuration here builds an empty
catalogue so you can test the publisher without research data.

## Develop Demolab

Read the [platform guide](demolab/README.md) and [documentation guide](demolab/docs/README.md).
From this checkout, install Bun and uv, then run

```sh
bun install --cwd demolab/docs --frozen-lockfile
bun install --cwd demolab/publishing --frozen-lockfile
bun run --cwd demolab/docs test
bun run --cwd demolab/publishing test
bun run --cwd demolab/publishing build
bun run --cwd demolab/docs dev
```

Pushes to main publish the documentation on GitHub Pages. Tags of the form
`demolab-vX.Y.Z` test the installable tree and publish a release archive
with its SHA-256 checksum. Preserve historical evidence and catalogue
schema identifiers for compatibility with existing projects.
