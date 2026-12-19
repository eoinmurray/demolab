"""Create a portable report using only Python's standard library."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import shutil
from pprint import pformat

DEMOLAB_ROOT = Path(__file__).resolve().parents[1]
DESIGN_ROOT = DEMOLAB_ROOT / "design"
TEMPLATES_ROOT = DEMOLAB_ROOT / "templates"
TARGETS = {"blog": "html-blog", "article": "html-article", "slides": "html-slides"}


def demolab_version() -> str:
    value = (DEMOLAB_ROOT / "VERSION").read_text().strip()
    if not re.fullmatch(r"\d+\.\d+\.\d+", value):
        raise ValueError("demolab/VERSION must contain a semantic version (MAJOR.MINOR.PATCH)")
    return value


def stamp_demolab_version(out: Path) -> None:
    """Pin the authoring platform version in local HTML, never fetch it at runtime."""
    file = out / "index.html"
    if not file.exists():
        return
    version = demolab_version()
    source = file.read_text(encoding="utf-8")
    source = re.sub(r'<meta\b[^>]*\bname="(?:demolab|system)-version"[^>]*>\s*', '', source)
    source = re.sub(r'<small\b[^>]*data-(?:demolab|system)-version[^>]*>.*?</small>\s*', '', source, flags=re.S)
    source = source.replace('</head>', f'<meta name="demolab-version" content="{version}"></head>')
    badge = f'<small class="demolab-version" data-demolab-version="{version}" aria-label="Demolab version {version}">Demolab v{version}</small>'
    source = source.replace('</body>', badge + '</body>')
    file.write_text(source, encoding="utf-8")


def version_assets(out: Path) -> None:
    """Change local CSS/JS URLs only when their contents change."""
    file = out / "index.html"
    if not file.exists():
        return
    source = file.read_text(encoding="utf-8")
    pattern = r'((?:href|src)=")(assets/(?:tokens\.css|base\.css|blog\.css|article\.css|article\.js|slides\.css|slides\.js))(?:\?[^"\s]*)?"'

    def replace(match):
        asset = out / match.group(2)
        digest = hashlib.sha256(asset.read_bytes()).hexdigest()[:12]
        return f'{match.group(1)}{match.group(2)}?v={digest}"'

    updated = re.sub(pattern, replace, source)
    if updated != source:
        file.write_text(updated, encoding="utf-8")


def copy_assets(out: Path, format: str) -> None:
    if format not in TARGETS:
        raise ValueError("Format must be article, blog or slides")
    assets = out / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    shutil.copytree(DESIGN_ROOT / "assets/fonts", assets / "fonts", dirs_exist_ok=True)
    for name in ("base.css", "favicon.ico", "favicon.svg"):
        shutil.copyfile(DESIGN_ROOT / "assets" / name, assets / name)
    names = [f"{format}.css"]
    if format != "blog":
        names.append(f"{format}.js")
    for name in names:
        source = TEMPLATES_ROOT / TARGETS[format] / name
        shutil.copyfile(source, assets / name)
    tokens = json.loads((DESIGN_ROOT / "tokens.json").read_text())
    tokens["demolab_version"] = demolab_version()
    variables = [f"--{key}:{value}" for key, value in tokens["colors"].items()]
    variables += [f"--font-{key}:'{value}'" for key, value in tokens["fonts"].items()]
    (assets / "tokens.css").write_text(
        f"/* Generated from {tokens['name']}; do not edit independently. */\n"
        + ":root{" + ";".join(variables) + "}\n", encoding="utf-8"
    )
    (assets / "design.json").write_text(json.dumps(tokens, indent=2) + "\n", encoding="utf-8")
    stamp_demolab_version(out)
    version_assets(out)


def plotting_prelude() -> str:
    """Inline small plotting helpers; reports use the repository environment."""
    source = TEMPLATES_ROOT / "matplotlib-figures"
    defaults = {}
    for line in (source / "editorial.mplstyle").read_text().splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, value = (part.strip() for part in line.split(":", 1))
        try:
            value = ast.literal_eval(value)
        except (ValueError, SyntaxError):
            pass
        defaults[key] = value
    style = (source / "style.py").read_text(encoding="utf-8")
    style = style[style.index('import json'):]
    style = style.replace('Path(__file__).resolve().parents[2] / "design"', 'Path(__file__).resolve().parent')
    style = style.replace('ROOT / "tokens.json"', 'ROOT / "assets/design.json"')
    style = style.replace('ROOT = ', f'STYLE_DEFAULTS = {pformat(defaults)}\n\nROOT = ', 1)
    style = style.replace('fname=str(Path(__file__).with_name("editorial.mplstyle"))', 'rc=STYLE_DEFAULTS')
    return style


def create_report(out: Path, format: str) -> None:
    if format not in TARGETS:
        raise ValueError("Format must be article, blog or slides")
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise ValueError("Output directory must be absent or empty; refusing to overwrite files")
    out.mkdir(parents=True, exist_ok=True)
    copy_assets(out, format)
    (out / "assets/figures").mkdir()
    (out / "assets/evidence.json").write_text(json.dumps({
        "schema": "pinglab.report-evidence/v1", "kind": "unbound",
        "description": "No scientific evidence has been selected yet."
    }, indent=2) + "\n")
    (out / "figures.py").write_text(
        '"""Report-owned plotting. Run from the repository environment.\n'
        'Read selected analysis evidence; never compute new scientific measurements here.\n"""\n'
        + plotting_prelude()
        + '\n\nif __name__ == "__main__":\n'
        + '    raise SystemExit("Bind assets/evidence.json to analysis evidence and implement figure rendering.")\n'
    )
    shutil.copyfile(TEMPLATES_ROOT / TARGETS[format] / "template.html", out / "index.html")
    stamp_demolab_version(out)
    version_assets(out)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--target", choices=tuple(TARGETS.values()), help="Output target; defaults to html-article")
    target.add_argument("--format", choices=tuple(TARGETS), help="Compatibility alias for --target")
    args = parser.parse_args()
    profile = args.format or {target: profile for profile, target in TARGETS.items()}[args.target or "html-article"]
    try:
        create_report(args.out.resolve(), profile)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(f"Created {profile}: {args.out.resolve() / 'index.html'}")


if __name__ == "__main__":
    main()
