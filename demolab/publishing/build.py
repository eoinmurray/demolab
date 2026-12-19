"""Prepare portable reports and build their homepage through Bun/Astro."""

import argparse
import fcntl
import json
import os
import shutil
import subprocess
import sys
from contextlib import contextmanager
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

from config import default_config, load_config
from validate_site import validate_site

DEMOLAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEMOLAB_ROOT / "tools"))
from export_report import export_report  # noqa: E402 (local tools path above)

SCHEMA = "pinglab.publication/v1"


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_title = False
        self.title = []
        self.description = ""
        self.slides = 0
        self.version = ""

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "title":
            self.in_title = True
        if tag == "section" and "slide" in attrs.get("class", "").split():
            self.slides += 1
        if tag == "meta" and attrs.get("name") == "description":
            self.description = attrs.get("content", "")
        if tag == "meta" and attrs.get("name") in ("demolab-version", "system-version"):
            if self.version and self.version != attrs.get("content"):
                raise ValueError("Conflicting report version metadata")
            self.version = attrs.get("content", "")

    def handle_data(self, value):
        if self.in_title:
            self.title.append(value)

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False


@contextmanager
def build_lock(config):
    workspace = config.file.parent / ".build"
    workspace.mkdir(exist_ok=True)
    with (workspace / "publishing.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


@contextmanager
def staging_directory(config):
    """Reuse the reserved staging area under the writer lock, even after a crash."""
    work = config.file.parent / ".build/staging"
    if work.exists():
        if not (work / ".publisher").is_file():
            raise ValueError(f"Refusing to replace unmanaged staging directory: {work}")
        previous = work / "previous"
        if previous.exists() and not config.output.exists():
            previous.rename(config.output)
        shutil.rmtree(work)
    work.mkdir()
    (work / ".publisher").touch()
    try:
        yield work
    finally:
        if not (work / "previous").exists() or config.output.exists():
            shutil.rmtree(work)


def check_output(output):
    if not output.exists():
        return
    if not output.is_dir():
        raise ValueError(f"Output is not a directory: {output}")
    if not any(output.iterdir()):
        return
    try:
        receipt = json.loads((output / "publication.json").read_text())
    except (OSError, ValueError) as error:
        raise ValueError(f"Refusing to replace unmanaged output: {output}") from error
    if not isinstance(receipt, dict) or receipt.get("schema") != SCHEMA:
        raise ValueError(f"Refusing to replace unmanaged output: {output}")


def describe(config):
    return dict(
        title=config.title,
        description=config.description,
        base_path=config.base_path,
        custom_domain=config.custom_domain,
        preview_port=config.preview_port,
        config_file=str(config.file),
        output_dir=str(config.output),
    )


def prepare(config, directory, *, live=False):
    """Export reports and public metadata; HTML rendering belongs to Astro."""
    directory = Path(directory).resolve()
    if any(
        directory.is_relative_to(report.source)
        or report.source.is_relative_to(directory)
        for report in config.reports
    ):
        raise ValueError("Preparation directory must not overlap a report source")
    reusable = live and directory == config.file.parent / ".build/dev"
    if directory.exists() and any(directory.iterdir()) and not reusable:
        raise ValueError("Preparation directory must be absent or empty")
    public = directory / "public"
    if reusable and (directory / "live-reports.json").is_file() and public.is_dir():
        shutil.rmtree(public)
    public.mkdir(parents=True, exist_ok=live)
    reports = []
    for report in config.reports:
        metadata = Metadata()
        metadata.feed((report.source / "index.html").read_text(encoding="utf-8"))
        actual_format = "slides" if metadata.slides else "article"
        if actual_format != report.format:
            raise ValueError(f"Report format disagrees with HTML: {report.id}")
        if not live:
            export_report(report.source, public / report.id)
        reports.append(
            dict(
                id=report.id,
                title=report.title
                or " ".join("".join(metadata.title).split())
                or report.id,
                description=report.description or metadata.description,
                format=report.format,
                date=report.date,
                slides=metadata.slides,
                demolab_version=metadata.version,
                system_version=metadata.version,
            )
        )
    source = config.homepage / "public"
    reserved = {"index.html", "publication.json", "cname", "_astro", "node_modules"}
    reserved.update(r.id for r in config.reports)
    reserved.update(route.split("/")[0] for route in config.redirects)
    for item in (source, *source.rglob("*")):
        if item.is_symlink() or item.name.startswith("."):
            raise ValueError(f"Unsafe homepage asset: {item}")
        if item.parent == source and item.name.lower() in reserved:
            raise ValueError(f"Homepage asset conflicts with publication: {item.name}")
    if source.exists():
        shutil.copytree(source, public, dirs_exist_ok=True)
    link_color = json.loads((DEMOLAB_ROOT / "design/tokens.json").read_text())["colors"][
        "red"
    ]
    for route, target in config.redirects.items():
        dest = public / route
        dest.mkdir(parents=True, exist_ok=True)
        href = "../" * len(route.split("/")) + target + "/"
        (dest / "index.html").write_text(
            f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url={href}">'
            f'<title>Moved</title><a style="color:{link_color}" href="{href}">Open report</a>'
        )
    (directory / "homepage.json").write_text(json.dumps({"root": str(config.homepage)}))
    (public / ".nojekyll").touch()
    if config.custom_domain:
        (public / "CNAME").write_text(config.custom_domain + "\n")
    elif live:
        (public / "CNAME").unlink(missing_ok=True)
    version = (DEMOLAB_ROOT / "VERSION").read_text().strip()
    receipt = dict(
        schema=SCHEMA,
        created_at=datetime.now(timezone.utc).isoformat(),
        demolab_version=version,
        system_version=version,
        title=config.title,
        description=config.description,
        base_path=config.base_path,
        custom_domain=config.custom_domain,
        preview_port=config.preview_port,
        redirects=config.redirects,
        reports=reports,
    )
    if config.profile:
        receipt["profile"] = config.profile
    data = json.dumps(receipt, indent=2, ensure_ascii=False) + "\n"
    (public / "publication.json").write_text(data)
    (directory / "catalogue.json").write_text(data)
    if live:
        # Private development routing data never enters the public artifact.
        (directory / "live-reports.json").write_text(
            json.dumps({report.id: str(report.source) for report in config.reports})
        )
    return receipt


def build(config):
    """Build through Astro; preserve the last good publication on any failure."""
    with build_lock(config):
        config.output.parent.mkdir(parents=True, exist_ok=True)
        with staging_directory(config) as stage:
            check_output(config.output)
            work = stage / "astro"
            receipt = prepare(config, work)
            astro = Path(__file__).parent / "node_modules/astro/bin/astro.mjs"
            if not astro.is_file():
                raise ValueError(
                    "Install the homepage dependencies first: bun install --cwd demolab/publishing"
                )
            subprocess.run(
                ["bun", "--bun", str(astro.resolve()), "build"],
                cwd=Path(__file__).parent,
                env={
                    **os.environ,
                    "PUBLICATION_STAGE": str(work),
                    "ASTRO_TELEMETRY_DISABLED": "1",
                },
                check=True,
            )
            staging = work / "site"
            if not (staging / "index.html").is_file():
                raise ValueError("Astro did not produce the catalogue homepage")
            validate_site(staging, config)
            previous = stage / "previous"
            if config.output.exists():
                config.output.rename(previous)
            try:
                staging.rename(config.output)
            except OSError:
                if previous.exists():
                    previous.rename(config.output)
                raise
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--describe",
        action="store_true",
        help="Print resolved publishing options as JSON",
    )
    mode.add_argument(
        "--prepare", type=Path, help="Prepare report assets and metadata for Astro"
    )
    parser.add_argument(
        "--live",
        action="store_true",
        help="Serve source reports directly in development",
    )
    args = parser.parse_args()
    try:
        config = load_config(args.config or default_config(DEMOLAB_ROOT.parent))
        if args.live and args.prepare is None:
            raise ValueError("--live requires --prepare")
        if args.describe:
            print(json.dumps(describe(config)))
        elif args.prepare is not None:
            with build_lock(config):
                prepare(config, args.prepare, live=args.live)
            print(json.dumps(describe(config)))
        else:
            result = build(config)
            print(
                f"Built {len(result['reports'])} reports with Astro in {config.output}"
            )
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
