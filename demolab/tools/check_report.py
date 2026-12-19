"""Check local HTML/CSS assets, anchors and image alternatives."""
import argparse
import ast
import json
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

CSS_REFERENCES = re.compile(r'''url\(\s*['"]?([^'"\s)]+)['"]?\s*\)|@import\s+['"]([^'"]+)['"]''')


def check_python(file: Path, root: Path) -> list[str]:
    """Reject platform imports, explicit platform paths and import-path mutation.

    This is a static guard, not a sandbox: relocation checks must cover computed
    paths and custom dynamic loaders too. Never execute submitted code here.
    """
    platforms = {"system", "demolab"}
    label = str(file.relative_to(root))
    try:
        tree = ast.parse(file.read_text(encoding="utf-8"), filename=label)
    except (SyntaxError, UnicodeError) as error:
        return [f"{label}: invalid Python: {error}"]
    issues = []
    docstrings = {id(node.value) for node in ast.walk(tree)
                  if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
                  and isinstance(node.value.value, str)}
    parents = {id(child): parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
    for node in ast.walk(tree):
        modules = []
        if isinstance(node, ast.Import):
            modules = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            modules = [node.module or ""] + [f"{node.module}.{alias.name}" for alias in node.names]
        if any(platforms.intersection(name.split(".")) for name in modules):
            issues.append(f"{label}:{node.lineno}: imports from Demolab or its predecessor are forbidden")
        if any(re.match(r"experiments\.exp\d{3}\.code\.(compute|analyse|present|recipe)(?:\.|$)", name) for name in modules):
            issues.append(f"{label}:{node.lineno}: read saved evidence; do not import scientific execution stages or recipe defaults")
        if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("pingstore") and any(alias.name in {"stage_run", "live_stage"} for alias in node.names):
            issues.append(f"{label}:{node.lineno}: rendering must not create scientific runs")
        if isinstance(node, ast.Attribute) and ast.unparse(node) == "sys.path":
            issues.append(f"{label}:{node.lineno}: use included local modules, not sys.path changes")
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docstrings:
            value = node.value.replace("\\", "/")
            parent = parents.get(id(node))
            platform_root = value in platforms and isinstance(parent, ast.Call) and ast.unparse(parent.func).split(".")[-1] in ("Path", "import_module", "__import__")
            if ("/" in value and platforms.intersection(value.split("/"))) or value.startswith(("system.", "demolab.")) or platform_root or value == "PYTHONPATH":
                issues.append(f"{label}:{node.lineno}: platform paths/imports and PYTHONPATH overrides are forbidden")
    return issues


def check_report(directory: Path, *, published: bool = False) -> list[str]:
    root = directory.resolve()
    issues: list[str] = []
    references: list[tuple[Path, str, bool]] = []
    anchors: dict[Path, set[str]] = {}
    version_key = "demolab-version"
    version_metadata = []
    version_badges = []
    try:
        design = json.loads((root / "assets/design.json").read_text())
        if "demolab_version" not in design:
            version_key = "system-version"
        version = design.get(version_key.replace("-", "_"))
        if "system_version" in design and design["system_version"] != version:
            issues.append("Conflicting version fields in assets/design.json")
        if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+", version):
            issues.append("assets/design.json must pin demolab_version as MAJOR.MINOR.PATCH")
    except (OSError, ValueError, AttributeError) as error:
        version = None
        issues.append(f"Missing or invalid assets/design.json: {error}")
    allowed = {"index.html", "assets"} | (set() if published else {"figures.py"})
    ignored = {"__pycache__", ".DS_Store", ".git"}
    for path in root.iterdir():
        if path.name not in allowed | ignored:
            layout = "index.html and assets/" if published else "index.html, figures.py and assets/"
            issues.append(f"Unexpected report root entry: {path.name}; keep {layout} only")
    if re.fullmatch(r"exp\d{3}", root.parent.name) and (root.parent / "code/present.py").exists():
        issues.append("Move scientific work from code/present.py into analyse.py; report/figures.py owns rendering")
    if not published and not (root / "figures.py").is_file():
        # A paired article uses the slide generator only during authoring.
        if root.name != "article" or not (root.parent / "slides/figures.py").is_file():
            issues.append("Missing report-owned figures.py")
    if not (root / "assets").is_dir():
        issues.append("Missing assets/ directory")
    manifest = root / "assets/evidence.json"
    try:
        evidence = json.loads(manifest.read_text())
        if evidence.get("schema") != "pinglab.report-evidence/v1" or evidence.get("kind") not in {"unbound", "synthetic", "experiment"}:
            issues.append("assets/evidence.json: invalid report evidence manifest")
        elif evidence["kind"] == "experiment":
            experiment = evidence.get("experiment")
            analysis = evidence.get("analysis_run")
            computes = evidence.get("compute_runs")
            if not isinstance(experiment, str) or not re.fullmatch(r"exp\d{3}", experiment) or not isinstance(analysis, str) or not analysis:
                issues.append("Experiment reports must pin an experiment and analysis_run in assets/evidence.json")
            elif re.fullmatch(rf"{experiment}/(?:live|archive/(?!run[0-9]+/)[a-z0-9][a-z0-9_-]*)/analyse", analysis):
                prefix = analysis.rsplit("/", 1)[0]
                if computes != {"compute": f"{prefix}/compute"}:
                    issues.append("Analysis and compute must use the same workspace")
                hashes = evidence.get("fingerprints")
                if not isinstance(hashes, dict) or set(hashes) != {"compute", "analyse"} or any(
                    not isinstance(value, str) or not re.fullmatch("[a-f0-9]{64}", value)
                    for value in hashes.values()
                ):
                    issues.append("Expected SHA-256 fingerprints for both stages")
                elif not published and root.parent.name == experiment:
                    data = root.parent / "data"
                    slot = data / prefix.split("/", 1)[1]
                    if data.exists() and (
                        not all((slot / stage / "run.json").is_file() for stage in hashes)
                        or json.loads((slot / "fingerprints.json").read_text()) != hashes
                    ):
                        issues.append("Report evidence is stale or missing. Check analysis and redraw figures.")
            else:
                if not re.fullmatch(rf"{experiment}/run\d{{3,}}/analyse", analysis):
                    issues.append("Expected a live, archived or numbered analysis reference")
                if not isinstance(computes, dict) or not computes or any(
                    not isinstance(value, str) or not (
                        re.fullmatch(r"exp\d{3}/run\d{3,}/compute(?:-phase-[a-z][a-z0-9-]*)?", value)
                        or (not value.startswith(experiment + "-") and re.fullmatch(r"exp\d{3}-r\d{3,}-compute", value))
                    )
                    for value in computes.values()
                ):
                    issues.append("Experiment reports must record compute input IDs in assets/evidence.json")
            if re.fullmatch(r"exp\d{3}", root.parent.name) and experiment != root.parent.name:
                issues.append("Evidence experiment must match the owning experiment directory")
    except (OSError, ValueError, AttributeError) as error:
        issues.append(f"Missing or invalid assets/evidence.json: {error}")

    def css_references(source: str, file: Path) -> None:
        references.extend((file, match[0] or match[1], True) for match in CSS_REFERENCES.findall(source))

    class Document(HTMLParser):
        def __init__(self, file: Path):
            super().__init__(convert_charrefs=True)
            self.file = file
            self.ids: set[str] = set()
            anchors[file] = self.ids

        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            if self.file == root / "index.html":
                for key in ("demolab-version", "system-version"):
                    if tag == "meta" and attrs.get("name") == key:
                        version_metadata.append((key, attrs.get("content")))
                    if f"data-{key}" in attrs:
                        version_badges.append((key, attrs[f"data-{key}"]))
                        if key not in attrs.get("class", "").split():
                            issues.append(f"Version label must use the {key} class")
            label = str(self.file.relative_to(root))
            identifier = attrs.get("id")
            if identifier:
                if identifier in self.ids:
                    issues.append(f"{label}: duplicate id {identifier}")
                self.ids.add(identifier)
            if tag == "base":
                issues.append(f"{label}: base URLs are unsupported")
            if tag == "img" and "alt" not in attrs:
                issues.append(f"{label}: image missing alt")
            if tag == "style":
                issues.append(f"{label}: use local stylesheets so dependencies can be checked")
            css_references(attrs.get("style") or "", self.file)
            if "data-tex" in attrs and "data-math-rendered" not in attrs:
                issues.append(f"{label}: equation needs prerendering")
            for name in ("href", "src", "poster", "data"):
                if attrs.get(name):
                    references.append((self.file, attrs[name], not (tag == "a" and name == "href")))
            for candidate in (attrs.get("srcset") or "").split(","):
                if candidate.strip():
                    references.append((self.file, candidate.strip().split()[0], True))

        handle_startendtag = handle_starttag

    def walk(directory):
        for path in sorted(directory.iterdir()):
            if path.name in {".venv", "pyproject.toml", "uv.lock", "requirements.txt", "Pipfile", "Pipfile.lock"}:
                issues.append(f"Use the repository environment; no report dependency projects: {path.relative_to(root)}")
            if path.name in (".venv", "__pycache__", ".git"):
                continue
            if path.is_symlink():
                issues.append(f"Symlink is not portable: {path.relative_to(root)}")
            elif path.is_dir():
                yield from walk(path)
            else:
                yield path

    files = list(walk(root))
    if root / "index.html" not in files:
        issues.append("Missing index.html")
    for file in files:
        if file.suffix.lower() in {".npz", ".npy", ".h5", ".hdf5", ".pt", ".pth", ".ckpt", ".pkl", ".pickle", ".safetensors"}:
            issues.append(f"Scientific data belongs in experiment data/, not reports: {file.relative_to(root)}")
        if file.suffix == ".py":
            if file != root / "figures.py":
                issues.append(f"Keep plotting source in figures.py; inline small helpers: {file.relative_to(root)}")
            issues.extend(check_python(file, root))
        elif file.suffix == ".css":
            css_references(file.read_text(encoding="utf-8"), file)
        elif file.suffix == ".html":
            parser = Document(file)
            parser.feed(file.read_text(encoding="utf-8"))
            parser.close()
    if version_metadata != [(version_key, version)] or version_badges != [(version_key, version)]:
        issues.append("index.html must contain one version meta tag and visible version label matching assets/design.json")
    for file, value, asset in references:
        try:
            url = urlsplit(value)
        except ValueError:
            issues.append(f"Invalid URL: {value}")
            continue
        if url.scheme and url.scheme != "file" or url.netloc:
            if asset and url.scheme != "data":
                issues.append(f"External runtime asset: {value}")
            if not asset and url.scheme not in ("https", "http", "mailto", "tel") and not url.netloc:
                issues.append(f"Unsupported link: {value}")
            continue
        if value.startswith("/") or url.scheme:
            issues.append(f"Absolute local path: {value}")
            continue
        target = (file.parent / unquote(url.path)).resolve() if url.path else file
        if not target.is_relative_to(root):
            issues.append(f"Asset escapes report directory: {value}")
            continue
        if not target.exists():
            issues.append(f"{file.relative_to(root)}: missing {value}")
            continue
        if target.is_dir():
            target /= "index.html"
        if not target.is_file():
            issues.append(f"Missing directory index: {value}")
            continue
        if url.fragment and target.suffix == ".html" and unquote(url.fragment) not in anchors.get(target, set()):
            issues.append(f"{file.relative_to(root)}: missing anchor {value}")
    return issues


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--published", action="store_true", help="Require only index.html and assets/ at the root")
    args = parser.parse_args()
    try:
        issues = check_report(args.directory, published=args.published)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    if issues:
        parser.exit(1, "\n".join(issues) + "\n")
    print("Checked local HTML/CSS assets, Python platform dependencies, anchors and image alternatives. Visual review still required.")


if __name__ == "__main__":
    main()
