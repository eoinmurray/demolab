"""Exercise loopback routing and development changes in an isolated project."""

import json
import unittest
from http.client import HTTPConnection
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from serve import Server, Site, live_site


class ServerTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.config = self.root / "demolab.yaml"
        self.report = self.root / "source"
        assets = self.report / "assets"
        assets.mkdir(parents=True)
        (assets / "blog.css").touch()
        (assets / "figures").mkdir()
        self.image = assets / "figures/example.svg"
        self.image.write_text('<svg width="640" height="480"/>')
        self.page = self.report / "index.html"
        self.page.write_text('<body data-format="blog"><title>One</title><img src="assets/figures/example.svg"></body>')
        (self.report / "figures.py").write_text("# download")
        (self.report / "private.txt").write_text("private")
        (assets / "leak").symlink_to(self.report / "private.txt")
        self.generation = 0
        self.configure("first")

    def configure(self, name):
        self.config.write_text(json.dumps(dict(
            schema_version=1, publishing=dict(base_path="/lab/", redirects={"old/page": name}),
            reports=[dict(id=name, format="blog", path="source", publish=True)])))

    def refresh(self):
        self.generation += 1
        return live_site(self.config, self.root / str(self.generation))

    def start(self, site, refresh=None):
        self.server = Server(0, site, refresh)
        self.addCleanup(self.server.server_close)
        thread = Thread(target=self.server.serve_forever, args=(.05,), daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(self.server.shutdown)

    def request(self, path, status=200):
        client = HTTPConnection(*self.server.server_address, timeout=3)
        try:
            client.request("GET", path)
            response = client.getresponse()
            self.assertEqual(response.status, status, path)
            return response.headers, response.read()
        finally:
            client.close()

    def test_static(self):
        self.start(Site(self.root, "/lab/", {"old/page": "source"}))
        for url in ("/lab/source", "/lab/old/page/"):
            self.assertEqual(self.request(url + "?x=1", 302)[0]["Location"], "/lab/source/?x=1")
        self.assertEqual(self.request("/lab/source/")[1], self.page.read_bytes())
        self.request("/source/", 404)

    def test_live(self):
        self.start(self.refresh(), self.refresh)
        headers, page = self.request("/lab/first/")
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertIn(b"__demolab_revision", page)
        self.assertIn(b'width="640"', page)
        self.assertNotIn(b'width="640"', self.page.read_bytes())
        self.assertIn("text/plain", self.request("/lab/first/figures.py")[0]["Content-Type"])
        for path in ("assets/leak", "private.txt", "assets/%2e%2e%2fprivate.txt", "assets/%5c..%5cprivate.txt"):
            self.request("/lab/first/" + path, 404)
        self.request("/lab/first/assets/%ZZ", 400)
        with self.server.lock:
            self.image.write_text('<svg width="200" height="100"/>')
            self.server.service_actions()
        self.assertIn(b'width="200"', self.request("/lab/first/")[1])
        with self.server.lock:
            self.config.write_text("invalid")
            self.server.service_actions()
        self.request("/lab/first/")
        with self.server.lock:
            self.configure("second")
            self.server.service_actions()
        self.request("/lab/first/", 404)
        self.request("/lab/second/")
        self.assertIn(b'href="second/"', self.request("/lab/")[1])
