"""Prepare report figure markup for live preview and portable exports."""

import math
import re
import struct
import sys
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree


def dimensions(path: Path):
    """Read only the header, even for a multi-megabyte scatter plot."""
    with path.open("rb") as stream:
        if path.suffix.lower() == ".png":
            header = stream.read(24)
            if len(header) == 24 and header.startswith(
                b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR"
            ):
                return struct.unpack(">II", header[16:])
        elif path.suffix.lower() == ".svg":
            match = re.search(rb"<svg\b[^>]*>", stream.read(16384))
            if match:
                root = ElementTree.fromstring(match[0].rstrip(b"/>") + b"/>")
                size = [
                    re.fullmatch(r"([0-9.]+)(px|pt)?", root.get(key, ""))
                    for key in ("width", "height")
                ]
                if all(size):
                    return tuple(
                        float(m[1]) * (4 / 3 if m[2] == "pt" else 1) for m in size
                    )
                _, _, w, h = map(
                    float, root.get("viewBox", "").replace(",", " ").split()
                )
                return w, h
    return 0, 0


class ReportImages(HTMLParser):
    def __init__(self, root, html, slides):
        super().__init__()
        self.slides = slides
        self.root = root.resolve()
        self.lines = [0] + [m.end() for m in re.finditer("\n", html)]
        self.edits = []
        self.link = None
        self.picture = False

    def handle_endtag(self, tag):
        if tag == "a":
            self.link = None
        elif tag == "picture":
            self.picture = False

    def handle_starttag(self, tag, attributes):
        if tag == "a":
            self.link = dict(attributes).get("href")
        elif tag == "picture":
            self.picture = True
        elif tag == "img" and not self.picture:
            attrs = dict(attributes)
            try:
                self.prepare(attrs)
            except (OSError, ValueError, OverflowError, ElementTree.ParseError):
                # An incomplete save should not prevent reading the rest of the report.
                return
            if attrs != dict(attributes):
                line, column = self.getpos()
                start = self.lines[line - 1] + column
                fields = [
                    k if v is None else f'{k}="{escape(v)}"' for k, v in attrs.items()
                ]
                self.edits.append(
                    (
                        start,
                        start + len(self.get_starttag_text()),
                        "<img " + " ".join(fields) + ">",
                    )
                )

    def prepare(self, attrs):
        src = attrs.get("src") or ""
        url = urlsplit(src)
        if (
            url.scheme
            or url.netloc
            or "srcset" in attrs
            or attrs.get("fetchpriority") == "high"
        ):
            return
        relative = Path(unquote(url.path))
        if relative.parts[:2] != ("assets", "figures") or ".." in relative.parts:
            return
        path = self.root / relative
        if not path.resolve().is_relative_to(self.root):
            return
        w, h = dimensions(path)
        if not (0 < w < math.inf and 0 < h < math.inf):
            return
        attrs.setdefault("loading", "lazy")
        attrs.setdefault("decoding", "async")
        # Decks use unlinked images on a larger canvas. Keep article SVG links intact.
        if (
            url.path.endswith(".svg")
            and (self.link == src or (self.slides and self.link is None))
            and path.stat().st_size >= 1024**2
        ):
            preview = path.with_suffix(".png")
            if (
                preview.resolve().is_relative_to(self.root)
                and preview.is_file()
                and preview.stat().st_size < path.stat().st_size
            ):
                pw, ph = dimensions(preview)
                minimum_width = 2560 if self.slides else 1400
                if (
                    pw >= minimum_width
                    and ph
                    and math.isclose(pw / ph, w / h, rel_tol=0.005)
                ):
                    attrs["src"] = url._replace(path=url.path[:-4] + ".png").geturl()
                    w, h = pw, ph
        if "width" not in attrs and "height" not in attrs:
            attrs.update(width=str(max(1, round(w))), height=str(max(1, round(h))))


def prepare_report_images(root: Path, html: str) -> str:
    slides = (root / "assets/slides.css").is_file()
    css = root / ("assets/slides.css" if slides else "assets/article.css")
    if not slides and (root / "assets/blog.css").is_file():
        css = root / "assets/blog.css"
    if (
        not css.is_file()
        or not css.resolve().is_relative_to(root.resolve())
        or "<img" not in html.lower()
    ):
        return html
    parser = ReportImages(root, html, slides)
    parser.feed(html)
    parser.close()
    for start, end, replacement in reversed(parser.edits):
        html = html[:start] + replacement + html[end:]
    # Older pinned styles shrink unloaded images to zero despite HTML dimensions.
    if (
        css.name == "article.css"
        and parser.edits
        and 'img[loading="lazy"]' not in css.read_text(encoding="utf-8")
    ):
        style = (
            '<style>.article-body .figure-visual img[loading="lazy"][width][height]'
            "{width:100%;object-fit:contain}"
            '.figure-with-caption>div:has(img[loading="lazy"]){max-width:100%}</style>'
        )
        html = html.replace("</head>", style + "</head>", 1)
    return html


if __name__ == "__main__":
    sys.stdout.write(prepare_report_images(Path(sys.argv[1]), sys.stdin.read()))
