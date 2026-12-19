"""Automatic report figure preparation and export."""

import struct
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from create_report import create_report
from export_report import export_report
from report_images import prepare_report_images


class ReportImageTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "article"
        create_report(self.root, "article")
        self.svg = self.root / "assets/figures/plot.svg"
        self.svg.write_text('<svg width="600pt" height="300pt"></svg>')
        self.img = '<img alt="A &amp; B" src="assets/figures/plot.svg"/>'
        self.link = f'<a href="assets/figures/plot.svg">{self.img}</a>'

    def png_header(self, width, height):
        self.svg.with_suffix(".png").write_bytes(
            b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" + struct.pack(">II", width, height)
        )

    def test_export_preserves_original_and_uses_matching_preview(self):
        self.svg.write_text('<svg viewBox="0 0 100 50">' + " " * 1024**2 + "</svg>")
        self.png_header(1800, 900)
        source = self.root / "index.html"
        html = source.read_text().replace("</main>", self.link + "</main>")
        source.write_text(html)
        out = self.root.parent / "export"
        export_report(self.root, out)
        result = (out / "index.html").read_text()
        self.assertIn('href="assets/figures/plot.svg"', result)
        self.assertIn('src="assets/figures/plot.png"', result)
        self.assertIn(
            'loading="lazy" decoding="async" width="1800" height="900"', result
        )
        self.assertIn('alt="A &amp; B"', result)
        self.assertEqual(source.read_text(), html)
        self.assertEqual(prepare_report_images(out, result), result)

    def test_slide_export_defers_unlinked_figures_and_requires_larger_previews(self):
        deck = self.root.parent / "deck"
        create_report(deck, "slides")
        self.svg = deck / "assets/figures/plot.svg"
        self.svg.write_text('<svg viewBox="0 0 100 50">' + " " * 1024**2 + "</svg>")
        self.png_header(1800, 900)
        self.assertNotIn(".png", prepare_report_images(deck, self.img))
        self.png_header(2800, 1400)
        source = deck / "index.html"
        html = source.read_text().replace("</section>", self.img + "</section>", 1)
        source.write_text(html)
        out = self.root.parent / "export"
        export_report(deck, out)
        result = (out / "index.html").read_text()
        self.assertIn('src="assets/figures/plot.png"', result)
        self.assertIn(
            'loading="lazy" decoding="async" width="2800" height="1400"', result
        )
        self.assertTrue((out / "assets/figures/plot.svg").is_file())
        self.assertEqual(source.read_text(), html)
        self.assertEqual(prepare_report_images(out, result), result)

    def test_reject_inappropriate_previews(self):
        self.png_header(1800, 900)
        self.assertNotIn(".png", prepare_report_images(self.root, self.link))
        self.svg.write_text(self.svg.read_text() + " " * 1024**2)
        self.assertNotIn(".png", prepare_report_images(self.root, self.img))
        for size in [(800, 400), (1800, 1200)]:
            self.png_header(*size)
            self.assertNotIn(".png", prepare_report_images(self.root, self.link))

    def test_explicit_choices_and_non_figures(self):
        html = (
            f"<!-- {self.img} --><script>let x = '{self.img}'</script>"
            f"<picture>{self.img}</picture>"
            + self.img.replace("<img", '<img fetchpriority="high"')
            + self.img.replace("figures/", "icons/")
        )
        self.assertEqual(prepare_report_images(self.root, html), html)
        custom = self.img.replace(
            "<img", '<img loading="eager" width="240" height="120"'
        )
        result = prepare_report_images(self.root, custom)
        self.assertIn('loading="eager" width="240" height="120"', result)
        self.assertNotIn("lazy", result)
        self.assertIn(
            'width="800" height="400"', prepare_report_images(self.root, self.img)
        )
        (self.root / "assets/article.css").unlink()
        self.assertEqual(prepare_report_images(self.root, self.img), self.img)

    def test_missing_incomplete_or_external_assets(self):
        self.svg.write_text("<svg")
        self.assertEqual(prepare_report_images(self.root, self.img), self.img)
        outside = self.root.parent / "outside.svg"
        self.svg.rename(outside)
        self.assertEqual(prepare_report_images(self.root, self.img), self.img)
        outside.write_text('<svg width="50" height="50"/>')
        self.svg.symlink_to(outside)
        self.assertEqual(prepare_report_images(self.root, self.img), self.img)
