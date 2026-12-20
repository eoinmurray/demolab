"""Functional checks for portable report authoring. Run via unittest with uv."""
from pathlib import Path
import shutil
import os
import json
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from check_report import check_report, check_python
from create_report import DESIGN_ROOT, DEMOLAB_ROOT, TEMPLATES_ROOT, create_report, version_assets, stamp_demolab_version, demolab_version
from render_math import render_math
from export_report import export_report


class ToolsTests(unittest.TestCase):
    def test_standalone_experiment(self):
        demo = TEMPLATES_ROOT / "python-experiment/example"
        code = self.root / "example/code"
        shutil.copytree(demo / "code", code)
        subprocess.run([sys.executable, "-E", "-S", str(code / "test.py")],
                       cwd=self.root, check=True, capture_output=True)
        # Plotting must keep its own read-only copy after export or relocation.
        helper = (code / "evidence.py").read_text()
        readers = helper[helper.index("def archive_path"):helper.index("def save_stage")]
        self.assertIn(readers, (demo / "report/figures.py").read_text())

    def test_article_reference_matches_generator(self):
        import html
        import re
        import runpy

        root = TEMPLATES_ROOT / "html-article/example"
        article = (root / "index.html").read_text()
        evidence = json.loads((root / "assets/evidence.json").read_text())
        listing = article.split('<pre class="code-listing"><code>')[1].split('</code>')[0]
        source = html.unescape(re.sub(r"<[^>]*>", "", listing))
        self.assertIn(source, (root / "figures.py").read_text())
        peaks = runpy.run_path(str(root / "figures.py"))["peak_indices"]
        self.assertEqual(peaks([1, 4, 2, 2, 1]), [1])
        self.assertEqual(peaks([4, 1, 3, 3, 1, 4]), [])
        self.assertEqual(peaks([]), [])
        results = article.split('id="table-4"')[1].split("</table>")[0]
        summary = evidence["sample_summary"]
        for value in [*summary["means_hz"], summary["difference_t"],
                      *(x for bounds in summary["intervals_hz"] for x in bounds)]:
            self.assertIn(f"{value:.2f}".replace("-", "−"), results)

    def setUp(self):
        self.temporary = TemporaryDirectory(prefix="editorial-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)

    def test_article_can_share_a_sibling_slide_generator(self):
        article = self.root / "article"
        create_report(article, "article")
        (article / "figures.py").unlink()
        self.assertIn("Missing report-owned figures.py", check_report(article))
        slides = self.root / "slides"
        create_report(slides, "slides")
        self.assertEqual(check_report(article), [])
        destination = self.root / "export"
        export_report(article, destination)
        shutil.rmtree(slides)
        self.assertEqual(check_report(destination, published=True), [])

    def test_asset_versions_change_only_when_contents_change(self):
        create_report(self.root, "slides")
        file = self.root / "index.html"
        before = file.read_text()
        self.assertIn('assets/slides.css?v=', before)
        self.assertIn('assets/slides.js?v=', before)
        version_assets(self.root)
        self.assertEqual(file.read_text(), before)
        css = self.root / "assets/slides.css"
        css.write_text(css.read_text() + '\n/* updated references */\n')
        version_assets(self.root)
        self.assertNotEqual(file.read_text(), before)
        self.assertEqual(file.read_text().count('assets/slides.css?v='), 1)
        self.assertEqual(check_report(self.root), [])

    def test_explicit_target_commands(self):
        for profile in ("article", "blog", "slides"):
            with self.subTest(profile=profile):
                out = self.root / profile
                result = subprocess.run(
                    [sys.executable, str(DEMOLAB_ROOT / "tools/create_report.py"),
                     "--target", f"html-{profile}", "--out", str(out)],
                    capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertTrue((out / f"assets/{profile}.css").is_file())
                source = (out / "index.html").read_text()
                self.assertIn(f'assets/{profile}.css?v=', source)
                if profile == "blog":
                    self.assertNotIn("<script", source)
                else:
                    self.assertTrue((out / f"assets/{profile}.js").is_file())
                    self.assertIn(f'assets/{profile}.js?v=', source)
                self.assertIn('rel="preload" href="assets/fonts/cmunrm.ttf"', source)
                self.assertEqual(check_report(out), [])

    def test_demolab_version_is_pinned_visible_and_idempotent(self):
        for profile in ("article", "blog", "slides"):
            with self.subTest(profile=profile):
                out = self.root / profile
                create_report(out, profile)
                file = out / "index.html"
                original = file.read_text()
                stamp_demolab_version(out)
                self.assertEqual(file.read_text(), original)
                self.assertEqual(original.count('data-demolab-version='), 1)
                self.assertIn(f'Demolab v{demolab_version()}', original)
                # Validation checks the pinned snapshot, not today's authoring platform.
                snapshot = out / "assets/design.json"
                tokens = json.loads(snapshot.read_text())
                tokens["demolab_version"] = "0.9.0"
                snapshot.write_text(json.dumps(tokens))
                file.write_text(original.replace(demolab_version(), "0.9.0"))
                self.assertEqual(check_report(out), [])
                file.write_text(file.read_text().replace('data-demolab-version="0.9.0"', 'data-demolab-version="0.8.0"'))
                self.assertTrue(any("version label" in issue for issue in check_report(out)))

    def test_legacy_export_and_explicit_upgrade(self):
        from create_report import copy_assets

        report = self.root / "historical"
        create_report(report, "article")
        page = report / "index.html"
        snapshot = report / "assets/design.json"
        legacy = page.read_text().replace("demolab-version", "system-version").replace("Demolab v", "System v").replace(demolab_version(), "5.6.1")
        page.write_text(legacy)
        design = json.loads(snapshot.read_text())
        del design["demolab_version"]
        design["system_version"] = "5.6.1"
        snapshot.write_text(json.dumps(design))
        output = self.root / "reading"
        export_report(report, output)
        self.assertIn("System v5.6.1", (output / "index.html").read_text())
        self.assertEqual(page.read_text(), legacy)
        copy_assets(report, "article")
        self.assertEqual(check_report(report), [])
        self.assertNotIn("system-version", page.read_text())
        self.assertNotIn("system_version", snapshot.read_text())

    def test_conflicting_versions_fail(self):
        report = self.root / "conflict"
        create_report(report, "slides")
        snapshot = report / "assets/design.json"
        original = snapshot.read_text()
        snapshot.write_text(json.dumps(dict(json.loads(original), system_version="1.0.0")))
        self.assertTrue(any("Conflicting" in error for error in check_report(report)))
        snapshot.write_text(original)
        page = report / "index.html"
        page.write_text(page.read_text().replace("</head>", '<meta name="system-version" content="1.0.0"></head>'))
        self.assertTrue(any("version label" in error for error in check_report(report)))

    def test_relocated_design_creates_independent_report(self):
        relocated = self.root / "design copy"
        shutil.copytree(DEMOLAB_ROOT, relocated, ignore=shutil.ignore_patterns(".git", ".build", "node_modules", ".venv", "__pycache__", "example", "dist", ".astro"))
        out = self.root / "independent report"
        result = subprocess.run([sys.executable, str(relocated / "tools/create_report.py"), "--out", str(out), "--format", "article"], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(check_report(out), [])

    def test_starters_travel_with_spaces_in_paths(self):
        for format in ("article", "blog", "slides"):
            original = self.root / f"original {format}"
            create_report(original, format)
            moved = self.root / f"moved {format}"
            shutil.copytree(original, moved)
            shutil.rmtree(original)
            self.assertEqual(check_report(moved), [])
            self.assertIn("SIL OPEN FONT LICENSE", (moved / "assets/fonts/IBM-OFL.txt").read_text())

    def test_gamma_icons_travel_with_all_exports(self):
        for profile in ("article", "blog", "slides"):
            with self.subTest(profile=profile):
                source = self.root / profile
                create_report(source, profile)
                output = self.root / f"exported {profile}"
                export_report(source, output)
                html = (output / "index.html").read_text()
                for icon in ("favicon.ico", "favicon.svg"):
                    self.assertIn(f'href="assets/{icon}"', html)
                    self.assertEqual((output / "assets" / icon).read_bytes(),
                                     (DESIGN_ROOT / "assets" / icon).read_bytes())

    def test_python_system_dependencies_are_rejected(self):
        file = self.root / "figures.py"
        for source in (
            "import demolab.templates.style",
            "from importlib import import_module\nimport_module('demolab.tools')",
            "from pathlib import Path\nroot = Path('/old/checkout/system/reports')",
            "import system.reports.matplotlib.style",
            "from importlib import import_module\nimport_module('system.templates.matplotlib.style')",
            "from system.reports.matplotlib import style",
            "from importlib import import_module\nimport_module('system.reports.matplotlib.style')",
            "from pathlib import Path\nroot = Path('/old/checkout/demolab/reports')",
            "from pathlib import Path\nroot = Path('.demolab/tools')",
            "import sys\nsys.path.insert(0, '/old/design/matplotlib')",
            "import os\nos.environ['PYTHONPATH'] = '/old/design'",
        ):
            with self.subTest(source=source):
                file.write_text(source)
                self.assertTrue(check_python(file, self.root))
        file.write_text("from report_style import style\nimport matplotlib.pyplot as plt\n")
        self.assertEqual(check_python(file, self.root), [])

    def test_local_plotting_support_survives_removing_design(self):
        relocated = self.root / "temporary design"
        shutil.copytree(DEMOLAB_ROOT, relocated, ignore=shutil.ignore_patterns(".git", ".build", "node_modules", ".venv", "__pycache__", "example", "dist", ".astro"))
        out = self.root / "delivered report"
        result = subprocess.run([sys.executable, str(relocated / "tools/create_report.py"), "--out", str(out)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        shutil.rmtree(relocated)
        self.assertEqual({p.name for p in out.iterdir()}, {"index.html", "figures.py", "assets"})
        for name in ("figures.py", "assets/design.json", "assets/evidence.json"):
            self.assertTrue((out / name).is_file(), name)
        self.assertEqual(check_report(out), [])

    def test_delivered_examples_regenerate_after_relocation(self):
        for profile in ("article", "blog", "slides"):
            with self.subTest(profile=profile):
                original = self.root / f"original {profile}"
                moved = self.root / f"relocated {profile}"
                shutil.copytree(TEMPLATES_ROOT / f"html-{profile}" / "example", original,
                                ignore=shutil.ignore_patterns(".venv", "__pycache__"))
                shutil.move(str(original), moved)
                shutil.rmtree(moved / "assets/figures")
                env = dict(os.environ, PYTHONPATH="")
                result = subprocess.run([sys.executable, str(moved / "figures.py")],
                                        cwd=self.root, env=env, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertTrue((moved / "assets/figures/comparison.svg").is_file())
                self.assertEqual(check_report(moved), [])

    def test_layout_and_scientific_data_are_enforced(self):
        create_report(self.root, "article")
        for name in ("pyproject.toml", "uv.lock", ".venv", "report_style.py", "assets/raw.npz", "assets/helper.py", "assets/uv.lock", "assets/.venv"):
            with self.subTest(name=name):
                file = self.root / name
                file.write_text("")
                self.assertTrue(check_report(self.root))
                file.unlink()
        for source in (
            "from experiments.exp183.code import analyse",
            "import experiments.exp183.code.compute",
            "from experiment_io import stage_run",
            "from evidence import save_stage",
        ):
            with self.subTest(source=source):
                (self.root / "figures.py").write_text(source)
                self.assertTrue(check_report(self.root))

    def test_experiment_manifest_must_pin_evidence(self):
        create_report(self.root, "article")
        manifest = self.root / "assets/evidence.json"
        data = {"schema": "pinglab.report-evidence/v1", "kind": "experiment", "experiment": "exp183"}
        manifest.write_text(json.dumps(data))
        self.assertTrue(check_report(self.root))
        data.update(analysis_run="exp183/run001/analyse", compute_runs={"compute": "exp183/run001/compute"})
        manifest.write_text(json.dumps(data))
        self.assertEqual(check_report(self.root), [])

        for identity, valid in (("exp023-r023-compute", True), ("exp183-r023-compute", False),
                                ("exp023-r023-analyse", False), ("exp023-latest-compute", False)):
            with self.subTest(identity=identity):
                data["compute_runs"]["compute"] = identity
                manifest.write_text(json.dumps(data))
                self.assertEqual(not check_report(self.root), valid)

    def test_live_and_archived_fingerprints(self):
        report = self.root / "exp183/report"
        create_report(report, "slides")
        manifest = report / "assets/evidence.json"
        hashes = {"compute": "a" * 64, "analyse": "b" * 64}
        for slot in ("live", "archive/baseline"):
            data = report.parent / "data" / slot
            for stage in hashes:
                (data / stage).mkdir(parents=True)
                (data / stage / "run.json").write_text("{}")
            (data / "fingerprints.json").write_text(json.dumps(hashes))
            evidence = dict(schema="pinglab.report-evidence/v1", kind="experiment",
                            experiment="exp183", analysis_run=f"exp183/{slot}/analyse",
                            compute_runs={"compute": f"exp183/{slot}/compute"}, fingerprints=hashes)
            manifest.write_text(json.dumps(evidence))
            self.assertEqual(check_report(report), [])
            (data / "fingerprints.json").write_text("{}")
            self.assertTrue(any("stale" in issue for issue in check_report(report)))

    def test_readable_export_relocates_without_authoring(self):
        source = self.root / "authoring"
        create_report(source, "slides")
        html = source / "index.html"
        html.write_text(html.read_text().replace('</main>', '<a href="figures.py">Plot source</a></main>'))
        destination = self.root / "export"
        export_report(source, destination)
        self.assertEqual({p.name for p in destination.iterdir()}, {"index.html", "assets"})
        self.assertIn('href="assets/figure-source.txt"', (destination / "index.html").read_text())
        self.assertTrue((destination / "assets/figure-source.txt").is_file())
        self.assertIn(f'Demolab v{demolab_version()}', (destination / "index.html").read_text())
        shutil.rmtree(source)
        moved = self.root / "relocated reading copy"
        shutil.move(str(destination), moved)
        self.assertEqual(check_report(moved, published=True), [])
        (moved / "figures.py").write_text("")
        self.assertTrue(check_report(moved, published=True))

    def test_export_refuses_overlap_overwrite_and_invalid_source(self):
        source = self.root / "authoring"
        create_report(source, "article")
        with self.assertRaisesRegex(ValueError, "overlap"):
            export_report(source, source / "export")
        destination = self.root / "existing"
        destination.mkdir()
        (destination / "keep.txt").write_text("preserve")
        with self.assertRaisesRegex(ValueError, "empty"):
            export_report(source, destination)
        (source / "assets/base.css").unlink()
        with self.assertRaisesRegex(ValueError, "missing"):
            export_report(source, self.root / "invalid export")
        self.assertFalse((self.root / "invalid export").exists())
        self.assertEqual((destination / "keep.txt").read_text(), "preserve")

    def test_refuses_overwrite_and_invalid_formats(self):
        keep = self.root / "keep.txt"
        keep.write_text("preserve")
        with self.assertRaisesRegex(ValueError, "refusing"):
            create_report(self.root, "article")
        with self.assertRaisesRegex(ValueError, "Format"):
            create_report(self.root / "invalid", "unknown")
        self.assertEqual(keep.read_text(), "preserve")

    def test_detects_missing_assets_anchors_external_resources_and_escape(self):
        (self.root / "index.html").write_text('<link rel="stylesheet" href="local.css"><a href="#missing">link</a><a href="../outside.html">escape</a><img src="missing.svg"><script src="https://example.com/a.js"></script>')
        (self.root / "local.css").write_text('@font-face{src:url(https://example.com/font.woff)}')
        issues = check_report(self.root)
        for text in ("missing anchor", "escapes report", "missing alt", "missing missing.svg", "External runtime asset"):
            self.assertTrue(any(text in issue for issue in issues), (text, issues))

    def test_external_citations_and_cross_document_anchors(self):
        create_report(self.root, "article")
        (self.root / "assets/supplement").mkdir()
        (self.root / "index.html").write_text('<a href="assets/supplement/#methods">Methods</a><a href="https://example.com/paper">Citation</a>')
        (self.root / "assets/supplement/index.html").write_text('<h1 id="methods">Methods</h1>')
        file = self.root / "index.html"
        file.write_text('<html><head></head><body>' + file.read_text() + '</body></html>')
        stamp_demolab_version(self.root)
        self.assertEqual(check_report(self.root), [])

    def test_equations_rerender_locally_and_replace_previous_output(self):
        create_report(self.root, "article")
        file = self.root / "index.html"
        file.write_text(file.read_text().replace('</main>', '<div class="equation" data-tex="E = mc^2" role="math" aria-label="E equals m c squared"></div></main>'))
        self.assertTrue(any("prerendering" in issue for issue in check_report(self.root)))
        for _ in range(2):
            self.assertEqual(render_math(file), 1)
        source = file.read_text()
        self.assertEqual(source.count('data-math-rendered="true"'), 1)
        self.assertEqual(source.count('href="assets/math/katex.min.css"'), 1)
        self.assertIn('class="katex"', source)
        self.assertIn('<math xmlns="http://www.w3.org/1998/Math/MathML"', source)
        self.assertIn('aria-label="E equals m c squared"', source)
        self.assertEqual(check_report(self.root), [])
        self.assertTrue((self.root / "assets/math/fonts/KaTeX_Main-Regular.woff2").exists())
        file.write_text(source.replace('data-tex="E = mc^2"', 'data-tex="x^2"'))
        render_math(file)
        self.assertNotEqual(file.read_text(), source)
        self.assertEqual(check_report(self.root), [])

    def test_katex_aligned_and_inline_math(self):
        create_report(self.root, "article")
        file = self.root / "index.html"
        block = r'<div class="equation" data-tex="\begin{aligned}a&amp;=b\\c&amp;=d\end{aligned}" aria-label="a equals b and c equals d"></div>'
        inline = r'<span data-tex="\mathbb{R}" aria-label="the real numbers"></span>'
        file.write_text(file.read_text().replace('</main>', block + inline + '</main>'))
        self.assertEqual(render_math(file), 2)
        rendered = file.read_text()
        self.assertIn('class="katex-display"', rendered)
        self.assertEqual(rendered.count('data-math-rendered="true"'), 2)
        self.assertEqual(check_report(self.root), [])

    def test_invalid_tex_leaves_document_untouched(self):
        file = self.root / "index.html"
        source = '<div data-tex="x^2" aria-label="x squared"></div><div data-tex="\\unknowncommand{x}" aria-label="unsupported expression"></div>'
        file.write_text(source)
        with self.assertRaises(ValueError):
            render_math(file)
        self.assertEqual(file.read_text(), source)
        self.assertFalse((self.root / "assets").exists())


if __name__ == "__main__":
    unittest.main()
