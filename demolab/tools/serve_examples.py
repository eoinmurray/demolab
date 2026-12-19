"""Start the Python documentation server using the locked publishing environment."""

import os
from pathlib import Path
import sys


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    os.execvp("uv", ["uv", "run", "--locked", "--project", str(root / "publishing"),
                     str(root / "docs/generate.py"), "dev", *sys.argv[1:]])
