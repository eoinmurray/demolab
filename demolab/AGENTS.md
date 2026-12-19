Read README.md and the README for the relevant target in templates/python-experiment,
templates/html-slides, templates/html-article, templates/matplotlib-figures, templates/html-homepage, docs or
publishing. For reports, also read design/foundations.md and tools/README.md.
Follow README.md’s ownership and independence contract. Keep shared tokens and
assets in design/ and reusable tools in tools/. Each output target owns its
instructions, templates and examples under templates/.

Report authoring contains only index.html, figures.py and assets/; reading exports
contain index.html and assets/. Scientific data remain in immutable compute/analysis
stages, pinned by assets/evidence.json. Plotting creates no scientific stage.
Inline small helpers and use the repository environment. Never import Demolab code
or assets at runtime. Run tools/check_report.py for authoring and --published for
exports. Preserve completed scientific runs.

Pin VERSION in assets/design.json and the HTML meta tag/visible bottom-right label.
Use the starter or explicit asset refresh; never silently relabel old reports.
Follow README.md’s versioning policy and maintain CHANGELOG.md.

Register selected reports in the repository-owned demolab.yaml. Publishing builds
only opted-in reports into a static output; it never executes scientific stages.
Keep configuration schema_version distinct from Demolab VERSION. A local build or
preview does not authorize pushing or deploying.

Follow UPDATE.md for upgrades. Edit the configured repository homepage for
site-specific changes. Keep the generic starter under templates/html-homepage.
The publisher supplies the versioned catalogue through Astro props.
Keep Python responsible for YAML validation and portable report export, not HTML
page templates or HTTP hosting. Build/preview through the publishing Bun commands.
