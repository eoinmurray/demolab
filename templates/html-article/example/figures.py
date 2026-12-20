"""Synthetic design demonstrations, never experimental evidence.

Regenerate with the repository Python environment: uv run python REPORT/figures.py
"""
import json
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import matplotlib as mpl
mpl.use("Agg")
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
            # The example canvases use 100 screen pixels per inch at intended width.
            "font.size": settings["font_pt"],
            "axes.labelsize": 10, "xtick.labelsize": 9, "ytick.labelsize": 9,
            "axes.linewidth": .7, "lines.linewidth": 1.25,
            "xtick.major.size": 3, "ytick.major.size": 3,
            "xtick.major.width": .7, "ytick.major.width": .7,
            "figure.figsize": (settings["width_inches"], settings["height_inches"]),
            "figure.facecolor": COLORS["paper"], "axes.facecolor": COLORS["paper"],
            "text.color": COLORS["ink"], "axes.labelcolor": COLORS["ink"],
            "axes.edgecolor": COLORS["ink"], "xtick.color": COLORS["ink"],
            "ytick.color": COLORS["ink"],
            "axes.prop_cycle": mpl.cycler(color=[COLORS[k] for k in ("ink", "red", "blue")]),
        })
        yield


def subplots(rows=1, cols=1, **kwargs):
    """Stable 2-D axes array; call inside style("article")."""
    return plt.subplots(rows, cols, squeeze=False, layout="constrained", **kwargs)


def panel_label(ax, letter, title=""):
    """Reserve the title line for a letter and optional regular-weight label."""
    ax.set_title(letter, loc="left", weight="bold", fontsize=10, pad=6)
    if title:
        ax.annotate(title, (0, 1), xycoords="axes fraction", xytext=(15, 6),
                    textcoords="offset points", fontsize=10, annotation_clip=False)


def save_figure(fig, destination, formats=("svg", "png", "pdf")):
    """Export fixed canvas dimensions; destination is a stem without extension."""
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    for extension in formats:
        fig.savefig(destination.with_suffix("." + extension), facecolor=COLORS["paper"])


def field_profile(out):
    """Plot the central row of the synthetic field used in Figure 3."""
    x = np.linspace(-2, 2, 41)
    fig, axes = subplots(figsize=(3.6, 2.5))
    ax = axes[0, 0]
    ax.plot(x, np.exp(-x**2), color=COLORS["ink"])
    ax.scatter([-1, 1], [np.exp(-1)] * 2, color=COLORS["blue"], s=30, zorder=3)
    ax.set(xlabel="Horizontal position, $x$", ylabel="Amplitude", xlim=(-2, 2),
           ylim=(0, 1.05), xticks=[-2, -1, 0, 1, 2], yticks=[0, 0.25, 0.5, 0.75, 1])
    save_figure(fig, out / "assets/figures/field-profile")
    plt.close(fig)


def peak_indices(x):
    peaks = []
    for i in range(1, len(x) - 1):
        if x[i - 1] < x[i] > x[i + 1]:
            peaks.append(i)
    return peaks


def sample_summary(values):
    """Student intervals for the eight independent rows of Figure 1B."""
    critical = 2.3646242516  # t(7), 97.5th percentile
    columns = np.column_stack((values, values[:, 1] - values[:, 0]))
    mean = columns.mean(axis=0)
    se = columns.std(axis=0, ddof=1) / np.sqrt(len(values))
    return {
        "means_hz": mean.tolist(),
        "intervals_hz": np.column_stack((mean - critical * se, mean + critical * se)).tolist(),
        "difference_t": float(mean[2] / se[2]),
    }


def raster_figures(folder):
    # One jittered event per row and cycle. No network dynamics.
    rng = np.random.default_rng(43)
    cells = np.arange(60)
    centres = np.arange(12.5, 200, 50)
    events = centres + np.where(cells[:, None] < 40, 0, 6) + rng.uniform(-9, 9, (60, 4))
    edges = np.arange(0, 201, 5)
    rates = np.histogram(events, edges)[0] / (60 * .005)
    t = np.linspace(0, 200, 401)
    for compact in (False, True):
        width = 3.35 if compact else 9.0
        suffix = "-compact" if compact else ""
        for stacked in (False, True):
            heights = [2.4, 1.15, .95] if stacked else [2.4]
            fig, axes = subplots(len(heights), sharex=True, height_ratios=heights,
                                 figsize=(width, 5.2 if stacked else 2.65))
            ax = axes[0, 0]
            for group, key, marker in ((slice(0, 40), "ink", "o"), (slice(40, 60), "red", "s")):
                ax.scatter(events[group], np.repeat(cells[group], 4), s=5 if compact else 8,
                           color=COLORS[key], marker=marker, linewidths=0)
            ax.axhline(39.5, color=COLORS["rule"], lw=.8)
            ax.set(yticks=[19.5, 49.5], yticklabels=["E", "I"], ylim=(-1, 60),
                   xlim=(0, 200), xticks=range(0, 201, 50), ylabel="Cells")
            axes[-1, 0].set_xlabel("Time (ms)")
            if stacked:
                axes[1, 0].stairs(rates, edges, color=COLORS["ink"])
                axes[1, 0].set(ylabel="Rate (Hz)", ylim=(0, max(100, rates.max() + 5)), yticks=[0, 50, 100])
                axes[2, 0].plot(t, np.sin(2 * np.pi * t / 50), color=COLORS["blue"])
                axes[2, 0].set(ylabel="Drive", yticks=[-1, 0, 1])
                for axis, letter in zip(axes.flat, "ABC"):
                    panel_label(axis, letter)
            name = "aligned" if stacked else "raster"
            save_figure(fig, folder / (name + suffix))
            plt.close(fig)


def signal_panels(folder):
    # Half-open window keeps the Fourier transform to exactly four cycles.
    time = np.arange(800) * .25
    signal = 15 + 5 * np.sin(2 * np.pi * time / 50)
    peaks = peak_indices(signal)
    frequency = np.fft.rfftfreq(len(time), d=.00025)
    amplitude = 2 * np.abs(np.fft.rfft(signal - signal.mean())) / len(time)
    for name, letter, size in (
        ("signal", "A", (5.84, 4.24)),
        ("signal-compact", "A", (3.18, 2.5)),
        ("spectrum", "B", (2.92, 2.04)),
        ("timing", "C", (2.92, 2.04)),
    ):
        fig, ax = plt.subplots(figsize=size, layout="constrained")
        panel_label(ax, letter)
        if letter == "A":
            ax.plot(time, signal)
            ax.scatter(time[peaks], signal[peaks], color=COLORS["blue"], zorder=3)
            ax.set(xlabel="Time (ms)", ylabel="Rate (Hz)", xlim=(0, 200), ylim=(8, 22),
                   xticks=range(0, 201, 50), yticks=[10, 15, 20])
        elif name == "spectrum":
            ax.vlines(frequency[:13], 0, amplitude[:13], color=COLORS["blue"], lw=2)
            ax.set(xlabel="Frequency (Hz)", ylabel="Amp. (Hz)", xlim=(0, 60), ylim=(0, 6),
                   xticks=[0, 20, 40, 60], yticks=[0, 5])
        else:
            ax.scatter(range(1, 5), time[peaks], color=COLORS["blue"])
            ax.set(xlabel="Peak number", ylabel="Time (ms)", xticks=range(1, 5),
                   ylim=(0, 200), yticks=[0, 100, 200])
        save_figure(fig, folder / name)
        plt.close(fig)


CONNECTIVITY = [[.20, .35], [.40, .15]]  # E, I source rows and target columns


def network(folder):
    from matplotlib.patches import Circle, FancyArrowPatch

    fig, ax = plt.subplots(figsize=(4.2, 2.5))
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    ax.set(xlim=(0, 5.4), ylim=(0, 3.2), aspect="equal")
    ax.axis("off")

    def path(start, end, key, bend=0):
        ax.add_patch(FancyArrowPatch(start, end, connectionstyle=f"arc3,rad={bend}",
                     arrowstyle="-[,widthB=1.0,lengthB=0" if key == "red" else "-|>",
                     mutation_scale=5 if key == "red" else 14, color=COLORS[key],
                     lw=1.6, shrinkA=0, shrinkB=0))

    def label(x, y, text, key="ink"):
        ax.text(x, y, text, ha="center", va="center", fontsize=10, color=COLORS[key])

    label(2.7, 2.95, "External drive", "blue")
    for x, name, key, sign, probability in ((1.3, "E", "ink", -1, CONNECTIVITY[0][0]),
                                             (4.1, "I", "red", 1, CONNECTIVITY[1][1])):
        ax.add_patch(Circle((x, 1.4), .42, ec=COLORS[key], fc="white", lw=1.5))
        label(x, 1.4, name, key)
        path((2.7 + sign * .38, 2.73), (x - sign * .14, 1.84), "blue")
        path((x + sign * .40, 1.68), (x + sign * .40, 1.12), key, -sign * 2.4)
        label(x + sign * .66, .64, f"{probability:.2f}", key)
    path((1.71, 1.55), (3.68, 1.55), "ink")
    path((3.69, 1.25), (1.78, 1.25), "red")
    label(2.7, 1.84, f"{CONNECTIVITY[0][1]:.2f}")
    label(2.7, .96, f"{CONNECTIVITY[1][0]:.2f}", "red")
    label(1.3, .22, "Excitatory")
    label(4.1, .22, "Inhibitory", "red")
    save_figure(fig, folder / "network")
    fig.set_size_inches(3.2, 1.9)
    save_figure(fig, folder / "network-compact")
    plt.close(fig)


def generate(out):
    out.mkdir(parents=True, exist_ok=True)
    time = np.linspace(0, 200, 201)
    control = 15 + 5 * np.sin(2 * np.pi * time / 50)
    comparison = 15 + 3 * np.sin(2 * np.pi * time / 50 + np.pi / 4)
    with style("article"):
        fig, axes = subplots(1, 2, figsize=(6.6, 2.5))
        trace_plots = [axes[0, 0]]
        pair_plots = [axes[0, 1]]
        # Use separate axes for the responsive layout and retain the combined export.
        for plots, letter in ((trace_plots, "A"), (pair_plots, "B")):
            panel, ax = plt.subplots(figsize=(3.18, 2.5))
            panel.subplots_adjust(left=.19, right=.945, top=.87, bottom=.20)
            panel_label(ax, letter)
            plots.append(ax)
        for ax in trace_plots:
            ax.plot(time, control, label="Control", color=COLORS["ink"])
            ax.plot(time, comparison, label="Comparison", color=COLORS["red"], linestyle="--")
            ax.set(xlabel="Time (ms)", ylabel="Rate (Hz)", xlim=(0, 200), ylim=(0, 25))
            ax.legend(loc="lower left", fontsize=8.5, ncols=2, handlelength=1.5, columnspacing=1)

        rng = np.random.default_rng(42)
        values = np.column_stack((15 + rng.normal(0, 1, 8), 15 + rng.normal(0, 1, 8)))
        for ax in pair_plots:
            for pair in values:
                ax.plot([0, 1], pair, color=COLORS["muted"], linewidth=.7, alpha=.7)
            for index, key in enumerate(("ink", "red")):
                ax.scatter(np.full(8, index), values[:, index], color=COLORS[key], s=18, marker="o" if index == 0 else "s", zorder=3)
            ax.set(xticks=[0, 1], xticklabels=["Control", "Comparison"], ylabel="Sample (Hz)", xlim=(-.35, 1.35), ylim=(10, 20))
        for plots, name in ((trace_plots, "oscillations"), (pair_plots, "pairs")):
            save_figure(plots[1].figure, out / "assets/figures" / name)
            plt.close(plots[1].figure)
        for ax, letter in zip(axes.flat, "AB"):
            panel_label(ax, letter)
        save_figure(fig, out / "assets/figures/comparison")
        plt.close(fig)

        fig, axes = subplots(figsize=(4.2, 3.45))
        ax = axes[0, 0]
        x = np.linspace(-2, 2, 41)
        field = np.exp(-(x[:, None] ** 2 + x[None, :] ** 2))
        image = ax.imshow(field, origin="lower", extent=(-2, 2, -2, 2), cmap="Greys", vmin=0, vmax=1, aspect="equal")
        ax.set(xlabel="Horizontal position, $x$", ylabel="Vertical position, $y$",
               xticks=range(-2, 3), yticks=range(-2, 3))
        fig.colorbar(image, ax=ax, label="Amplitude", ticks=[0, .5, 1])
        save_figure(fig, out / "assets/figures/heatmap")
        fig.set_size_inches(3.2, 2.8)
        save_figure(fig, out / "assets/figures/heatmap-compact")
        plt.close(fig)
        field_profile(out)

        # Separate canvases let panels reflow in a narrow article.
        variants = (
            ("A", "Baseline", 18, 5, 50, 0),
            ("B", "Amplitude", 15, 3, 50, 0),
            ("C", "Phase", 15, 5, 50, np.pi / 4),
            ("D", "Period", 15, 5, 40, 0),
        )
        for letter, name, baseline, amplitude, period, phase in variants:
            fig, ax = plt.subplots(figsize=(4.38, 2.4))
            fig.subplots_adjust(left=.14, right=.955, top=.865, bottom=.21)
            panel_label(ax, letter, name)
            variant = baseline + amplitude * np.sin(2 * np.pi * time / period + phase)
            ax.plot(time, control, color=COLORS["ink"])
            ax.plot(time, variant, color=COLORS["red"], linestyle="--")
            ax.set(xlabel="Time (ms)", ylabel="Rate (Hz)", xlim=(0, 200),
                   ylim=(7, 24), xticks=range(0, 201, 50), yticks=[10, 15, 20])
            save_figure(fig, out / "assets/figures" / name.lower())
            fig.set_size_inches(3.2, 2.2)
            fig.subplots_adjust(left=.19, right=.945, top=.855, bottom=.22)
            save_figure(fig, out / "assets/figures" / (name.lower() + "-compact"))
            plt.close(fig)

        folder = out / "assets/figures"
        raster_figures(folder)
        signal_panels(folder)
        network(folder)

    (out / "assets/provenance.md").write_text(
        "# Synthetic demonstration provenance\n\n"
        "1. Figure 1 uses analytic signals over 0–200 ms and eight independent pairs of normal draws (NumPy default_rng, seed 42). Table 4 uses Student intervals with seven degrees of freedom.\n"
        "2. Figure 2 varies baseline, amplitude, phase and period individually. Tables 1 and 5 describe the analytic curves.\n"
        "3. Figures 3–4 use exp(−(x²+y²)) over a 41 × 41 grid from −2 to 2 and its central row.\n"
        "4. Figures 5–6 place one event per cell per cycle (seed 43), with uniform jitter of ±9 ms. See Table B1 for sampling settings.\n"
        "5. Figure 7 resamples the control at 0.25 ms intervals over [0, 200) ms for peak detection and a mean-centred single-sided amplitude spectrum.\n"
        "6. Figure 8 and Table 3 use illustrative connection probabilities independent of the events. No simulations or experimental data.\n"
    )
    evidence = {
        "schema": "pinglab.report-evidence/v1", "kind": "synthetic",
        "description": "Analytic signals, spatial field, normal samples, jittered events and illustrative connectivity.",
        "seed": 42, "event_seed": 43, "source": "figures.py",
        "connectivity": CONNECTIVITY, "sample_summary": sample_summary(values),
    }
    (out / "assets/evidence.json").write_text(json.dumps(evidence, indent=2) + "\n")


if __name__ == "__main__":
    generate(ROOT)
