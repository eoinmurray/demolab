"""Synchronise example listings from their source without executing it."""

import ast
import json
import re
import shutil
from html import escape
from pathlib import Path

DEMOLAB = Path(__file__).resolve().parents[1]
PLOTS = DEMOLAB / "templates/matplotlib-figures/example"
TUTORIAL = DEMOLAB / "templates/python-experiment/example"


def snippets():
    source = (PLOTS / "figures.py").read_text()
    functions = {
        f.name: f for f in ast.parse(source).body if isinstance(f, ast.FunctionDef)
    }
    colours = json.loads((PLOTS / "assets/design.json").read_text())["colors"]

    def recipe(name):
        pieces = [
            "import matplotlib.pyplot as plt",
            "import numpy as np",
            f"COLORS = {colours!r}",
            "",
        ]
        needed = set()

        def include(key):
            if key in needed:
                return
            needed.add(key)
            node = functions[key]
            for ref in ast.walk(node):
                if isinstance(ref, ast.Name) and ref.id in functions:
                    include(ref.id)
            pieces.append(ast.get_source_segment(source, node) + "\n")

        include(name)
        pieces.extend(
            [
                'with plt.rc_context({"figure.figsize": (9, 6.2), "font.size": 18,',
                '                     "axes.spines.top": False, "axes.spines.right": False,',
                '                     "legend.frameon": False,',
                '                     "axes.prop_cycle": plt.cycler(color=list(COLORS[k] for k in ("ink", "red", "blue")))}):',
                f"    fig = {name}()",
                f'    fig.savefig("{name}.svg")',
                "    plt.show()",
                "",
            ]
        )
        return "\n".join(pieces)

    return recipe


def refresh():
    recipe = snippets()
    for report in (PLOTS, TUTORIAL / "report"):
        assets = report / "assets"
        for file in ("source.css", "source.js"):
            shutil.copyfile(DEMOLAB / "design/assets/guides" / file, assets / file)
        (assets / "source").mkdir(exist_ok=True)

        def listing(match, report=report, assets=assets):
            key = match[1]
            if report == PLOTS:
                text = recipe(key)
            else:
                folder = report if key == "figures" else TUTORIAL / "code"
                text = (folder / f"{key}.py").read_text()
            (assets / "source" / f"{key}.txt").write_text(text)
            return f'<code data-source="{key}">{escape(text, quote=False)}</code>'

        page = report / "index.html"
        page.write_text(
            re.sub(
                r'<code data-source="(\w+)">.*?</code>',
                listing,
                page.read_text(),
                flags=re.S,
            )
        )


if __name__ == "__main__":
    refresh()
