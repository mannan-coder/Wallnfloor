import hashlib
import importlib.util
import pathlib
import tempfile
import unittest
import zipfile

spec = importlib.util.spec_from_file_location("candidate", pathlib.Path(__file__).resolve().parents[1] / "scripts/deployment/verify-candidate.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

class CandidateTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        self.archive = self.root / "WallnFloor-production.zip"
        with zipfile.ZipFile(str(self.archive), "w") as z:
            for name in ("index.html", "robots.txt", "ads.txt", "sitemap.xml", ".htaccess"):
                z.writestr(name, "test")
        self.digest = hashlib.sha256(self.archive.read_bytes()).hexdigest()
        self.sidecar = self.root / "SHA256.txt"
        self.sidecar.write_text(self.digest + "  WallnFloor-production.zip\n")

    def test_verified(self):
        self.assertEqual(mod.verify_candidate(self.root), self.digest)

    def test_wrong_checksum(self):
        self.sidecar.write_text("0"*64 + "  WallnFloor-production.zip\n")
        with self.assertRaises(ValueError):
            mod.verify_candidate(self.root)

    def test_extra_file(self):
        (self.root/"extra.txt").write_text("not permitted")
        with self.assertRaises(ValueError):
            mod.verify_candidate(self.root)

    def test_traversal_rejected_even_with_matching_checksum(self):
        with zipfile.ZipFile(str(self.archive), "a") as z:
            z.writestr("../escape.html", "bad")
        self.sidecar.write_text(hashlib.sha256(self.archive.read_bytes()).hexdigest()+"  WallnFloor-production.zip\n")
        with self.assertRaises(ValueError):
            mod.verify_candidate(self.root)
