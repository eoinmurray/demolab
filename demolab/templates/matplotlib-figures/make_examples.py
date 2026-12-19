"""Synthetic design demonstrations, never experimental evidence.

uv run python demolab/templates/matplotlib-figures/make_examples.py
To generate another synthetic example, add --out REPORT --profile article|slides.
"""
import argparse
import json
from pathlib import Path
import shutil
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--demolab", "--system", "--design", type=Path, default=Path(__file__).resolve().parents[2])
parser.add_argument("--out", type=Path)
parser.add_argument("--profile", choices=("article", "slides"), default="article")
args = parser.parse_args()
if any(arg.split("=")[0] == "--system" for arg in sys.argv[1:]):
    print("--system is deprecated. Use --demolab instead.", file=sys.stderr)
sys.path.insert(0, str(args.demolab.resolve() / "templates/matplotlib-figures"))
from style import COLORS, label_panels, save_figure, style, subplots
sys.path.insert(0, str(args.demolab.resolve() / "tools"))
from create_report import plotting_prelude


def generate(out, profile):
    out.mkdir(parents=True, exist_ok=True)
    time = np.linspace(0, 200, 201)
    control = 15 + 5 * np.sin(2 * np.pi * time / 50)
    comparison = 15 + 3 * np.sin(2 * np.pi * time / 50 + np.pi / 4)
    with style(profile):
        fig, axes = subplots(1, 2, **({"figsize": (7.2, 3.0)} if profile == "article" else {}))
        trace_plots = [axes[0, 0]]
        pair_plots = [axes[0, 1]]
        if profile == "article":
            # Use separate axes for the responsive layout and retain the combined export.
            for plots, title in ((trace_plots, "A   Oscillations"), (pair_plots, "B   Sample pairs")):
                panel, ax = plt.subplots(figsize=(3.5, 2.8))
                panel.subplots_adjust(left=.18, right=.95, top=.85, bottom=.20)
                ax.set_title(title, loc="left", weight="bold", fontsize=11, pad=9)
                plots.append(ax)
        for ax in trace_plots:
            ax.plot(time, control, label="Control", color=COLORS["ink"])
            ax.plot(time, comparison, label="Comparison", color=COLORS["red"], linestyle="--")
            ax.set(xlabel="Time (ms)", ylabel="Illustrative rate (Hz)", xlim=(0, 200), ylim=(0, 25))
            ax.legend(loc="lower left", fontsize="small")

        rng = np.random.default_rng(42)
        values = np.column_stack((15 + rng.normal(0, 1, 8), 15 + rng.normal(0, 1, 8)))
        for ax in pair_plots:
            for pair in values:
                ax.plot([0, 1], pair, color=COLORS["muted"], linewidth=.7, alpha=.7)
            for index, key in enumerate(("ink", "red")):
                ax.scatter(np.full(8, index), values[:, index], color=COLORS[key], s=18, marker="o" if index == 0 else "s", zorder=3)
            ax.set(xticks=[0, 1], xticklabels=["Control", "Comparison"], ylabel="Synthetic sample (Hz)", xlim=(-.35, 1.35), ylim=(10, 20))
        if profile == "article":
            for plots, name in ((trace_plots, "oscillations"), (pair_plots, "pairs")):
                save_figure(plots[1].figure, out / "assets/figures" / name)
                plt.close(plots[1].figure)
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

        if profile == "article":
            # Separate canvases let panels reflow in a narrow article.
            variants = (
                ("A", "Baseline", 18, 5, 50, 0),
                ("B", "Amplitude", 15, 3, 50, 0),
                ("C", "Phase", 15, 5, 50, np.pi / 4),
                ("D", "Period", 15, 5, 40, 0),
            )
            for letter, name, baseline, amplitude, period, phase in variants:
                fig, ax = plt.subplots(figsize=(3.5, 2.15))
                fig.subplots_adjust(left=.18, right=.95, top=.81, bottom=.26)
                ax.set_title(f"{letter}   {name}", loc="left", weight="bold", fontsize=11, pad=9)
                variant = baseline + amplitude * np.sin(2 * np.pi * time / period + phase)
                ax.plot(time, control, color=COLORS["ink"])
                ax.plot(time, variant, color=COLORS["red"], linestyle="--")
                ax.set(xlabel="Time (ms)", ylabel="Rate (Hz)", xlim=(0, 200),
                       ylim=(7, 24), xticks=range(0, 201, 50), yticks=[10, 15, 20])
                save_figure(fig, out / "assets/figures" / name.lower())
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
    source = Path(__file__).resolve()
    target = (out / "figures.py").resolve()
    if source != target:
        exported = source.read_text(encoding="utf-8")
        start = exported.index('parser = argparse.ArgumentParser')
        end = exported.index('\n\ndef generate', start)
        exported = exported[:start] + plotting_prelude() + exported[end:]
        exported = exported[:exported.rindex('\ndef refresh(')] + f'\ngenerate(Path(__file__).resolve().parent, {profile!r})\n'
        exported = exported.replace('uv run python demolab/templates/matplotlib-figures/make_examples.py\nTo generate another synthetic example, add --out REPORT --profile article|slides.', 'Regenerate with the repository Python environment: uv run python REPORT/figures.py')
        copy_start = exported.index('    source = Path(__file__).resolve()')
        copy_end = exported.rindex('    (out / "assets/provenance.md").write_text(')
        exported = exported[:copy_start] + exported[copy_end:]
        exported = exported.replace('import argparse\n', '').replace('import shutil\n', '').replace('import sys\n', '')
        target.write_text(exported, encoding="utf-8")
    (out / "assets/provenance.md").write_text(
        "# Synthetic demonstration provenance\n\n"
        "1. These figures are analytic curves and NumPy-generated samples, not simulation results.\n"
        "2. Samples use NumPy default_rng with seed 42; eight illustrative paired samples are shown.\n"
        "3. Curves span 0–200 ms; values and units demonstrate presentation only. The heatmap is exp(-(x²+y²)).\n"
        "4. Regenerate from the repository root: uv run python REPORT/figures.py\n"
        "5. See assets/design.json for the copied visual tokens. Preserve plotting source and pinned analysis evidence for actual research; use the repository environment.\n"
        + ("6. The four-panel slide uses the same curves/samples, a 41 × 21 field over x = −2…2 and y = −1…1, and single-sided Fourier amplitudes of the 200 curve samples excluding the repeated endpoint.\n" if profile == "slides" else
           "6. Figure 2 changes one control parameter per panel to 18 Hz baseline, 3 Hz amplitude, π/4 rad phase or 40 ms period.\n")
    )
    (out / "assets/evidence.json").write_text(json.dumps({
        "schema": "pinglab.report-evidence/v1", "kind": "synthetic",
        "description": "Analytic curves, spatial fields and independent seeded normal samples; no experimental dataset.",
        "seed": 42, "source": "figures.py"
    }, indent=2) + "\n")
    print(f"Generated synthetic {profile} figures: {out}")


def refresh(out, profile):
    if profile == "slides":
        generate(out, profile)
        return
    # The article owns its responsive variants and table calculations.
    import runpy

    source = args.demolab.resolve() / "templates/html-article/example/figures.py"
    out.mkdir(parents=True, exist_ok=True)
    if source != (out / "figures.py").resolve():
        shutil.copyfile(source, out / "figures.py")
    runpy.run_path(str(source))["generate"](out)


if args.out:
    refresh(args.out.resolve(), args.profile)
else:
    for profile in ("article", "slides"):
        refresh(args.demolab.resolve() / "templates" / f"html-{profile}" / "example", profile)
