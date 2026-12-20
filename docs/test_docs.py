"""Exercise the same static build used for Pages."""

import re
import unittest

import quickjs

from generate import DIST, DOCS, TEMPLATES, build


class DocumentationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build()
        cls.home = (DIST / "index.html").read_text()

    def test_catalogue(self):
        sections = re.findall(r"<h2>(.*?)</h2>(.*?)</section>", self.home, re.S)
        self.assertEqual([(title, re.findall(r'<article id="([^"]+)"', body))
                          for title, body in sections], [
            ("For computational experiments", ["python-experiment", "matplotlib-figures"]),
            ("For reports", ["html-slides", "html-blog", "html-article", "html-animation"]),
            ("For sharing", ["html-homepage"]),
        ])
        self.assertNotRegex(self.home, r"<(iframe|pre|code)\b")
        self.assertEqual(self.home.count("<button "), 1)
        self.assertIn('href="/design/base.css"', self.home)
        self.assertIn("https://demolab.eoinmurray.info/AGENTS.md", self.home)
        self.assertIn('href="/AGENTS.md"', self.home)
        instructions = (DIST / "AGENTS.md").read_text()
        self.assertIn("eoinmurray/demolab/main/tools/install.py", instructions)
        self.assertIn("--update", instructions)

    def test_routes(self):
        seen = set()
        for name, slug in re.findall(r'<article id="([^"]+)".*?href="/templates/([^/]+)/"', self.home, re.S):
            with self.subTest(template=name):
                seen.add(name)
                detail = (DIST / "templates" / slug / "index.html").read_text()
                for text in (f'href="/{slug}/"', f'href="/{slug}.txt"', "When to use it",
                             "Open preview", 'aria-label="Copy prompt for Agent prompt"'):
                    self.assertIn(text, detail)
                preview = re.search(r'<img src="/([^"]+)"', detail)[1]
                self.assertGreater((DIST / preview).stat().st_size, 0)
                self.assertEqual((DIST / f"{slug}.txt").read_bytes(),
                                 (TEMPLATES / name / "README.md").read_bytes())
        self.assertEqual(seen, {p.parent.name for p in TEMPLATES.glob("*/README.md")})

    def test_examples(self):
        home = (DIST / "homepage/index.html").read_text()
        self.assertIn("Mira Chen · Westmere Institute of Neuroscience", home)
        self.assertIn('href="mailto:mira@example.org"', home)
        self.assertNotRegex(home, r"<(svg|img|canvas|video)\b")
        self.assertIn('href="guide/"', home)
        for file in ("assets/base.css", "assets/tokens.css", "assets/homepage.css",
                     "favicon.svg", "guide/index.html"):
            self.assertTrue((DIST / "homepage" / file).is_file())
        for slug, style in {"animation": "slides", "article": "article", "blog": "blog",
                            "slides": "slides", "matplotlib": "slides", "python-experiment": "article"}.items():
            folder = DIST / slug
            self.assertIn(f'href="../{slug}/"', home)
            self.assertEqual(sorted(p.name for p in folder.iterdir()), ["assets", "index.html"])
            self.assertNotIn("__demolab_revision", (folder / "index.html").read_text())
            self.assertTrue((folder / f"assets/{style}.css").is_file())

    def test_downloads(self):
        plots = DIST / "matplotlib"
        page = (plots / "index.html").read_text()
        names = set(re.findall(r'data-source="(\w+)"', page))
        self.assertEqual(len(names), 12)
        for name in names:
            for ext in ("svg", "pdf", "png"):
                path = f"assets/figures/{name}.{ext}"
                self.assertIn(f'href="{path}"', page)
                self.assertGreater((plots / path).stat().st_size, 0)
            self.assertIn(f"def {name}(", (plots / f"assets/source/{name}.txt").read_text())
        for key in ("recipe", "evidence", "compute", "analyse", "test", "figures"):
            folder = "report" if key == "figures" else "code"
            self.assertEqual((DIST / f"python-experiment/assets/source/{key}.txt").read_bytes(),
                             (TEMPLATES / f"python-experiment/example/{folder}/{key}.py").read_bytes())

    def test_animation(self):
        page = (DIST / "animation/index.html").read_text()
        self.assertEqual(page.count('<section class="slide'), 12)
        self.assertEqual(page.count("<canvas aria-label="), 11)
        self.assertNotIn("data-title-toc", page)
        self.assertIn('id="gyre"', page)
        context = quickjs.Context()
        context.eval((DIST / "animation/assets/geometry.js").read_text())
        context.eval((DOCS / "check_geometry.js").read_text())
