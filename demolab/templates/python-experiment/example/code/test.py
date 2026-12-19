"""Run directly with Python. All writes stay in temporary directories."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

if __package__:
    from .analyse import analyse, measure
    from .compute import compute, trains
    from .evidence import read_pair, snapshot
    from .recipe import SLUG, configuration
else:
    from analyse import analyse, measure
    from compute import compute, trains
    from evidence import read_pair, snapshot
    from recipe import SLUG, configuration


class TimingTests(unittest.TestCase):
    def test_equal_rates(self):
        cfg = configuration()
        for groups, peak in [(1, 20), (10, 2), (20, 1)]:
            rows = trains(cfg, groups)
            self.assertEqual([len(row) for row in rows], [10] * 20)
            result = measure(rows, 200)
            self.assertEqual(result["rate_hz"], 50)
            self.assertEqual(result["peak"], peak)
            self.assertEqual(sum(result["counts"]), 200)
        with self.assertRaises(ValueError):
            measure([[-1]], 200)

    def test_lifecycle(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            data = root / "experiments" / SLUG / "data"
            live = data / "live"
            compute(root)
            analyse(root)
            results = read_pair(live)
            snapshot(data, "baseline")
            with self.assertRaises(FileExistsError):
                snapshot(data, "baseline")
            with self.assertRaises(ValueError):
                snapshot(data, "../escape")
            (live / "analyse/export/summary.json").write_text("{}")
            with self.assertRaises(ValueError):
                read_pair(live)
            compute(root)
            self.assertFalse((live / "analyse").exists())
            self.assertEqual(read_pair(data / "archive/baseline"), results)
            (live / "compute/export/spikes.json").write_text("{}")
            with self.assertRaises(ValueError):
                analyse(root)


if __name__ == "__main__":
    unittest.main()
