"""One fixed demonstration. All times are integer milliseconds."""

from pathlib import Path

SLUG = "exp000"
ROOT = Path("tmp/timing-tutorial")


def configuration():
    return dict(
        cells=20, cycles=10, period_ms=20, groups=dict(together=1, pairs=10, spread=20)
    )
