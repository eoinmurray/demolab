"""Report-owned plotting. Run from the repository environment.
Read selected analysis evidence; never compute new scientific measurements here.
"""

import json
import re
from hashlib import sha256
from contextlib import contextmanager
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager

STYLE_DEFAULTS = {
    "axes.grid": False,
    "axes.linewidth": 0.8,
    "axes.spines.right": False,
    "axes.spines.top": False,
    "legend.frameon": False,
    "lines.linewidth": 1.5,
    "lines.markersize": 4,
    "pdf.fonttype": 42,
    "savefig.dpi": 180,
    "svg.fonttype": "path",
    "xtick.direction": "out",
    "ytick.direction": "out",
}

ROOT = Path(__file__).resolve().parent
TOKENS = json.loads((ROOT / "assets/design.json").read_text())
COLORS = TOKENS["colors"]


@contextmanager
def style(profile="article"):
    """Apply local styling without leaking rcParams to other figures."""
    settings = TOKENS["figures"][profile]
    for path in (ROOT / "assets/fonts").glob("*.ttf"):
        font_manager.fontManager.addfont(str(path))
    with mpl.rc_context(rc=STYLE_DEFAULTS):
        mpl.rcParams.update(
            {
                "font.family": [TOKENS["fonts"]["plot"], "STIXGeneral"],
                "mathtext.fontset": "cm",
                "font.size": settings["font_pt"],
                "figure.figsize": (settings["width_inches"], settings["height_inches"]),
                "figure.facecolor": COLORS["paper"],
                "axes.facecolor": COLORS["paper"],
                "text.color": COLORS["ink"],
                "axes.labelcolor": COLORS["ink"],
                "axes.edgecolor": COLORS["ink"],
                "xtick.color": COLORS["ink"],
                "ytick.color": COLORS["ink"],
                "axes.prop_cycle": mpl.cycler(
                    color=[COLORS[k] for k in ("ink", "red", "blue")]
                ),
            }
        )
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


def archive_path(data, name):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", name) or re.fullmatch(r"run[0-9]+", name):
        raise ValueError("Choose a descriptive archive name, e.g. baseline")
    return data / "archive" / name


def read_stage(slot, stage):
    folder = slot / stage
    raw = (folder / "run.json").read_bytes()
    fingerprint = sha256(raw).hexdigest()
    if fingerprint != json.loads((slot / "fingerprints.json").read_text())[stage]:
        raise ValueError(f"Modified {stage} metadata")
    run = json.loads(raw)
    filename = {"compute": "spikes.json", "analyse": "summary.json"}[stage]
    payload = (folder / "export" / filename).read_bytes()
    if sha256(payload).hexdigest() != run["sha256"]:
        raise ValueError(f"Modified {filename}")
    return json.loads(payload), run, fingerprint


def read_pair(slot):
    _, _, compute_hash = read_stage(slot, "compute")
    summary, run, _ = read_stage(slot, "analyse")
    if run["compute"] != compute_hash:
        raise ValueError("Analysis belongs to a different recording")
    return summary


def render(root, archive, out):
    data = root / "experiments/exp000/data"
    slot = archive_path(data, archive) if archive is not None else data / "live"
    rows = read_pair(slot)
    with style("article"):
        fig, axes = subplots(3, 1, sharex=True, sharey=True, figsize=(6.6, 4.6))
        for ax, (name, row), colour in zip(
            axes.flat, rows.items(), COLORS_FOR_ROWS, strict=True
        ):
            counts = row["counts"][:60]
            ax.bar(
                range(len(counts)), counts, width=1, align="edge", color=COLORS[colour]
            )
            ax.set(xlim=(0, 60), ylim=(0, 23), yticks=[0, 10, 20])
            ax.text(
                0.98,
                0.83,
                f"{name.capitalize()} · peak {row['peak']}",
                transform=ax.transAxes,
                ha="right",
            )
        axes[1, 0].set_ylabel("Spikes per 1 ms bin")
        axes[-1, 0].set_xlabel("Time (ms)")
        save_figure(fig, out / "timing")
        plt.close(fig)
    print(out / "timing.svg")


COLORS_FOR_ROWS = ("ink", "red", "blue")

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    root = Path("tmp/timing-tutorial")
    parser.add_argument("--archive")
    parser.add_argument("--out", type=Path, default=root / "figures")
    args = parser.parse_args()
    render(root, args.archive, args.out)
