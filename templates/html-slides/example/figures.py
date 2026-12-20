"""Synthetic design demonstrations, never experimental evidence.

Regenerate with the repository Python environment: uv run python REPORT/figures.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import json
from contextlib import contextmanager
from pathlib import Path

import matplotlib as mpl
from matplotlib import font_manager
import matplotlib.pyplot as plt

STYLE_DEFAULTS = {'axes.grid': False,
 'axes.linewidth': 0.8,
 'axes.spines.right': False,
 'axes.spines.top': False,
 'legend.frameon': False,
 'lines.linewidth': 1.5,
 'lines.markersize': 4,
 'pdf.fonttype': 42,
 'savefig.dpi': 180,
 'svg.fonttype': 'path',
 'xtick.direction': 'out',
 'ytick.direction': 'out'}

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


def generate(out, profile):
    out.mkdir(parents=True, exist_ok=True)
    time = np.linspace(0, 200, 201)
    control = 15 + 5 * np.sin(2 * np.pi * time / 50)
    comparison = 15 + 3 * np.sin(2 * np.pi * time / 50 + np.pi / 4)
    with style(profile):
        fig, axes = subplots(1, 2, **({"figsize": (7.2, 3.0)} if profile == "article" else {}))
        ax = axes[0, 0]
        ax.plot(time, control, label="Control", color=COLORS["ink"])
        ax.plot(time, comparison, label="Comparison", color=COLORS["red"], linestyle="--")
        ax.set(xlabel="Time (ms)", ylabel="Illustrative rate (Hz)", xlim=(0, 200), ylim=(0, 25))
        ax.legend(loc="lower left", fontsize="small")
        ax = axes[0, 1]
        rng = np.random.default_rng(42)
        values = np.column_stack((15 + rng.normal(0, 1, 8), 15 + rng.normal(0, 1, 8)))
        for pair in values:
            ax.plot([0, 1], pair, color=COLORS["muted"], linewidth=.7, alpha=.7)
        for index, key in enumerate(("ink", "red")):
            ax.scatter(np.full(8, index), values[:, index], color=COLORS[key], s=18, marker="o" if index == 0 else "s", zorder=3)
        ax.set(xticks=[0, 1], xticklabels=["Control", "Comparison"], ylabel="Synthetic sample (Hz)", xlim=(-.35, 1.35), ylim=(10, 20))
        label_panels(axes)
        save_figure(fig, out / "assets/figures/comparison")
        plt.close(fig)

        fig, axes = subplots(**({"figsize": (4.0, 3.6)} if profile == "article" else {}))
        ax = axes[0, 0]
        x = np.linspace(-2, 2, 41)
        field = np.exp(-(x[:, None] ** 2 + x[None, :] ** 2))
        image = ax.imshow(field, origin="lower", extent=(-2, 2, -2, 2), cmap="Greys", vmin=0, vmax=1, aspect="equal")
        ax.set(xlabel="Horizontal coordinate (a.u.)", ylabel="Vertical coordinate (a.u.)")
        fig.colorbar(image, ax=ax, label="Synthetic amplitude (a.u.)")
        save_figure(fig, out / "assets/figures/heatmap")
        plt.close(fig)

        if profile == "slides":
            fig, axes = subplots()
            ax = axes[0, 0]
            ax.plot(time, control, label="Control", color=COLORS["ink"])
            ax.plot(time, comparison, label="Comparison", color=COLORS["red"], linestyle="--")
            ax.set(xlabel="Time (ms)", ylabel="Illustrative rate (Hz)", xlim=(0, 200), ylim=(0, 25))
            ax.legend(loc="lower left", ncols=2)
            save_figure(fig, out / "assets/figures/single-panel")
            plt.close(fig)

            # Use smaller labels for the four-panel layout.
            with matplotlib.rc_context({"font.size": 12, "axes.labelsize": 12, "xtick.labelsize": 11, "ytick.labelsize": 11, "legend.fontsize": 10}):
                fig, axes = subplots(2, 2)
                ax = axes[0, 0]
                ax.plot(time, control, label="Control", color=COLORS["ink"])
                ax.plot(time, comparison, label="Comparison", color=COLORS["red"], linestyle="--")
                ax.set(xlabel="Time (ms)", ylabel="Rate (Hz)", xlim=(0, 200), ylim=(0, 25))
                ax.legend(loc="lower left", ncols=2)
                ax = axes[0, 1]
                for pair in values:
                    ax.plot([0, 1], pair, color=COLORS["muted"], linewidth=.7, alpha=.7)
                for index, key in enumerate(("ink", "red")):
                    ax.scatter(np.full(8, index), values[:, index], color=COLORS[key], s=18, marker="o" if index == 0 else "s", zorder=3)
                ax.set(xticks=[0, 1], xticklabels=["Control", "Comparison"], ylabel="Sample (Hz)", xlim=(-.35, 1.35), ylim=(10, 20))
                ax = axes[1, 0]
                y = np.linspace(-1, 1, 21)
                panel_field = np.exp(-(y[:, None] ** 2 + x[None, :] ** 2))
                image = ax.imshow(panel_field, origin="lower", extent=(-2, 2, -1, 1), cmap="Greys", vmin=0, vmax=1, aspect="equal")
                ax.set(xlabel="Horizontal coordinate (a.u.)", ylabel="Vertical coordinate (a.u.)")
                fig.colorbar(image, ax=ax, label="Amplitude (a.u.)", ticks=[0, .5, 1], shrink=.8)
                ax = axes[1, 1]
                frequency = np.fft.rfftfreq(len(time) - 1, d=.001)
                for signal, key, dash in ((control, "ink", "-"), (comparison, "red", "--")):
                    segment = signal[:-1] - np.mean(signal[:-1])
                    amplitude = 2 * np.abs(np.fft.rfft(segment)) / len(segment)
                    ax.plot(frequency, amplitude, color=COLORS[key], linestyle=dash)
                ax.set(xlabel="Frequency (Hz)", ylabel="Rate amplitude (Hz)", xlim=(0, 60), ylim=(0, 6))
                label_panels(axes)
                save_figure(fig, out / "assets/figures/four-panels")
                plt.close(fig)
    (out / "assets/provenance.md").write_text(
        "# Synthetic demonstration provenance\n\n"
        "1. These figures are analytic curves and NumPy-generated samples, not simulation results.\n"
        "2. Samples use NumPy default_rng with seed 42; eight illustrative paired samples are shown.\n"
        "3. Curves span 0–200 ms; values and units demonstrate presentation only. The heatmap is exp(-(x²+y²)).\n"
        "4. Regenerate from the repository root: uv run python REPORT/figures.py\n"
        "5. See assets/design.json for the copied visual tokens. Preserve plotting source and pinned analysis evidence for actual research; use the repository environment.\n"
        + ("6. The four-panel slide uses the same curves/samples, a 41 × 21 field over x = −2…2 and y = −1…1, and single-sided Fourier amplitudes of the 200 curve samples excluding the repeated endpoint.\n" if profile == "slides" else "")
    )
    (out / "assets/evidence.json").write_text(json.dumps({
        "schema": "pinglab.report-evidence/v1", "kind": "synthetic",
        "description": "Analytic curves, spatial fields and independent seeded normal samples; no experimental dataset.",
        "seed": 42, "source": "figures.py"
    }, indent=2) + "\n")
    print(f"Generated synthetic {profile} figures: {out}")


generate(Path(__file__).resolve().parent, 'slides')
