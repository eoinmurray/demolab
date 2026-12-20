"""Prerender data-tex equations using bundled KaTeX and an embedded JS engine.

Run with: uv run --project DESIGN/tools DESIGN/tools/render_math.py REPORT/index.html
No external JavaScript runtime or browser-side math renderer is required.
"""
import argparse
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import shutil


def render_math(file: Path) -> int:
    import quickjs

    source = file.read_text(encoding="utf-8")
    line_offsets = [0]
    for line in source.splitlines(keepends=True):
        line_offsets.append(line_offsets[-1] + len(line))
    replacements = []
    design = Path(__file__).resolve().parents[1] / "design"
    vendor = design / "assets/katex"
    context = quickjs.Context()
    context.eval("var module = {exports: {}}; var exports = module.exports;\n" + (vendor / "katex.min.js").read_text(encoding="utf-8"))
    renderer = context.eval("(function(tex, display) { return module.exports.renderToString(tex, {displayMode: display, throwOnError: true, trust: false, strict: 'error', output: 'htmlAndMathml'}); })")
    stylesheet = "assets/math/katex.min.css"

    class Equations(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.active = None
            self.depth = 0
            self.has_stylesheet = False
            self.head_end = None

        def source_offset(self):
            line, column = self.getpos()
            return line_offsets[line - 1] + column

        def handle_starttag(self, tag, pairs):
            attrs = dict(pairs)
            if tag == "link" and attrs.get("href") == stylesheet and attrs.get("rel") == "stylesheet":
                self.has_stylesheet = True
            if self.active:
                if "data-tex" in attrs:
                    raise ValueError("Nested data-tex elements are unsupported")
                if tag == self.active[1]:
                    self.depth += 1
                return
            if "data-tex" not in attrs:
                return
            if tag not in ("div", "span"):
                raise ValueError("Use a div or span for data-tex equations")
            tex = attrs["data-tex"] or ""
            if not tex.strip() or "$" in tex:
                raise ValueError("data-tex requires a nonempty expression without dollar delimiters")
            if not (attrs.get("aria-label") or "").strip():
                raise ValueError("Every equation requires a plain-language aria-label")
            try:
                rendered = renderer(tex, tag == "div")
            except quickjs.JSException as error:
                raise ValueError(f"KaTeX: {error}") from error
            attrs["data-math-rendered"] = "true"
            attrs["role"] = "math"
            opening = "<" + tag + "".join(
                f' {key}="{escape(value, quote=True)}"' if value is not None else f" {key}"
                for key, value in attrs.items()
            ) + ">"
            markup = opening + rendered + f"</{tag}>"
            self.active = (self.source_offset(), tag, markup)
            self.depth = 1

        def handle_startendtag(self, tag, attrs):
            if "data-tex" in dict(attrs):
                raise ValueError("Equation elements require an explicit closing tag")

        def handle_endtag(self, tag):
            if tag == "head" and not self.active:
                self.head_end = self.source_offset()
            if self.active and tag == self.active[1]:
                self.depth -= 1
                if self.depth == 0:
                    start, _, markup = self.active
                    end = source.index(">", self.source_offset()) + 1
                    replacements.append((start, end, markup))
                    self.active = None

    parser = Equations()
    parser.feed(source)
    parser.close()
    if parser.active:
        raise ValueError("Unclosed data-tex equation element")
    # Validate every expression before touching the document or its assets.
    if not replacements:
        return 0
    count = len(replacements)
    if not parser.has_stylesheet:
        position = parser.head_end if parser.head_end is not None else 0
        replacements.append((position, position, f'<link rel="stylesheet" href="{stylesheet}">'))
    for start, end, markup in sorted(replacements, reverse=True):
        source = source[:start] + markup + source[end:]
    asset_dir = file.parent / "assets/math"
    asset_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(vendor / "katex.min.css", asset_dir / "katex.min.css")
    shutil.copyfile(vendor / "LICENSE", asset_dir / "LICENSE")
    shutil.copytree(vendor / "fonts", asset_dir / "fonts", dirs_exist_ok=True)
    file.write_text(source, encoding="utf-8")
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        count = render_math(args.file.resolve())
    except (OSError, ValueError, ImportError) as error:
        parser.exit(1, f"{error}\n")
    print(f"Prerendered {count} KaTeX equations as HTML/MathML; runtime is offline.")


if __name__ == "__main__":
    main()
