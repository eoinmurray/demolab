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
        self.assertEqual(re.findall(r'class="card" id="([^"]+)"', self.home), [
            "python-experiment", "matplotlib-figures", "html-slides", "html-article",
            "html-animation", "html-blog", "html-homepage"])
        self.assertEqual(re.findall(r'data-note="[^"]+">([^<]+)', self.home),
                         ["1. Install", "2. Create", "3. Refine"])
        for text in ("labelled illustrative", "Keep the values and units unchanged",
                     "latest stable release", "machine learning and computational neuroscience",
                     'href="/design/base.css"', 'href="/docs.css"', 'src="/prompts.js"',
                     "https://demolab.eoinmurray.info/AGENTS.md", 'href="/AGENTS.md"'):
            self.assertIn(text, self.home)
        self.assertNotRegex(self.home, r"<(iframe|pre|img)\b")
        instructions = (DIST / "AGENTS.md").read_text()
        self.assertIn("eoinmurray/demolab/main/tools/install.py", instructions)
        self.assertIn("--update", instructions)

    def test_clipboard(self):
        context = quickjs.Context()
        context.eval("""
            let copy, change, selected, copied, deny = false;
            const button = {
                querySelector: () => ({}),
                addEventListener(_, fn) { copy = fn; }
            };
            const toggle = {
                parentElement: {}, checked: false,
                addEventListener(_, fn) { change = fn; }
            };
            const content = {
                firstElementChild: {},
                get innerText() { return this.firstElementChild.hidden ? "Task" : "Setup\\nTask"; }
            };
            const document = {querySelectorAll: () => [{
                querySelectorAll: key => key === ".prompt" ? [content] : [],
                querySelector: key => key === "input" ? toggle : button
            }]};
            const navigator = {clipboard: {writeText: async text => {
                if (deny) throw Error();
                copied = text;
            }}};
            const location = {hash: ""};
            const window = {
                addEventListener() {},
                getSelection: () => ({selectAllChildren(p) { selected = p; }})
            };
            function clearTimeout() {}
            function setTimeout() {}
        """)
        context.eval((DIST / "prompts.js").read_text())
        for action, expected in [("", "Task"), ("toggle.checked=true; change();", "Setup\nTask"),
                                 ("toggle.checked=false; change();", "Task"), ("deny=true;", "Task")]:
            context.eval(action + "copy()")
            while context.execute_pending_job():
                pass
            self.assertEqual(context.eval("copied"), expected)
        self.assertTrue(context.eval("selected === content"))

    def test_routes(self):
        seen = set()
        for name, slug, art in re.findall(
                r'<a class="card" id="([^"]+)" href="/templates/([^/]+)/">(.*?)</a>',
                self.home, re.S):
            with self.subTest(template=name):
                seen.add(name)
                self.assertIn((DOCS / f"src/art/{slug}.svg").read_text().strip(), art)
                detail = (DIST / "templates" / slug / "index.html").read_text()
                for text in (f'href="/{slug}.txt"', "Include setup if needed",
                             "Stop if an older version is installed", "latest stable release to be 8+",
                             "https://demolab.eoinmurray.info/AGENTS.md"):
                    self.assertIn(text, detail)
                self.assertEqual(detail.count('class="copy"'), 1)
                self.assertNotRegex(detail, r"<input[^>]*checked")
                self.assertIn('<div class="prompt"><span hidden>', detail)
                example = (DIST / slug / "index.html").read_text()
                if slug == "slides":
                    task = re.search(r'<div class="prompt">(Use Demolab to turn.*?)</div>', self.home)[1]
                    self.assertIn(task, detail)
                if slug == "python-experiment":
                    self.assertLess(detail.index("Stop at the plan"), detail.index('<article class="story">'))
                    self.assertNotIn("<img", detail)
                    self.assertIn('href="/python-experiment/"', detail)
                    for anchor in re.findall(r'href="/python-experiment/#([^"]+)"', detail):
                        self.assertIn(f'id="{anchor}"', example)
                else:
                    self.assertIn("After the first draft", detail)
                    preview = re.search(r'<img src="/([^"]+)"', detail)[1]
                    self.assertGreater((DIST / preview).stat().st_size, 0)
                    anchor = re.search(fr'href="/{slug}/([^"]*)">Open ', detail)[1]
                    if anchor:
                        slide = int(anchor.removeprefix("#slide-"))
                        self.assertLessEqual(slide, example.count('<section class="slide'))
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
