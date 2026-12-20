"""Repository-owned configuration for reusable publishing tools."""

import re
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

import yaml


class UniqueLoader(yaml.SafeLoader):
    """Reject duplicate settings rather than silently accepting the last value."""


def unique_mapping(loader, node, deep=False):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if not isinstance(key, str):
            raise ValueError("YAML configuration keys must be strings")
        if key in result:
            raise ValueError(f"Duplicate configuration key: {key}")
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


UniqueLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping
)


def base_path(value):
    if not isinstance(value, str) or not re.fullmatch(r"/[A-Za-z0-9._~/-]*", value):
        raise ValueError("base_path must be a URL path such as / or /pinglab/")
    if "//" in value or any(part in {".", ".."} for part in value.split("/")):
        raise ValueError("base_path cannot contain repeated slashes or traversal")
    return value.rstrip("/") + "/"


def text(value, label, *, optional=False):
    if value is None and optional:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a nonempty string")
    return value.strip()


def public_profile(value):
    if not isinstance(value, dict) or set(value) - {"name", "affiliation", "links"}:
        raise ValueError("publishing.profile accepts only name, affiliation and links")
    profile = {
        key: text(value[key], f"profile.{key}")
        for key in ("name", "affiliation") if key in value
    }
    links = value.get("links", [])
    if not isinstance(links, list):
        raise ValueError("profile.links must be a list")
    for link in links:
        if not isinstance(link, dict) or set(link) != {"label", "url"}:
            raise ValueError("Each profile link requires label and url")
        label = text(link["label"], "profile link label")
        url = text(link["url"], "profile link URL")
        if re.search(r"[\s\x00-\x1f\x7f\\]", url):
            raise ValueError("Invalid character in profile link URL")
        parts = urlsplit(url)
        if parts.scheme == "https" and parts.hostname and parts.username is None:
            # Accessing port also checks its syntax and range.
            if parts.port == 0:
                raise ValueError("Invalid profile link port")
        elif not re.fullmatch(r"mailto:[^@/?#]+@[^@/?#]+", url):
            raise ValueError("Use HTTPS or a mailto address for profile links")
        profile.setdefault("links", []).append({"label": label, "url": url})
    return profile


def relative_path(root, value, label):
    raw = Path(text(value, label))
    if raw.is_absolute() or ".." in raw.parts or str(raw) == ".":
        raise ValueError(
            f"{label} must be a relative path inside the configuration directory"
        )
    candidate = root / raw
    if any(path.is_symlink() for path in (candidate, *candidate.parents)):
        raise ValueError(f"{label} must not use symlinks")
    resolved = candidate.resolve()
    if not resolved.is_relative_to(root):
        raise ValueError(f"{label} escapes the configuration directory")
    return resolved


def report_date(value):
    if value is None:
        return None
    if type(value) is date:
        return value.isoformat()
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}(?:-\d{2})?", value):
        raise ValueError("report date must be YYYY-MM or YYYY-MM-DD")
    try:
        date.fromisoformat(value + "-01" if len(value) == 7 else value)
        return value
    except ValueError as error:
        raise ValueError("report date must be a valid calendar date") from error


@dataclass(frozen=True)
class Report:
    id: str
    source: Path
    title: str | None
    description: str | None
    format: str
    date: str | None


@dataclass(frozen=True)
class Config:
    file: Path
    output: Path
    title: str
    description: str
    base_path: str
    custom_domain: str | None
    preview_port: int
    reports: tuple[Report, ...]
    homepage: Path
    redirects: dict[str, str]
    profile: dict


def default_config(root=None):
    if root is None:
        platform = Path(__file__).resolve().parents[1]
        # Releases omit the host configuration. Source checkouts include it.
        root = platform if (platform / "demolab.yaml").is_file() else platform.parent
    current = root / "demolab.yaml"
    legacy = root / "system.yaml"
    if legacy.exists():
        if current.exists():
            raise ValueError("Both demolab.yaml and system.yaml exist. Select one with --config.")
        print("system.yaml is deprecated. Rename it to demolab.yaml.", file=sys.stderr)
        return legacy
    return current


def load_config(file):
    file = Path(file).resolve()
    try:
        with file.open(encoding="utf-8") as handle:
            data = yaml.load(handle, Loader=UniqueLoader)
    except yaml.YAMLError as error:
        raise ValueError(f"Invalid YAML: {error}") from error
    if (
        not isinstance(data, dict)
        or type(data.get("schema_version")) is not int
        or data["schema_version"] != 1
    ):
        raise ValueError(f"{file.name} requires schema_version: 1")
    settings = data.get("publishing", {})
    if not isinstance(settings, dict):
        raise ValueError("publishing must be a mapping")
    allowed = {
        "homepage",
        "redirects",
        "title",
        "description",
        "profile",
        "output_dir",
        "base_path",
        "custom_domain",
        "preview_port",
    }
    if set(settings) - allowed:
        raise ValueError(
            f"Unknown publishing settings: {sorted(set(settings) - allowed)}"
        )
    output = relative_path(
        file.parent, settings.get("output_dir", ".build/site"), "output_dir"
    )
    workspace = relative_path(file.parent, ".build", "build workspace")
    if output == workspace or (
        output.is_relative_to(workspace) and output != workspace / "site"
    ):
        raise ValueError("Only .build/site can be used as output inside .build")
    homepage = Path(__file__).resolve().parents[1] / "templates/html-homepage/starter"
    if "homepage" in settings:
        homepage = relative_path(file.parent, settings["homepage"], "homepage")
    if not (homepage / "index.html").exists() and (homepage / "index.astro").exists():
        raise ValueError(f"{homepage} uses a legacy Astro homepage. Follow UPDATE.md to migrate a copy to index.html.")
    if (
        not (homepage / "index.html").is_file()
        or (homepage / "index.html").is_symlink()
    ):
        raise ValueError(f"Missing homepage entry: {homepage / 'index.html'}")
    if any(
        homepage.is_relative_to(p) or p.is_relative_to(homepage)
        for p in (workspace, output)
    ):
        raise ValueError("Homepage must not overlap build workspace or output")
    domain = text(settings.get("custom_domain"), "custom_domain", optional=True)
    if domain and not re.fullmatch(
        r"[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?", domain
    ):
        raise ValueError("custom_domain must be a hostname without a scheme or path")
    prefix = base_path(settings.get("base_path", "/"))
    if domain and prefix != "/":
        raise ValueError("A custom_domain requires base_path: /")
    port = settings.get("preview_port", 3000)
    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError("preview_port must be an integer from 1 to 65535")
    reports, identifiers = selected_reports(
        data.get("reports", []), file.parent, workspace, output
    )
    redirects = legacy_redirects(settings.get("redirects", {}), identifiers, reports)
    return Config(
        file,
        output,
        text(settings.get("title", "Reports"), "publishing title"),
        text(
            settings.get("description", "Scientific articles, blog posts and presentations."),
            "publishing description",
        ),
        prefix,
        domain,
        port,
        tuple(reports),
        homepage,
        redirects,
        public_profile(settings.get("profile", {})),
    )


def selected_reports(rows, root, workspace, output):
    if not isinstance(rows, list):
        raise ValueError("reports must be a list")
    reports, identifiers = [], set()
    for row in rows:
        if not isinstance(row, dict) or set(row) - {
            "id",
            "path",
            "title",
            "description",
            "format",
            "publish",
            "date",
        }:
            raise ValueError(
                "Each report requires a mapping with id, path, format and publish"
            )
        identifier = text(row.get("id"), "report id")
        if (
            not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", identifier)
            or identifier in identifiers
        ):
            raise ValueError(
                f"Report IDs must be unique lowercase URL slugs: {identifier}"
            )
        if identifier in {"assets", "cname"}:
            raise ValueError(f"Report ID {identifier} is reserved for catalogue files")
        identifiers.add(identifier)
        source = relative_path(root, row.get("path"), "report path")
        if (
            source.is_relative_to(workspace)
            or source.is_relative_to(output)
            or output.is_relative_to(source)
        ):
            raise ValueError(
                "Publication output and report source directories must not overlap"
            )
        if row.get("format") not in {"article", "blog", "slides"}:
            raise ValueError("report format must be article, blog or slides")
        if type(row.get("publish", False)) is not bool:
            raise ValueError("publish must be true or false")
        title = text(row.get("title"), "report title", optional=True)
        description = text(row.get("description"), "report description", optional=True)
        published_date = report_date(row.get("date"))
        if row.get("publish", False):
            reports.append(
                Report(
                    identifier,
                    source,
                    title,
                    description,
                    row["format"],
                    published_date,
                )
            )
    return reports, identifiers


def legacy_redirects(redirects, identifiers, reports):
    if not isinstance(redirects, dict):
        raise ValueError("redirects must map old routes to report IDs")
    for route, target in redirects.items():
        if (
            not re.fullmatch(r"[a-z0-9-]+(?:/[a-z0-9-]+)*", route)
            or route.split("/")[0] in identifiers | {"assets", "cname"}
            or target not in [r.id for r in reports]
        ):
            raise ValueError(f"Invalid redirect or unpublished target: {route}")
    return redirects
