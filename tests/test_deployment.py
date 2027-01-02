import importlib.util
import pathlib
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("release_validator", pathlib.Path(__file__).resolve().parents[1] / "scripts/deployment/validate-release.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name)
        for name in ("index.html", ".htaccess", "robots.txt", "sitemap.xml", "ads.txt"):
            (self.root / name).write_text("fixture")
    def test_manifest(self):
        self.assertEqual(len(mod.validate(self.root)), 5)
    def test_missing(self):
        (self.root / "index.html").unlink()
        with self.assertRaises(ValueError):
            mod.validate(self.root)
    def test_internal_document(self):
        (self.root / "AGENTS.md").write_text("internal")
        with self.assertRaises(ValueError):
            mod.validate(self.root)
    def test_unexpected_php(self):
        (self.root / "shell.php").write_text("fixture")
        with self.assertRaises(ValueError):
            mod.validate(self.root)
    def test_symlink(self):
        (self.root / "alias.html").symlink_to(self.root / "index.html")
        with self.assertRaises(ValueError):
            mod.validate(self.root)
    def test_allowed_public_endpoint(self):
        (self.root / "mcp.php").write_text("fixture")
        self.assertIn("mcp.php", mod.validate(self.root))
    def test_hidden_asset(self):
        (self.root / "assets").mkdir()
        (self.root / "assets/.secret.txt").write_text("fixture")
        with self.assertRaises(ValueError):
            mod.validate(self.root)
    def test_nested_asset(self):
        (self.root / "assets").mkdir()
        (self.root / "assets/photo.webp").write_bytes(b"fixture")
        self.assertIn("assets/photo.webp", mod.validate(self.root))

if __name__ == "__main__":
    unittest.main()
