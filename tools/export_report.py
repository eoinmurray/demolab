"""Export a readable report containing only index.html and assets/."""
import argparse
import re
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from check_report import check_report
from report_images import prepare_report_images


def export_report(source: Path, destination: Path) -> None:
    source, destination = source.resolve(), destination.resolve()
    if destination.is_relative_to(source) or source.is_relative_to(destination):
        raise ValueError("Export and authoring directories must not overlap")
    if destination.exists() and (not destination.is_dir() or any(destination.iterdir())):
        raise ValueError("Export directory must be absent or empty")
    issues = check_report(source)
    if issues:
        raise ValueError("\n".join(issues))
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="report-export-", dir=destination.parent) as temp:
        staged = Path(temp) / "report"
        staged.mkdir()
        shutil.copytree(source / "assets", staged / "assets")
        html = (source / "index.html").read_text(encoding="utf-8")
        html = prepare_report_images(source, html)
        # A linked authoring script is a source download, not a runtime dependency.
        html, count = re.subn(r'href=([\"\x27])(?:\./)?figures\.py\1', 'href="assets/figure-source.txt"', html)
        if count:
            shutil.copyfile(source / "figures.py", staged / "assets/figure-source.txt")
        (staged / "index.html").write_text(html, encoding="utf-8")
        issues = check_report(staged, published=True)
        if issues:
            raise ValueError("\n".join(issues))
        if destination.exists():
            destination.rmdir()
        shutil.move(str(staged), destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        export_report(args.source, args.out)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(f"Exported: {args.out.resolve() / 'index.html'}")


if __name__ == "__main__":
    main()
