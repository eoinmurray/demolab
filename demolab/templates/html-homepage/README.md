# Homepage

Open the [fictional research homepage](https://demolab.eoinmurray.info/homepage/) and its [authoring guide](https://demolab.eoinmurray.info/homepage/guide/). The example supplies the starter with a demonstration catalogue.

The homepage is a user-owned HTML template rendered by Jinja2 for the research catalogue.
Open the working site at http://localhost:3000/ after starting the publisher.

## Start a homepage

1. From the repository root, copy `demolab/templates/html-homepage/starter/` to a new
   `homepage/` directory. Keep an existing homepage intact.
2. Set `publishing.homepage: homepage` inside the publishing mapping of
   `demolab.yaml`. Omitting the setting uses the bundled starter directly.
3. Run `uv run --locked --project demolab/publishing demolab/publishing/serve.py dev`.
4. Edit `index.html` and `public/assets/homepage.css`. The starter includes
   local fonts, licences, icons and colours. The publisher renders the page
   at build time. Readers need only a browser.
5. Run `uv run --locked --project demolab/publishing demolab/publishing/build.py` and inspect the static output
   with `uv run --locked --project demolab/publishing demolab/publishing/serve.py preview --no-build` after stopping dev.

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

The publisher passes `catalogue` to Jinja2, matching the public
`pinglab.publication/v1` data in `publication.json`. Use `catalogue.title`,
`catalogue.description` and the optional `catalogue.get('profile')`.
The separate `reports` list contains selected reports sorted newest first,
with undated entries last. Each has an ID, title, description, format,
optional date, slide count and version. The `month_year` filter formats
a nonempty date. The starter uses relative links for subpath hosting.

```html
<h1>{{ catalogue.title }}</h1>
{% for report in reports %}
  <a href="{{ report_base }}{{ report.id }}/">{{ report.title }}</a>
{% endfor %}
```

Jinja2 escapes interpolated values and treats undefined variables as errors.
Use trusted templates only. Keep partials beside the entry, outside `public/`.
To migrate a customised Astro homepage, work in a separate directory.
Copy the public assets, port the markup into `index.html`, and move scoped
styles into a linked stylesheet with explicit selectors. Replace components
with Jinja includes or macros. Check the rendered result before changing
the configured homepage. The publisher does not execute old components.

Only place files intended for everyone in `public/`. Its contents are copied
to the site root. The publisher reserves index.html, report and redirect routes,
CNAME, publication.json, .nojekyll and _astro. Hidden files and symlinks are
rejected. Keep source, scientific data and secrets outside this directory.

Updates preserve the copy. Compare new starters explicitly before adopting
changes. Standalone reports keep their own styles and assets.
