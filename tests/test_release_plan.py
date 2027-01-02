import hashlib
import importlib.util
import pathlib
import tempfile
import unittest
spec = importlib.util.spec_from_file_location("planner", pathlib.Path(__file__).resolve().parents[1] / "scripts/deployment/plan-release.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
class PlanTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = pathlib.Path(tmp.name)
        self.stage = root / "stage"
        self.live = root / "live"
        self.stage.mkdir()
        self.live.mkdir()
        for name in ("index.html", ".htaccess", "robots.txt", "sitemap.xml", "ads.txt"):
            (self.stage / name).write_text("new")
    def test_first_release(self):
        (self.live / "host.txt").write_text("host")
        p = mod.plan(self.stage, self.live, {})
        self.assertEqual(len(p["create"]), 5)
        self.assertEqual(p["delete_candidates"], [])
    def test_managed_delete(self):
        (self.live / "old.html").write_text("old")
        p = mod.plan(self.stage, self.live, {"old.html": hashlib.sha256(b"old").hexdigest()})
        self.assertEqual(p["delete_candidates"], ["old.html"])
    def test_drift(self):
        (self.live / "old.html").write_text("changed")
        p = mod.plan(self.stage, self.live, {"old.html": hashlib.sha256(b"old").hexdigest()})
        self.assertEqual(p["conflicts"], ["old.html"])
    def test_unmanaged_collision(self):
        (self.live / "index.html").write_text("old")
        self.assertEqual(mod.plan(self.stage, self.live, {})["unmanaged_collisions"], ["index.html"])
    def test_traversal(self):
        with self.assertRaises(ValueError):
            mod.plan(self.stage, self.live, {"../bad": "0"*64})
    def test_symlink(self):
        (self.live / "index.html").symlink_to(self.stage / "index.html")
        with self.assertRaises(ValueError):
            mod.plan(self.stage, self.live, {})
