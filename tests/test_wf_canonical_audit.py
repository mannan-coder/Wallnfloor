"""Regression fixtures for GSC template and legacy hrefs."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from wf_canonical_audit import Links, navigation_issue

class NavigationTests(unittest.TestCase):
    base = "https://www.wallnfloor.com/pvc-panel.html"

    def test_templates(self):
        for href in ("{{cat.anchor}}", "%7B%7bwaLinkSpecific%7D%7d",
                     "{%7Bcap.href}}", "%257B%257Bcat.anchor%257D%257D",
                     "/%7b{cap.href%7d}", "https://www.wallnfloor.com/{{x}}"):
            with self.subTest(href=href):
                self.assertEqual(navigation_issue(self.base, href), "unresolved template href")

    def test_legacy(self):
        for href in ("curtains.html", "/curtains.html?utm_source=x",
                     "https://wallnfloor.com/curtains.html#top",
                     "/%63urtains.html", "http://127.0.0.1:8765/curtains.html"):
            with self.subTest(href=href):
                base = "http://127.0.0.1:8765/" if "127.0.0.1" in href else self.base
                self.assertEqual(navigation_issue(base, href), "legacy curtains href")

    def test_valid(self):
        for href in ("#curtains", "motorized-curtains.html", "bedroom-curtains.html",
                     "https://example.com/curtains.html", "mailto:info@example.com",
                     "https://wa.me/123?text=Hello%20there",
                     "product.html?color=%7Bblue%7D"):
            with self.subTest(href=href):
                self.assertIsNone(navigation_issue(self.base, href))

    def test_parsed_anchors_and_image_maps(self):
        parser = Links()
        parser.feed('<a href=&#123;&#123;cat.anchor&#125;&#125;>X</a>'
                    '<area href="%7b%7Bcap.href%7D%7D"><a href="#valid">Y</a>'
                    '<script>const x = "{{notAnHref}}";</script>')
        self.assertEqual(len(parser.hrefs), 3)
        self.assertEqual([navigation_issue(self.base, h) for h in parser.hrefs],
                         ["unresolved template href", "unresolved template href", None])

if __name__ == "__main__":
    unittest.main()
