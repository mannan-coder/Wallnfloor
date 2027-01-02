import hashlib
import importlib.util
import pathlib
import tempfile
import unittest
spec = importlib.util.spec_from_file_location("apply", pathlib.Path(__file__).resolve().parents[1] / "scripts/deployment/apply-release.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
class ApplyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = pathlib.Path(tmp.name)
        self.stage, self.live = root / "stage", root / "live"
        self.stage.mkdir()
        self.live.mkdir()
        for name in ("index.html", ".htaccess", "robots.txt", "sitemap.xml", "ads.txt"):
            (self.stage / name).write_text("new")
        (self.live / "index.html").write_text("old")
        (self.live / "old.html").write_text("old")
        (self.live / "host.txt").write_text("keep")
        self.previous = {n: hashlib.sha256(b"old").hexdigest() for n in ("index.html", "old.html")}
    def test_apply(self):
        mod.apply(self.stage, self.live, self.previous, ["old.html"], lambda: True)
        self.assertEqual((self.live / "index.html").read_text(), "new")
        self.assertFalse((self.live / "old.html").exists())
        self.assertEqual((self.live / "host.txt").read_text(), "keep")
    def test_rollback(self):
        with self.assertRaises(ValueError):
            mod.apply(self.stage, self.live, self.previous, ["old.html"], lambda: False)
        self.assertEqual((self.live / "index.html").read_text(), "old")
        self.assertEqual((self.live / "old.html").read_text(), "old")
        self.assertFalse((self.live / "robots.txt").exists())
    def test_unapproved_delete(self):
        with self.assertRaises(ValueError):
            mod.apply(self.stage, self.live, self.previous, [], lambda: True)
        self.assertEqual((self.live / "index.html").read_text(), "old")
