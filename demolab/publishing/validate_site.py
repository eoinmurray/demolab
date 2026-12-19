"""Check static homepage assets and routes before replacing a publication."""

import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        self.urls.extend(
            value for key, value in attrs if key in {"href", "src", "poster"} and value
        )


def validate_site(root: Path, config):
    # The report exporter already validates each standalone report and its assets.
    def check(file, url):
        parsed = urlsplit(url)
        if parsed.scheme or parsed.netloc or not parsed.path:
            return
        path = unquote(parsed.path)
        if path.startswith("/"):
            if not path.startswith(config.base_path):
                raise ValueError(f"Link outside base path: {url}")
            target = root / path.removeprefix(config.base_path)
        else:
            target = file.parent / path
        target = target.resolve()
        if target.is_dir():
            target /= "index.html"
        if not target.is_relative_to(root) or not target.is_file():
            raise ValueError(f"Broken local link in {file.relative_to(root)}: {url}")

    index = root / "index.html"
    for report in config.reports:
        check(index, report.id + "/")
    report_ids = {report.id for report in config.reports}
    for file in root.rglob("*"):
        if file.relative_to(root).parts[0] in report_ids or not file.is_file():
            continue
        if file.suffix == ".html":
            links = Links()
            links.feed(file.read_text())
            for url in links.urls:
                check(file, url)
        elif file.suffix == ".css":
            for url in re.findall(
                r"""url\(\s*["']?([^"')]+)["']?\s*\)""", file.read_text()
            ):
                check(file, url.strip())
