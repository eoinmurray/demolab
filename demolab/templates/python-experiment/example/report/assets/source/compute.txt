"""Construct exact spike times, without a neural simulator."""

import json

from pingstore.live import live_stage

if __package__:
    from .recipe import ROOT, SLUG, configuration
else:
    from recipe import ROOT, SLUG, configuration


def trains(cfg, groups):
    period = cfg["period_ms"]
    if cfg["cells"] % groups or period % groups:
        raise ValueError("Groups must divide the cell count and period")
    return [
        [
            cycle * period + (cell % groups) * (period // groups)
            for cycle in range(cfg["cycles"])
        ]
        for cell in range(cfg["cells"])
    ]


def compute(root):
    root.mkdir(parents=True, exist_ok=True)
    cfg = configuration()
    with live_stage(root, SLUG, "compute", configuration=cfg) as run:
        events = {name: trains(cfg, groups) for name, groups in cfg["groups"].items()}
        (run.export / "spikes.json").write_text(json.dumps(events))
    print("Saved spikes.json")


if __name__ == "__main__":
    compute(ROOT)
