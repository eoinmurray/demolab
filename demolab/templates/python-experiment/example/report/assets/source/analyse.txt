"""Count spikes in consecutive 1 ms bins using the recorded settings."""

import argparse
import json

from pingstore.live import live_stage, read_stage, snapshot, verify, workspace

if __package__:
    from .recipe import ROOT, SLUG
else:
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
    slot = workspace(root / "experiments", SLUG)
    verify(slot)
    source = read_stage(slot, "compute")
    cfg = source.details["execution"]["configuration"]
    events = json.loads((source.export / "spikes.json").read_text())
    duration = cfg["cycles"] * cfg["period_ms"]
    results = {name: measure(rows, duration) for name, rows in events.items()}
    with live_stage(
        root, SLUG, "analyse", compute=source, configuration=dict(bin_ms=1)
    ) as run:
        (run.export / "summary.json").write_text(json.dumps(results))
    for name, row in results.items():
        print(f"{name}: {row['rate_hz']:g} Hz, peak {row['peak']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--archive", help="Freeze the current results instead of analysing"
    )
    args = parser.parse_args()
    if args.archive:
        snapshot(ROOT / "experiments", SLUG, args.archive)
    else:
        analyse(ROOT)
