from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
from pingstore.core import PingstoreError
from pingstore.live import snapshot, verify, workspace

from .analyse import analyse, measure
from .compute import compute, trains
from .recipe import SLUG, configuration


def test_equal_rates():
    cfg = configuration()
    for groups, peak in [(1, 20), (10, 2), (20, 1)]:
        rows = trains(cfg, groups)
        assert len(rows) == 20 and all(len(row) == 10 for row in rows)
        result = measure(rows, 200)
        assert result["rate_hz"] == 50 and result["peak"] == peak
        assert sum(result["counts"]) == 200
    with pytest.raises(ValueError):
        measure([[-1]], 200)


def test_lifecycle():
    # Keep the temporary workspace inside the checkout for Git provenance.
    with TemporaryDirectory(dir=Path.cwd()) as temp:
        root = Path(temp)
        store = root / "experiments"
        compute(root)
        analyse(root)
        slot = workspace(store, SLUG)
        hashes = verify(slot)
        snapshot(store, SLUG, "baseline")
        compute(root)
        assert set(verify(slot)) == {"compute"}
        assert verify(workspace(store, SLUG, "baseline")) == hashes
        (slot / "compute/export/spikes.json").write_text("{}")
        with pytest.raises(PingstoreError):
            analyse(root)
