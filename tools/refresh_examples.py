"""Refresh example runtime assets from the canonical design sources."""

from create_report import TARGETS, TEMPLATES_ROOT, copy_assets
from guide_sources import PLOTS, TUTORIAL, refresh


def main():
    for format in TARGETS:
        copy_assets(TEMPLATES_ROOT / TARGETS[format] / "example", format)
    copy_assets(TEMPLATES_ROOT / "html-animation" / "example", "slides")
    copy_assets(PLOTS, "slides")
    copy_assets(TUTORIAL / "report", "article")
    refresh()
    print("Refreshed example runtime assets from the design sources.")


if __name__ == "__main__":
    main()
