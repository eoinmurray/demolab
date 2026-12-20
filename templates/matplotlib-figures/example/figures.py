"""Twelve synthetic plotting recipes. Run in the repository environment."""

import json
from contextlib import contextmanager
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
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


def signal():
    time = np.arange(200)
    return time, 30 + 15 * np.cos(2 * np.pi * time / 25)


def line():
    time, rate = signal()
    fig, axes = subplots()
    ax = axes[0, 0]
    ax.plot(time, rate)
    ax.set(xlabel="Time (ms)", ylabel="Rate (Hz)", ylim=(0, 50))
    return fig


def series():
    time, rate = signal()
    fig, axes = subplots()
    ax = axes[0, 0]
    ax.plot(time, rate, label="Reference")
    ax.plot(time, np.roll(rate, 5), "--", label="Delayed by 5 ms")
    ax.set(xlabel="Time (ms)", ylabel="Rate (Hz)", ylim=(0, 58), xlim=(0, 100))
    ax.legend(ncols=2, loc="upper center", fontsize="small")
    return fig


def paired():
    first = np.array([14, 18, 19, 24, 25, 30, 33, 38])
    second = first + [4, -2, 6, 8, 3, 5, -4, 3]
    fig, axes = subplots()
    ax = axes[0, 0]
    ax.plot([10, 45], [10, 45], "--", label="Equal rates")
    ax.scatter(first, second, color=COLORS["red"], s=110)
    ax.set(
        xlim=(10, 45),
        ylim=(10, 45),
        aspect="equal",
        xlabel="Before (Hz)",
        ylabel="After (Hz)",
    )
    ax.legend()
    return fig


def uncertainty():
    x = np.arange(1, 7)
    values = np.array(
        [
            [8, 14, 22, 23, 31, 32],
            [12, 19, 17, 25, 28, 39],
            [9, 17, 24, 28, 36, 34],
            [11, 12, 20, 32, 32, 41],
        ]
    )
    mean = values.mean(axis=0)
    sd = values.std(axis=0, ddof=1)
    fig, axes = subplots()
    ax = axes[0, 0]
    ax.fill_between(x, values.min(0), values.max(0), alpha=0.16, label="Range")
    ax.errorbar(
        x,
        mean,
        yerr=sd,
        color=COLORS["ink"],
        fmt="o-",
        capsize=6,
        markersize=8,
        label="Mean ± 1 SD",
    )
    ax.set(xlabel="Input level", ylabel="Rate (Hz)", xticks=x)
    ax.legend()
    return fig


def heatmap():
    x = np.linspace(-2, 2, 81)
    y = np.linspace(-1, 1, 41)
    field = np.exp(-(x[None, :] ** 2 + y[:, None] ** 2))
    fig, axes = subplots()
    ax = axes[0, 0]
    mesh = ax.pcolormesh(x, y, field, shading="nearest", cmap="Greys", vmin=0, vmax=1)
    ax.set(
        xlabel="Horizontal position (mm)",
        ylabel="Vertical position (mm)",
        aspect="equal",
    )
    fig.colorbar(mesh, ax=ax, label="Relative amplitude", shrink=0.75)
    return fig


def spikes(groups):
    # Same phase groups as the Python tutorial, in milliseconds.
    return np.arange(0, 200, 20) + (np.arange(20)[:, None] % groups) * (20 // groups)


def raster():
    fig, axes = subplots(2, 1, sharex=True, sharey=True)
    for ax, groups, name, colour in zip(
        axes.flat, [1, 20], ["Together", "Spread"], ["ink", "blue"], strict=True
    ):
        ax.eventplot(spikes(groups), colors=COLORS[colour], linewidths=1.6)
        ax.set(xlim=(-2, 200), ylabel="Cell index", yticks=[0, 9, 19])
        ax.set_title(name, loc="right", fontsize="medium")
    label_panels(axes)
    axes[-1, 0].set_xlabel("Time (ms)")
    return fig


def rates():
    fig, axes = subplots()
    ax = axes[0, 0]
    for groups, name, colour in [
        (1, "Together", "ink"),
        (10, "Pairs", "red"),
        (20, "Spread", "blue"),
    ]:
        counts, edges = np.histogram(spikes(groups), bins=np.arange(0, 201, 5))
        ax.stairs(
            counts / (20 * 0.005),
            edges,
            baseline=None,
            label=name,
            color=COLORS[colour],
            linestyle={1: "-", 10: "--", 20: ":"}[groups],
        )
    ax.set(
        xlim=(0, 100), ylim=(-5, 245), xlabel="Time (ms)", ylabel="Rate per cell (Hz)"
    )
    ax.legend(ncols=3, loc="upper center", fontsize="small")
    return fig


def spectrum():
    time, rate = signal()
    amplitude = np.abs(np.fft.rfft(rate - rate.mean())) / len(time)
    amplitude[1:-1] *= 2  # Even length. Leave DC and Nyquist unchanged.
    freq = np.fft.rfftfreq(len(time), d=0.001)
    fig, axes = subplots()
    ax = axes[0, 0]
    ax.stem(freq[:21], amplitude[:21], basefmt=" ")
    ax.set(xlabel="Frequency (Hz)", ylabel="Rate amplitude (Hz)", ylim=(0, 17))
    ax.annotate("40 Hz", (40, 15), xytext=(50, 14), arrowprops=dict(arrowstyle="->"))
    return fig


def aligned():
    fig, axes = subplots(2, 1, sharex=True)
    events = spikes(10)
    axes[0, 0].eventplot(events, colors=COLORS["ink"])
    axes[0, 0].set_ylabel("Cell index")
    counts = np.bincount(events.ravel(), minlength=200)
    axes[1, 0].bar(np.arange(200), counts, width=0.9, color=COLORS["red"])
    axes[1, 0].set(
        xlim=(-1, 40), xlabel="Time (ms)", ylabel="Spikes per ms", yticks=[0, 1, 2]
    )
    label_panels(axes)
    return fig


def panels():
    time, rate = signal()
    fig, axes = subplots(2, 2, sharex=True, sharey=True)
    for ax, delay in zip(axes.flat, [0, 3, 6, 9], strict=True):
        ax.plot(time, np.roll(rate, delay))
        ax.set(xlim=(0, 50), ylim=(10, 50))
        ax.set_title(f"{delay} ms", loc="right", fontsize="medium")
    label_panels(axes)
    fig.supxlabel("Time (ms)")
    fig.supylabel("Rate (Hz)")
    return fig


def sizing():
    time, rate = signal()
    fig, axes = subplots(2, 1, gridspec_kw={"height_ratios": [1, 1.25]})
    for ax, name, size in zip(axes.flat, ["Article", "Slide"], [10, 18], strict=True):
        ax.plot(time, rate)
        ax.set(xlim=(0, 75), ylim=(10, 50))
        ax.tick_params(labelsize=size)
        ax.set_xlabel("Time (ms)", fontsize=size)
        ax.set_ylabel("Rate (Hz)", fontsize=size)
        ax.set_title(f"{name} · {size} pt", loc="right", fontsize=size)
    label_panels(axes)
    return fig


def formats():
    fig, axes = subplots()
    ax = axes[0, 0]
    time, rate = signal()
    ax.plot(time[:26], rate[:26], label="Vector path")
    ax.scatter(
        time[:26],
        rate[:26],
        color=COLORS["red"],
        s=80,
        rasterized=True,
        label="Raster layer",
        zorder=3,
    )
    ax.set(xlabel="Time (ms)", ylabel="Rate (Hz)", ylim=(10, 57))
    ax.legend(ncols=2, loc="upper center", fontsize="small")
    return fig


PLOTS = (
    line,
    series,
    paired,
    uncertainty,
    heatmap,
    raster,
    rates,
    spectrum,
    aligned,
    panels,
    sizing,
    formats,
)


def generate():
    with style("slides"):
        for plot in PLOTS:
            fig = plot()
            save_figure(fig, ROOT / "assets/figures" / plot.__name__)
            plt.close(fig)


if __name__ == "__main__":
    generate()
