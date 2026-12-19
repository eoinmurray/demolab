# Homepage

Open the [fictional research homepage](https://demolab.eoinmurray.info/homepage/) and its [authoring guide](https://demolab.eoinmurray.info/homepage/guide/). The example supplies the starter with a demonstration catalogue.

The homepage is a user-owned Astro component for the research catalogue.
Open the working site at http://localhost:3000/ after starting the publisher.

## Start a homepage

1. From the repository root, copy `demolab/templates/html-homepage/starter/` to a new
   `homepage/` directory. Keep an existing homepage intact.
2. Set `publishing.homepage: homepage` inside the publishing mapping of
   `demolab.yaml`. Omitting the setting uses the bundled starter directly.
3. Run `bun install --cwd demolab/publishing --frozen-lockfile` and
   `bun run --cwd demolab/publishing dev`. Restart after changing the directory.
4. Edit `index.astro`, its components and layouts. The publisher loads the
   component as trusted code. Use relative imports. Keep styles in Astro files,
   imported stylesheets, or `public/assets/`. The starter includes local fonts,
   licence files, icons, base styles and colours. They belong to the copy.
5. Run `bun run --cwd demolab/publishing build` and inspect the static output
   with `bun run --cwd demolab/publishing preview --no-build` after stopping dev.

## Researcher profile

Set the project name, research statement and optional profile in the existing
publishing section of `demolab.yaml`. The bundled starter works without a copy.

```yaml
publishing:
  title: Neural Timing Group
  description: We study how the timing of individual spikes shapes network rhythms.
  profile:
    name: Mira Chen
    affiliation: Westmere Institute of Neuroscience
    links:
      - label: Email
        url: mailto:mira@example.org
      - label: Research group
        url: https://example.org/
```

All profile fields are optional and **public** in `publication.json`, even when
a custom homepage hides them. Use HTTPS links or mailto addresses.
The starter shows each published title with its date underneath.
Add work through the reports list alone. No artwork or page edits are needed.

## Catalogue contract

The entry component receives `Astro.props.catalogue` with schema
`pinglab.publication/v1`. See `starter/catalogue.ts` for the type. The same
public data is available in `publication.json`. Read it at render time so
changes appear in development. Use `report.id + '/'` for relative report links.
The catalogue contains only published reports. Dates may be null. The publisher
and individual reports can have different Demolab versions.

Only place files intended for everyone in `public/`. Its contents are copied
to the site root. The publisher reserves index.html, report and redirect routes,
CNAME, publication.json, .nojekyll and _astro. Hidden files and symlinks are
rejected. Keep source, scientific data and secrets outside this directory.

Updates preserve the copy. Compare new starters explicitly before adopting
changes. Standalone reports keep their own styles and assets.
