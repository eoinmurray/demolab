"""Static publication, export and configuration tests; no scientific execution."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml
from build import build, prepare
from config import default_config, load_config


class PublishingTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory(prefix="report-publishing-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.file = self.root / "demolab.yaml"

    def report(self, name="first", kind="slides"):
        report = self.root / "authoring" / name
        (report / "assets").mkdir(parents=True)
        (report / "assets/style.css").write_text("body{color:black}")
        (report / "assets/evidence.json").write_text(
            json.dumps({"schema": "pinglab.report-evidence/v1", "kind": "synthetic"})
        )
        (report / "assets/design.json").write_text(
            json.dumps({"system_version": "1.0.0"})
        )
        (report / "figures.py").write_text('"""Synthetic fixture source."""\n')
        section = ' class="slide"' if kind == "slides" else ""
        (report / "index.html").write_text(
            "<!doctype html><html><head><title>Fixture &amp; evidence</title>"
            '<meta name="description" content="A saved report.">'
            '<meta name="system-version" content="1.0.0">'
            '<link rel="stylesheet" href="assets/style.css"></head><body>'
            f'<section{section}><h1>Fixture</h1><a href="figures.py">Source</a></section>'
            '<small class="system-version" data-system-version="1.0.0">System v1.0.0</small></body></html>'
        )
        return dict(id=name, path=f"authoring/{name}", format=kind, publish=True)

    def config(self, reports, **settings):
        self.file.write_text(
            yaml.safe_dump(
                dict(
                    schema_version=1,
                    publishing=dict(
                        title="Research <catalogue>",
                        output_dir=".build/site",
                        **settings,
                    ),
                    reports=reports,
                )
            )
        )
        return load_config(self.file)

    def test_blog_starter_is_distinct_from_an_article(self):
        from create_report import create_report

        create_report(self.root / "post", "blog")
        post = dict(id="post", path="post", format="blog", publish=True)
        config = self.config([post])
        result = build(config)
        self.assertEqual(result["reports"][0]["format"], "blog")
        self.assertTrue((config.output / "post/assets/blog.css").is_file())
        with self.assertRaisesRegex(ValueError, "format disagrees"):
            prepare(self.config([dict(post, format="article")]), self.root / "wrong")

    def test_default_and_legacy_config(self):
        from contextlib import redirect_stderr
        from io import StringIO

        self.config([])
        self.assertEqual(default_config(self.root), self.file)
        legacy = self.root / "system.yaml"
        self.file.rename(legacy)
        warning = StringIO()
        with redirect_stderr(warning):
            self.assertEqual(default_config(self.root), legacy)
        self.assertIn("deprecated", warning.getvalue())
        self.config([])
        with self.assertRaisesRegex(ValueError, "Both"):
            default_config(self.root)
        for file in (self.file, legacy):
            self.assertEqual(load_config(file).file, file)

    def test_mixed_catalogue_keeps_report_versions(self):
        old = self.report("old")
        new = self.report("new")
        root = self.root / new["path"]
        for file in (root / "index.html", root / "assets/design.json"):
            file.write_text(file.read_text().replace("system", "demolab").replace("System v", "Demolab v").replace("1.0.0", "7.0.0"))
        result = build(self.config([old, new]))
        self.assertEqual(result["demolab_version"], result["system_version"])
        self.assertEqual(
            {r["id"]: r["demolab_version"] for r in result["reports"]},
            {"old": "1.0.0", "new": "7.0.0"},
        )
        for item in result["reports"]:
            self.assertEqual(item["system_version"], item["demolab_version"])

    def test_build_exports_only_reports_and_preserves_pinned_versions(self):
        slides = self.report()
        article = self.report("second", "article")
        draft = dict(id="draft", path="not-created", format="article", publish=False)
        (self.root / ".env").write_text("PRIVATE=not-public")
        config = self.config([slides, article, draft], base_path="/pinglab/")
        result = build(config)
        self.assertEqual(len(result["reports"]), 2)
        self.assertTrue((config.output / ".nojekyll").exists())
        page = (config.output / "index.html").read_text()
        self.assertIn("Research &lt;catalogue&gt;", page)
        self.assertIn("./assets/homepage.css", page)
        self.assertIn('href="./favicon.svg"', page)
        for icon in ("favicon.svg", "favicon.ico"):
            self.assertTrue((config.output / icon).is_file())
        self.assertNotIn("<script", page)
        self.assertIn("Fixture &amp; evidence", page)
        self.assertIn('href="first/"', page)
        self.assertFalse((config.output / "reports").exists())
        self.assertFalse((config.output / "draft").exists())
        self.assertFalse((config.output / ".env").exists())
        exported = config.output / "first"
        self.assertEqual({p.name for p in exported.iterdir()}, {"index.html", "assets"})
        self.assertIn(
            'href="assets/figure-source.txt"', (exported / "index.html").read_text()
        )
        self.assertEqual(result["reports"][0]["system_version"], "1.0.0")
        self.assertFalse(list(config.output.rglob("*.py")))

    def test_failed_build_preserves_previous_and_new_selection_removes_stale_reports(
        self,
    ):
        report = self.report()
        config = self.config([report])
        build(config)
        before = (config.output / "index.html").read_bytes()
        invalid = dict(id="missing", path="missing", format="article", publish=True)
        with self.assertRaises(OSError):
            build(self.config([report, invalid]))
        self.assertEqual((config.output / "index.html").read_bytes(), before)
        build(self.config([]))
        self.assertFalse((config.output / "first").exists())
        self.assertIn(
            "No reports have been selected", (config.output / "index.html").read_text()
        )
        self.assertFalse(list(self.root.glob(".publication-build-*")))

    def test_repeated_dev_start_and_static_build_share_one_workspace(self):
        config = self.config([self.report()])
        workspace = self.root / ".build"
        dev = workspace / "dev"
        prepare(config, dev, live=True)
        prepare(config, dev, live=True)
        routes = (dev / "live-reports.json").read_bytes()
        build(config)
        self.assertEqual((dev / "live-reports.json").read_bytes(), routes)
        self.assertEqual(
            {p.name for p in workspace.iterdir()}, {"dev", "site", "publishing.lock"}
        )
        self.assertFalse(list(self.root.glob(".publication*")))

    def test_refuses_unmanaged_output_and_copied_scientific_arrays(self):
        report = self.report()
        config = self.config([report])
        config.output.mkdir(parents=True)
        (config.output / "keep.txt").write_text("preserve")
        with self.assertRaisesRegex(ValueError, "unmanaged"):
            build(config)
        self.assertEqual((config.output / "keep.txt").read_text(), "preserve")
        (config.output / "keep.txt").unlink()
        (self.root / "authoring/first/assets/raw.npz").write_bytes(b"not publishable")
        with self.assertRaisesRegex(ValueError, "Scientific data"):
            build(config)
        self.assertEqual(list(config.output.iterdir()), [])

    def test_config_paths_duplicates_types_and_format_are_validated(self):
        report = self.report()
        for update in (
            dict(path="../outside"),
            dict(path=str(self.root)),
            dict(publish="yes"),
            dict(id="assets"),
        ):
            with self.subTest(update=update), self.assertRaises(ValueError):
                self.config([{**report, **update}])
        with self.assertRaisesRegex(ValueError, "unique"):
            self.config([report, report])
        for value in ("../pinglab", "/../", "/a//b/", "https://example.com/"):
            with self.subTest(base_path=value), self.assertRaises(ValueError):
                self.config([report], base_path=value)
        with self.assertRaisesRegex(ValueError, "Unknown publishing"):
            self.config([report], output_dir_override=True)

    def test_explicit_dates_render_chronologically_with_undated_last(self):
        older = {**self.report("exp180", "slides"), "title": "Older", "date": "2026-10"}
        undated = {**self.report("undated", "article"), "title": "Undated entry"}
        newer = {
            **self.report("newer", "article"),
            "title": "Newest",
            "date": "2026-12-16",
        }
        config = self.config([older, undated, newer])
        build(config)
        page = (config.output / "index.html").read_text()
        self.assertIn('datetime="2026-12-16"', page)
        self.assertIn("December 2026", page)
        self.assertIn("October 2026", page)
        self.assertNotIn("#180<", page)
        self.assertNotIn("profile", json.loads((config.output / "publication.json").read_text()))
        self.assertNotIn("Slides ·", page)
        self.assertNotIn("Article ·", page)
        self.assertIn('href="exp180/"', page)
        self.assertLess(page.index(">Newest<"), page.index(">Older<"))
        self.assertLess(page.index(">Older<"), page.index(">Undated entry<"))
        for invalid in ("yesterday", "2026-13", "2026-02-30", True):
            with self.subTest(date=invalid), self.assertRaises(ValueError):
                self.config([{**newer, "date": invalid}])

    def test_public_profile(self):
        report = self.report()
        for index, profile in enumerate((
            {"name": "A & B"},
            {"links": [{"label": "Email", "url": "mailto:team@example.org"}]},
            {"name": "A & B", "affiliation": "Example University", "links": [
                {"label": "Email", "url": "mailto:team@example.org"},
                {"label": "Lab", "url": "https://example.org/research"},
            ]},
        )):
            stage = self.root / f"profile-{index}"
            config = self.config([report], profile=profile, description="Our research.")
            prepare(config, stage, live=True)
            build(config)
            for path in (stage / "catalogue.json", config.output / "publication.json"):
                self.assertEqual(json.loads(path.read_text())["profile"], profile)
            page = (config.output / "index.html").read_text()
            self.assertEqual("A &amp; B" in page, "name" in profile)
            self.assertIn(">Our research.</p>", page)
            self.assertEqual("Example University" in page, "affiliation" in profile)
            self.assertEqual("Researcher links" in page, "links" in profile)
            for link in profile.get("links", []):
                self.assertIn(f'href="{link["url"]}"', page)
                self.assertLess(page.index(link["url"]), page.index(">Our research.</p>"))

    def test_invalid_profiles(self):
        for profile in (None, {"private": "x"}, {"name": 1}, {"links": "bad"},
                        {"links": [{}]}):
            with self.subTest(profile=profile), self.assertRaises(ValueError):
                self.config([], profile=profile)
        for url in ("javascript:alert(1)", "//example.org", "https:", "mailto:",
                    "https://name:password@example.org", "https://example.org:bad"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                self.config([], profile={"links": [{"label": "Contact", "url": url}]})

    def test_duplicate_yaml_schema_extensions_overlap_and_format_mismatch(self):
        self.file.write_text("schema_version: 1\nschema_version: 1\n")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            load_config(self.file)
        report = self.report()
        config = self.config([report])
        data = yaml.safe_load(self.file.read_text())
        data["figures"] = {"future_setting": True}
        self.file.write_text(yaml.safe_dump(data))
        self.assertEqual(load_config(self.file).reports[0].id, "first")
        data["publishing"]["output_dir"] = "authoring"
        self.file.write_text(yaml.safe_dump(data))
        with self.assertRaisesRegex(ValueError, "overlap"):
            load_config(self.file)
        report["format"] = "article"
        with self.assertRaisesRegex(ValueError, "format disagrees"):
            build(self.config([report]))
        self.assertFalse(config.output.exists())

    def test_legacy_homepage_is_preserved(self):
        home = self.root / "homepage"
        home.mkdir()
        legacy = home / "index.astro"
        legacy.write_text("custom")
        with self.assertRaisesRegex(ValueError, "legacy Astro"):
            self.config([], homepage="homepage")
        self.assertEqual(legacy.read_text(), "custom")
        self.assertFalse((home / "index.html").exists())

    def test_user_homepage_and_redirects(self):
        report = self.report()
        home = self.root / "home"
        (home / "public").mkdir(parents=True)
        (home / "public/brand.txt").write_text("Local")
        page = home / "index.html"
        page.write_text(
            "<html><body>Custom {{ catalogue.schema }}</body></html>"
        )
        config = self.config([report], homepage="home", redirects={"old/page": "first"})
        build(config)
        self.assertIn(
            "Custom pinglab.publication/v1", (config.output / "index.html").read_text()
        )
        self.assertIn(
            "../../first/", (config.output / "old/page/index.html").read_text()
        )
        self.assertEqual((config.output / "brand.txt").read_text(), "Local")
        self.assertFalse((config.output / "homepage.json").exists())
        before = (config.output / "index.html").read_bytes()
        page.write_text('<html><body><img src="missing.svg"></body></html>')
        with self.assertRaisesRegex(ValueError, "Broken local link"):
            build(config)
        self.assertEqual((config.output / "index.html").read_bytes(), before)
        for name in ("first", "CNAME", "publication.json", "index.html", "old", ".env"):
            with self.subTest(name=name):
                asset = home / "public" / name
                asset.touch()
                with self.assertRaises(ValueError):
                    build(config)
                asset.unlink()
        for settings in (
            dict(homepage="missing"),
            dict(redirects={"old": "missing"}),
            dict(redirects={"../unsafe": "first"}),
            dict(redirects={"first": "first"}),
        ):
            with self.assertRaises(ValueError):
                self.config([report], **settings)

    def test_custom_domain_and_subpath_static_output(self):
        report = self.report()
        config = self.config([report], custom_domain="reports.example.org")
        build(config)
        self.assertEqual((config.output / "CNAME").read_text(), "reports.example.org\n")
        with self.assertRaisesRegex(ValueError, "custom_domain"):
            self.config(
                [report], custom_domain="reports.example.org", base_path="/pinglab/"
            )
        config = self.config([report], base_path="/pinglab/")
        build(config)
        self.assertFalse((config.output / "CNAME").exists())
        page = (config.output / "index.html").read_text()
        self.assertIn('href="first/"', page)
        self.assertIn('href="./assets/base.css"', page)
        self.assertNotIn('href="/assets/', page)
        self.assertTrue((config.output / "first/assets/style.css").is_file())

    def test_live_preparation_keeps_source_paths_private_and_skips_report_copies(self):
        config = self.config([self.report()])
        stage = self.root / "stage"
        prepare(config, stage, live=True)
        self.assertFalse((stage / "public/first").exists())
        self.assertEqual(
            json.loads((stage / "live-reports.json").read_text()),
            {"first": str(config.reports[0].source)},
        )
        for file in (stage / "public").rglob("*"):
            if file.is_file():
                self.assertNotIn(
                    str(config.reports[0].source).encode(), file.read_bytes()
                )


if __name__ == "__main__":
    unittest.main()
