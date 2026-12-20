"""Generate the static template catalogue and its portable examples."""

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

DOCS = Path(__file__).resolve().parent
ROOT = DOCS.parent
TEMPLATES = ROOT / "templates"
HOME = TEMPLATES / "html-homepage"
DIST = DOCS / "dist"

sys.path.insert(0, str(ROOT / "publishing"))
from build import SCHEMA, export_report
from homepage import render_homepage
from serve import Site, develop, serve


def wave():
    for x in range(361):
        offset = (x - 180) / 60
        y = 60 - 51 * math.exp(-offset**2 / 2) * math.cos(7 * offset)
        yield f"{x},{y:.2f}"


def generate(out, live=False):
    version = (ROOT / "VERSION").read_text().strip()
    tokens = json.loads((ROOT / "design/tokens.json").read_text())
    theme = [f"--{k}:{v}" for k, v in tokens["colors"].items()]
    theme.extend(f"--font-{k}:'{v}'" for k, v in tokens["fonts"].items())
    env = Environment(loader=FileSystemLoader([DOCS / "src", HOME / "example"]),
                      autoescape=True, undefined=StrictUndefined)
    env.globals.update(version=version, theme=";".join(theme), repo="https://github.com/eoinmurray/demolab")
    shutil.copytree(DOCS / "public", out)
    assets = ROOT / "design/assets"
    shutil.copytree(assets / "fonts", out / "design/fonts")
    for name in ("base.css", "favicon.svg"):
        shutil.copyfile(assets / name, out / "design" / name)

    groups = json.loads((DOCS / "src/cards.json").read_text())
    reports = {}
    for cards in groups.values():
        for card in cards:
            slug = card["slug"]
            source = TEMPLATES / card["name"]
            card.setdefault("image", f"/previews/{slug}.png")
            shutil.copyfile(source / "README.md", out / f"{slug}.txt")
            detail = out / "templates" / slug
            detail.mkdir(parents=True)
            page = env.get_template("detail.html").render(
                card=card, title=card["title"] + " · Demolab", description=card["description"])
            (detail / "index.html").write_text(page)
            if source != HOME:
                example = source / "example"
                if (example / "report").is_dir():
                    example /= "report"
                if live:
                    reports[slug] = example
                else:
                    export_report(example, out / slug)

    page = env.get_template("index.html").render(
        title="Demolab · Scientific templates for coding agents",
        description="Browse scientific templates, preview real examples and copy prompts for your coding agent.",
        groups=groups, wave=" ".join(wave()))
    (out / "index.html").write_text(page)
    example = HOME / "example"
    catalogue = json.loads((example / "catalogue.json").read_text())
    catalogue.update(schema=SCHEMA, demolab_version=version)
    target = out / "homepage"
    shutil.copytree(HOME / "starter/public", target)
    (target / "index.html").write_text(render_homepage(
        HOME / "starter", catalogue, report_base="../", example=example))
    (target / "guide").mkdir()
    (target / "guide/index.html").write_text(env.get_template("guide.html").render())
    return Site(out.resolve(), reports=reports, watch=(DOCS / "src", DOCS / "public", TEMPLATES,
                                            ROOT / "design", ROOT / "VERSION"))


def build():
    with tempfile.TemporaryDirectory(dir=DOCS) as tmp:
        stage = Path(tmp) / "site"
        generate(stage)
        if DIST.exists():
            DIST.rename(Path(tmp) / "previous")
        stage.rename(DIST)
    print(f"Built {DIST}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["dev", "build", "preview"], nargs="?", default="build")
    parser.add_argument("--port", type=int, default=3009)
    args = parser.parse_args()
    if args.mode == "build":
        build()
    elif args.mode == "preview":
        if not (DIST / "index.html").is_file():
            parser.error("Build the docs before previewing")
        serve(args.port, Site(DIST))
    else:
        develop(args.port, lambda out: generate(out, live=True))


if __name__ == "__main__":
    main()
