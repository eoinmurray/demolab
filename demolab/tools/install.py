"""Install or update a verified Demolab release from the host Git root."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import tarfile
import tempfile
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(".demolab")
CONFIG = Path("demolab.yaml")
REPO = "eoinmurray/demolab"
GUIDE = "https://demolab.eoinmurray.info/AGENTS.md"
MARKER = "<!-- Demolab -->"
INSTRUCTIONS = f"""{MARKER}
For Demolab work, read `.demolab/AGENTS.md` and use `.demolab/` for platform paths.
To restore a missing installation or update Demolab, follow {GUIDE}.
"""
RECEIPT = ".installed.json"


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def download(url):
    with urlopen(url, timeout=60) as response:
        return response.read()


def latest():
    release = json.loads(download(f"https://api.github.com/repos/{REPO}/releases/latest"))
    tag = release["tag_name"]
    if not re.fullmatch(r"demolab-v\d+\.\d+\.\d+", tag):
        raise ValueError(f"Unexpected release tag {tag}")
    return tag.removeprefix("demolab-v")


def extract(stage, version):
    name = f"demolab-{version}.tar.gz"
    url = f"https://github.com/{REPO}/releases/download/demolab-v{version}/{name}"
    checksum = download(url + ".sha256").decode().split()
    data = download(url)
    if checksum != [hashlib.sha256(data).hexdigest(), name]:
        raise ValueError("Release checksum mismatch")
    archive = stage / name
    archive.write_bytes(data)
    with tarfile.open(archive, "r:gz") as tar:
        for member in tar:
            path = Path(member.name)
            if (path.parts[:1] != ("demolab",) or ".." in path.parts
                    or not (member.isfile() or member.isdir())):
                raise ValueError(f"Unsafe archive member {member.name}")
            tar.extract(member, stage, filter="data")
    tree = stage / "demolab"
    if (tree / "VERSION").read_text().strip() != version:
        raise ValueError("Release version mismatch")
    return tree


def manifest(tree):
    files = {}
    for directory, dirs, names in os.walk(tree):
        folder = Path(directory)
        dirs[:] = [d for d in dirs if d not in {"node_modules", ".venv", ".astro", "__pycache__"}
                   and folder / d != tree / "docs/dist"]
        for name in names:
            path = folder / name
            if path == tree / RECEIPT:
                continue
            if path.is_symlink() or not path.is_file():
                raise ValueError(f"Unexpected local file {path}")
            files[str(path.relative_to(tree))] = hashlib.sha256(path.read_bytes()).hexdigest()
    return files


def integration():
    changes = {}
    for file in map(Path, [".gitignore", "AGENTS.md", "demolab.yaml"]):
        if file.is_symlink():
            raise ValueError(f"Refusing to edit symlink {file}")
        original = file.read_bytes() if file.exists() else None
        content = original or b""
        if file == CONFIG:
            if original is not None:
                continue
            addition = "schema_version: 1\n"
        elif file.name == ".gitignore":
            patterns = ["/.demolab/", "/.build/dev/", "/.build/site/",
                        "/.build/staging/", "/.build/publishing.lock"]
            missing = [p for p in patterns if p.encode() not in content.splitlines()]
            if not missing:
                continue
            addition = "\n".join(missing) + "\n"
        else:
            if MARKER.encode() in content:
                continue
            addition = INSTRUCTIONS
        changes[file] = (original, content + (b"\n" if content else b"") + addition.encode())
    return changes


def verify():
    project = str(ROOT / "publishing")
    subprocess.run(["uv", "run", "--locked", "--project", project, "python",
                    f"{project}/build.py", "--describe"], check=True, stdout=subprocess.DEVNULL)
    # Exercise the publisher without replacing any host output.
    with tempfile.TemporaryDirectory() as work:
        config = Path(work).resolve() / CONFIG
        config.write_text("schema_version: 1\n")
        subprocess.run(["uv", "run", "--locked", "--project", project, "python",
                        f"{project}/build.py", "--config", str(config)], check=True)


def install(update=False, allow_major=False):
    if git("rev-parse", "--show-prefix") or git("ls-files", "--", str(ROOT)):
        raise ValueError("Run from the Git root with no tracked .demolab files")
    if ROOT.is_symlink() or any(Path(p).exists() for p in ("demolab/VERSION", "system/VERSION", "system.yaml")):
        raise ValueError("Existing platform or symlink detected. Review UPDATE.md before migration.")
    changes = integration()
    current = None
    if ROOT.exists():
        if not (ROOT / RECEIPT).is_file() or manifest(ROOT) != json.loads((ROOT / RECEIPT).read_text()):
            raise ValueError("Unmanaged or modified .demolab. Preserve local changes before updating.")
        current = (ROOT / "VERSION").read_text().strip()
    version = latest() if update or not current else current
    if current and version != current:
        if int(version.split(".")[0]) != int(current.split(".")[0]) and not allow_major:
            raise ValueError(f"Major update {current} to {version} requires approval and --allow-major")
        if tuple(map(int, version.split("."))) < tuple(map(int, current.split("."))):
            raise ValueError("Refusing to downgrade Demolab")
    gitdir = Path(git("rev-parse", "--absolute-git-dir"))
    with tempfile.TemporaryDirectory(dir=gitdir) as work:
        incoming = None
        if version != current:
            incoming = extract(Path(work), version)
            (incoming / RECEIPT).write_text(json.dumps(manifest(incoming)))
        backup = None
        installed = False
        edited = {}
        try:
            for file, (before, after) in changes.items():
                edited[file] = before
                file.write_bytes(after)
            subprocess.run(["git", "check-ignore", "-q", ".demolab/VERSION"], check=True)
            if incoming:
                if current:
                    backup = Path(tempfile.mkdtemp(prefix="demolab-backup-", dir=gitdir)) / "demolab"
                    ROOT.rename(backup)
                incoming.rename(ROOT)
                installed = True
                verify()
        except BaseException:
            if installed:
                ROOT.rename(Path(work) / "failed")
            if backup and backup.exists():
                backup.rename(ROOT)
            for file, before in edited.items():
                if before is None:
                    file.unlink(missing_ok=True)
                else:
                    file.write_bytes(before)
            raise
        print(f"Demolab {version} ready in {ROOT}")
        if backup:
            print(f"Previous installation retained at {backup}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--update", action="store_true")
    parser.add_argument("--allow-major", action="store_true")
    args = parser.parse_args()
    try:
        install(args.update, args.allow_major)
    except (ValueError, OSError, subprocess.CalledProcessError, tarfile.TarError) as error:
        raise SystemExit(str(error))
