"""Loopback-only static preview and live development for Demolab sites."""

import argparse
import json
import mimetypes
import re
import sys
import time
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import RLock
from urllib.parse import quote, unquote

from jinja2 import TemplateError

from build import DEMOLAB_ROOT, SCHEMA, build, prepare
from config import default_config, load_config
from report_images import prepare_report_images


@dataclass
class Site:
    root: Path
    base: str = "/"
    redirects: dict = field(default_factory=dict)
    reports: dict = field(default_factory=dict)
    watch: tuple = ()


def signature(paths):
    result = {}
    for path in paths:
        for file in path.rglob("*") if path.is_dir() else [path]:
            if "__pycache__" in file.parts or file.is_symlink():
                continue
            try:
                info = file.stat()
            except FileNotFoundError:
                continue
            result[file] = (info.st_mtime_ns, info.st_size)
    return result


class Server(ThreadingHTTPServer):
    def __init__(self, port, site, refresh=None):
        self.site = site
        self.refresh = refresh
        self.revision = time.time_ns()
        self.lock = RLock()
        self.images = {}
        self.previous = signature(site.watch)
        super().__init__(("127.0.0.1", port), Handler)

    def service_actions(self):
        if not self.refresh:
            return
        try:
            current = signature(self.site.watch)
            if current == self.previous:
                return
            self.previous = current
            with self.lock:
                site = self.refresh()
                self.site = site
                self.previous = signature(site.watch)
                self.images.clear()
                self.revision += 1
        except (ValueError, OSError, TemplateError) as exc:
            print(f"Preview update failed: {exc}", file=sys.stderr)


class Handler(BaseHTTPRequestHandler):
    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        try:
            with self.server.lock:
                status, headers, content = self.response()
        except (OSError, ValueError):
            return self.send_error(404)
        self.send_response(status)
        for key, value in headers.items():
            self.send_header(key, value)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(content)

    def response(self):
        site = self.server.site
        raw, mark, query = self.path.partition("?")
        if re.search(r"%(?![0-9a-fA-F]{2})", raw):
            return 400, {}, b""
        path = unquote(raw, errors="strict")

        def redirect(target):
            return 302, {"Location": quote(target) + mark + query}, b""

        if site.base != "/" and path in {"/", site.base[:-1]}:
            return redirect(site.base)
        if not path.startswith(site.base) or "//" in path or "\\" in path:
            raise ValueError
        key = path[len(site.base):]
        if self.server.refresh and key == "__demolab_revision":
            return 200, {"Content-Type": "text/plain"}, str(self.server.revision).encode()
        if any(part.startswith(".") for part in key.split("/")):
            raise ValueError
        if key.rstrip("/") in site.redirects:
            return redirect(site.base + site.redirects[key.rstrip("/")] + "/")

        slug, slash, tail = key.partition("/")
        root = site.root
        if slug in site.reports:
            if not slash:
                return redirect(path + "/")
            root = site.reports[slug]
            if tail not in {"", "index.html", "figures.py"} and not tail.startswith("assets/"):
                raise ValueError
            key = tail
        file = root / key
        if not key or key.endswith("/"):
            file /= "index.html"
        if file.resolve() != file or not file.is_relative_to(root):
            raise ValueError
        if file.is_dir():
            return redirect(path + "/")
        if not file.is_file():
            raise ValueError
        mime = mimetypes.guess_type(file.name)[0] or "application/octet-stream"
        if file.suffix in {".py", ".md"}:
            mime = "text/plain"
        content = file.read_bytes()
        if self.server.refresh and mime == "text/html":
            if slug in site.reports and key in {"", "index.html"}:
                cached = self.server.images.get(file)
                if cached is None or cached[0] != content:
                    cached = content, prepare_report_images(root, content.decode()).encode()
                    self.server.images[file] = cached
                content = cached[1]
            script = f"""<script>
setInterval(async () => {{
  try {{
    const r = await fetch('{site.base}__demolab_revision');
    if (r.ok && await r.text() !== '{self.server.revision}') location.reload();
  }} catch {{}}
}}, 800);
</script>""".encode()
            content = content.replace(b"</body>", script + b"</body>", 1) if b"</body>" in content else content + script
        if mime.startswith("text/"):
            mime += "; charset=utf-8"
        return 200, {"Content-Type": mime}, content

    def log_request(self, code="-", size="-"):
        if code != 200:
            super().log_request(code, size)


def serve(port, site, refresh=None):
    with Server(port, site, refresh) as server:
        print(f"Serving http://127.0.0.1:{server.server_port}{site.base}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


def develop(port, generate):
    """Render into a fresh private directory and keep the last valid preview."""
    with TemporaryDirectory() as work:
        active = None

        def refresh():
            nonlocal active
            staged = TemporaryDirectory(dir=work)
            try:
                site = generate(Path(staged.name) / "site")
            except Exception:
                staged.cleanup()
                raise
            if active:
                active.cleanup()
            active = staged
            return site

        try:
            serve(port, refresh(), refresh)
        finally:
            if active:
                active.cleanup()


def live_site(config_file, stage):
    config = load_config(config_file)
    prepare(config, stage, live=True)
    reports = {r.id: r.source for r in config.reports}
    watch = (config.file, config.homepage, *reports.values())
    return Site(stage.resolve() / "public", config.base_path, config.redirects, reports, watch)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["dev", "preview"], nargs="?", default="preview")
    parser.add_argument("--config", type=Path)
    parser.add_argument("--port", type=int)
    parser.add_argument("--no-build", action="store_true")
    args = parser.parse_args()
    try:
        config = load_config(args.config or default_config(DEMOLAB_ROOT.parent))
        port = args.port or config.preview_port
        if args.mode == "dev":
            if args.no_build:
                parser.error("--no-build applies only to preview")
            return develop(port, lambda stage: live_site(config.file, stage))
        if not args.no_build:
            build(config)
        receipt = json.loads((config.output / "publication.json").read_text())
        if receipt.get("schema") != SCHEMA or receipt.get("base_path") != config.base_path:
            parser.error("Build this publication before previewing it")
        serve(port, Site(config.output, config.base_path, receipt.get("redirects", {})))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
