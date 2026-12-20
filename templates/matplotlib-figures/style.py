"""Template source. Use the report starter to copy helpers into figures.py.

Never import this module from a report or standalone plotting script.
"""
import json
from contextlib import contextmanager
from pathlib import Path

import matplotlib as mpl
from matplotlib import font_manager
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2] / "design"
TOKENS = json.loads((ROOT / "tokens.json").read_text())
COLORS = TOKENS["colors"]


@contextmanager
def style(profile="article"):
    """Apply local styling without leaking rcParams to other figures."""
    settings = TOKENS["figures"][profile]
    for path in (ROOT / "assets/fonts").glob("*.ttf"):
        font_manager.fontManager.addfont(str(path))
    with mpl.rc_context(fname=str(Path(__file__).with_name("editorial.mplstyle"))):
        mpl.rcParams.update({
            "font.family": [TOKENS["fonts"]["plot"], "STIXGeneral"],
            "mathtext.fontset": "cm",
            "font.size": settings["font_pt"],
            "figure.figsize": (settings["width_inches"], settings["height_inches"]),
            "figure.facecolor": COLORS["paper"], "axes.facecolor": COLORS["paper"],
            "text.color": COLORS["ink"], "axes.labelcolor": COLORS["ink"],
            "axes.edgecolor": COLORS["ink"], "xtick.color": COLORS["ink"],
            "ytick.color": COLORS["ink"],
            "axes.prop_cycle": mpl.cycler(color=[COLORS[k] for k in ("ink", "red", "blue")]),
        })
        yield


def subplots(rows=1, cols=1, **kwargs):
    """Stable 2-D axes array; call inside style(profile)."""
    return plt.subplots(rows, cols, squeeze=False, layout="constrained", **kwargs)


def label_panels(axes):
    for index, ax in enumerate(axes.flat):
        ax.set_title(chr(65 + index), loc="left", fontweight="bold", pad=12)


def save_figure(fig, destination, formats=("svg", "png", "pdf")):
    """Export fixed canvas dimensions; destination is a stem without extension."""
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    for extension in formats:
        fig.savefig(destination.with_suffix("." + extension), facecolor=COLORS["paper"])
