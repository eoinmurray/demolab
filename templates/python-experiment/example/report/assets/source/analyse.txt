"""Count spikes in consecutive 1 ms bins using the recorded settings."""

import argparse

if __package__:
    from .evidence import read_stage, save_stage, snapshot
    from .recipe import ROOT, SLUG
else:
    from evidence import read_stage, save_stage, snapshot
    from recipe import ROOT, SLUG


def measure(rows, duration_ms):
    counts = [0] * duration_ms
    for row in rows:
        for t in row:
            if not 0 <= t < duration_ms:
                raise ValueError("Spike outside the recording")
            counts[t] += 1
    return dict(
        rate_hz=1000 * sum(counts) / (len(rows) * duration_ms),
        peak=max(counts),
        counts=counts,
    )


def analyse(root):
    data = root / "experiments" / SLUG / "data"
    events, run, fingerprint = read_stage(data / "live", "compute")
    cfg = run["configuration"]
    duration = cfg["cycles"] * cfg["period_ms"]
    results = {name: measure(rows, duration) for name, rows in events.items()}
    save_stage(data, "analyse", results, dict(bin_ms=1), fingerprint)
    for name, row in results.items():
        print(f"{name}: {row['rate_hz']:g} Hz, peak {row['peak']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--archive", help="Freeze the current results instead of analysing"
    )
    args = parser.parse_args()
    if args.archive is not None:
        snapshot(ROOT / "experiments" / SLUG / "data", args.archive)
    else:
        analyse(ROOT)
