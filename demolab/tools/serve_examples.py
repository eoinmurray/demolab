"""Compatibility launcher for the Bun/Astro Demolab documentation."""

import os
from pathlib import Path
import sys


if __name__ == "__main__":
    docs = Path(__file__).resolve().parents[1] / "docs"
    os.execvp("bun", ["bun", "run", "--cwd", str(docs), "dev", *sys.argv[1:]])
