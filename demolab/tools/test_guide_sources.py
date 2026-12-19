"""Check the downloadable guides without importing or executing an experiment."""

import re
import unittest
from html import unescape

from guide_sources import PLOTS, TUTORIAL, snippets


class GuideSourcesTest(unittest.TestCase):
    def test_code_and_downloads_match(self):
        recipe = snippets()
        for report, count in ((PLOTS, 12), (TUTORIAL / "report", 5)):
            page = (report / "index.html").read_text()
            listings = re.findall(r'<code data-source="(\w+)">(.*?)</code>', page, re.S)
            self.assertEqual(len({key for key, _ in listings}), count)
            for key, code in listings:
                with self.subTest(key=key):
                    download = report / f"assets/source/{key}.txt"
                    if report == PLOTS:
                        expected = recipe(key)
                    else:
                        folder = report if key == "figures" else TUTORIAL / "code"
                        expected = (folder / f"{key}.py").read_text()
                    self.assertEqual(unescape(code), expected)
                    self.assertEqual(download.read_text(), expected)
                    compile(expected, str(download), "exec")
