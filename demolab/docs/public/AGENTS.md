# Demolab for coding agents

Use these instructions when the user asks to install, restore or update Demolab.
For a template enquiry, show the relevant example at https://demolab.eoinmurray.info/
without changing the project.

## Existing template instances

“Update Demolab” leaves project-owned copies untouched. If the user asks to
upgrade an existing template instance, follow the
[migration rules](https://github.com/eoinmurray/demolab/blob/main/demolab/UPDATE.md#updating-existing-template-instances).
Preserve content and customisations. Merge changes into the selected copy only.
Do not run the platform installer for an instance-only request.

## Platform installation and updates

1. Work at the host Git root. Read its instructions and check Git and uv
   are available. Use official installation instructions for missing tools
   within the user's permissions. Stop local Demolab servers before an update.
2. If the project has a vendored `demolab/`, a legacy System installation or
   a Typst demolab-cli project, preserve it and consult
   https://github.com/eoinmurray/demolab/blob/main/demolab/UPDATE.md for migration.
3. Download https://raw.githubusercontent.com/eoinmurray/demolab/main/demolab/tools/install.py
   to a temporary file outside the repository. Inspect it before running it.
   Use `uv run --no-project --python 3.12 /absolute/path/to/install.py`.
   Append `--update` only for an update. Review the release notes before upgrading.
   Only add `--allow-major` with explicit approval of that major upgrade.
   Before upgrading to 8, check for a custom Astro homepage and an older
   Pages workflow. Follow UPDATE.md and preserve project-owned files.
4. Check Git status and report the installed version and any backup path.
   Keep `.demolab/` ignored. Preserve host instructions, configuration, reports
   and experiments. Never commit, publish, rerun experiments or refresh report
   assets as part of setup.
5. For subsequent work read `.demolab/AGENTS.md` and `.demolab/README.md`.
   Substitute `.demolab/` for the platform prefix in source checkout examples.
   Keep the project's homepage, reports and data outside that directory.
