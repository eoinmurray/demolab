"""Offline release and host integration tests."""
import hashlib
import io
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest
from unittest.mock import patch

import install


class InstallerTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(work.name)
        subprocess.run(["git", "init", "-q"], check=True)
        self.verify = self.enter_patch("verify")
        self.latest = self.enter_patch("latest", return_value="7.2.1")
        self.download = self.enter_patch("download")
        self.release()

    def enter_patch(self, name, **kwargs):
        mock = patch.object(install, name, **kwargs)
        self.addCleanup(mock.stop)
        return mock.start()

    def release(self, member="demolab/VERSION"):
        version = self.latest.return_value
        data = io.BytesIO()
        with tarfile.open(fileobj=data, mode="w:gz") as archive:
            info = tarfile.TarInfo(member)
            info.size = len(version)
            archive.addfile(info, io.BytesIO(version.encode()))
        body = data.getvalue()
        checksum = f"{hashlib.sha256(body).hexdigest()}  demolab-{version}.tar.gz"
        self.download.side_effect = [checksum.encode(), body]

    def test_setup_repeat_and_upgrade(self):
        Path("AGENTS.md").write_text("Local rules")
        install.CONFIG.write_text("schema_version: 1\n# project\n")
        install.install()
        files = {f: f.read_bytes() for f in Path.cwd().iterdir() if f.is_file()}
        self.assertEqual({f.name for f in files}, {".gitignore", "AGENTS.md", "demolab.yaml"})
        self.assertTrue(Path("AGENTS.md").read_text().startswith("Local rules\n"))
        self.assertIn("# project", install.CONFIG.read_text())
        self.assertNotIn(".demolab", install.git("status", "--short", "-uall"))
        install.install()
        self.latest.assert_called_once()
        self.latest.return_value = "7.3.0"
        self.release()
        install.install(update=True)
        self.assertEqual(Path(".demolab/VERSION").read_text(), "7.3.0")
        self.assertEqual(files, {f: f.read_bytes() for f in files})

    def test_rollback(self):
        Path(".gitignore").write_bytes(b"keep")
        self.verify.side_effect = ValueError("failed")
        with self.assertRaisesRegex(ValueError, "failed"):
            install.install()
        self.assertEqual(Path(".gitignore").read_bytes(), b"keep")
        for path in (install.CONFIG, install.ROOT, Path("AGENTS.md")):
            self.assertFalse(path.exists())
        self.release()
        self.verify.side_effect = None
        install.install()
        self.latest.return_value = "7.3.0"
        self.release()
        self.verify.side_effect = ValueError("failed")
        with self.assertRaisesRegex(ValueError, "failed"):
            install.install(update=True)
        self.assertEqual(Path(".demolab/VERSION").read_text(), "7.2.1")

    def test_refuse_major_and_local_edits(self):
        install.install()
        self.latest.return_value = "8.0.0"
        with self.assertRaisesRegex(ValueError, "Major"):
            install.install(update=True)
        Path(".demolab/local").touch()
        with self.assertRaisesRegex(ValueError, "modified"):
            install.install(update=True, allow_major=True)

    def test_reject_bad_downloads(self):
        self.download.side_effect = [b"bad", b"archive"]
        with self.assertRaisesRegex(ValueError, "checksum"):
            install.install()
        self.release("demolab/../../bad")
        with self.assertRaisesRegex(ValueError, "Unsafe"):
            install.install()
        self.assertFalse(install.ROOT.exists())
