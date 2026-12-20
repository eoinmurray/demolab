"""Local JSON evidence for the small, single-writer timing tutorial."""

import json
import re
import shutil
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory


def archive_path(data, name):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", name) or re.fullmatch(r"run[0-9]+", name):
        raise ValueError("Choose a descriptive archive name, e.g. baseline")
    return data / "archive" / name


def read_stage(slot, stage):
    folder = slot / stage
    raw = (folder / "run.json").read_bytes()
    fingerprint = sha256(raw).hexdigest()
    if fingerprint != json.loads((slot / "fingerprints.json").read_text())[stage]:
        raise ValueError(f"Modified {stage} metadata")
    run = json.loads(raw)
    filename = {"compute": "spikes.json", "analyse": "summary.json"}[stage]
    payload = (folder / "export" / filename).read_bytes()
    if sha256(payload).hexdigest() != run["sha256"]:
        raise ValueError(f"Modified {filename}")
    return json.loads(payload), run, fingerprint


def read_pair(slot):
    _, _, compute_hash = read_stage(slot, "compute")
    summary, run, _ = read_stage(slot, "analyse")
    if run["compute"] != compute_hash:
        raise ValueError("Analysis belongs to a different recording")
    return summary


def save_stage(data, stage, payload, configuration, compute_hash=None):
    """Prepare a replacement before moving the old live directory aside."""
    live = data / "live"
    data.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=data) as temp:
        new = Path(temp) / "new"
        export = new / stage / "export"
        export.mkdir(parents=True)
        hashes = {}
        if stage == "analyse":
            shutil.copytree(live / "compute", new / "compute")
            hashes["compute"] = compute_hash
        filename = {"compute": "spikes.json", "analyse": "summary.json"}[stage]
        raw = json.dumps(payload).encode()
        (export / filename).write_bytes(raw)
        run = dict(configuration=configuration, sha256=sha256(raw).hexdigest())
        if stage == "analyse":
            run["compute"] = compute_hash
        metadata = json.dumps(run).encode()
        (new / stage / "run.json").write_bytes(metadata)
        hashes[stage] = sha256(metadata).hexdigest()
        (new / "fingerprints.json").write_text(json.dumps(hashes))
        if stage == "analyse":
            read_pair(new)
        # Keep the backup outside temporary cleanup if rollback itself fails.
        old = data / '.previous-live'
        if old.exists():
            raise FileExistsError(f'Inspect the interrupted replacement at {old}')
        if live.exists():
            read_stage(live, "compute")
            live.rename(old)
        try:
            new.rename(live)
        except OSError:
            if old.exists():
                old.rename(live)
            raise
        if old.exists():
            shutil.rmtree(old)


def snapshot(data, name):
    target = archive_path(data, name)
    if target.exists():
        raise FileExistsError(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as temp:
        copy = Path(temp) / "snapshot"
        shutil.copytree(data / "live", copy)
        read_pair(copy)
        copy.rename(target)
