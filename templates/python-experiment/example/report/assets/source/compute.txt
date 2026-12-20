"""Construct exact spike times, without a neural simulator."""

if __package__:
    from .evidence import save_stage
    from .recipe import ROOT, SLUG, configuration
else:
    from evidence import save_stage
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
    cfg = configuration()
    events = {name: trains(cfg, groups) for name, groups in cfg["groups"].items()}
    save_stage(root / "experiments" / SLUG / "data", "compute", events, cfg)
    print("Saved spikes.json")


if __name__ == "__main__":
    compute(ROOT)
