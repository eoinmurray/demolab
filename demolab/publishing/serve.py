"""Compatibility entry point; the homepage server is now Bun/Astro."""

import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    project = Path(__file__).resolve().parent
    arguments = list(sys.argv[1:])
    if "--config" in arguments:
        index = arguments.index("--config") + 1
        if index < len(arguments):
            arguments[index] = str(Path(arguments[index]).resolve())
    try:
        raise SystemExit(
            subprocess.call(
                ["bun", "run", "--cwd", str(project), "preview", *arguments],
                cwd=Path.cwd(),
            )
        )
    except KeyboardInterrupt:
        raise SystemExit(130) from None
