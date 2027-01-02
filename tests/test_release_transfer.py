import hashlib
import importlib.util
import io
import pathlib
import tempfile
import unittest
import zipfile

spec = importlib.util.spec_from_file_location("receiver", pathlib.Path(__file__).resolve().parents[1] / "scripts/deployment/receive-release.py")
receiver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(receiver)

class TransferTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = pathlib.Path(tmp.name)
    def archive(self, extra=None):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w") as z:
            for name in ("index.html", ".htaccess", "robots.txt", "sitemap.xml", "ads.txt"):
                z.writestr(name, "fixture")
            if extra:
                z.writestr(extra, "extra")
        return stream.getvalue()
    def stage(self, data, digest=None):
        digest = digest or hashlib.sha256(data).hexdigest()
        receiver.receive(self.base, digest, io.BytesIO(data))
        return self.base / ("release-" + digest)
    def test_valid(self):
        self.assertTrue((self.stage(self.archive()) / "index.html").is_file())
    def test_checksum(self):
        with self.assertRaises(ValueError):
            self.stage(self.archive(), "0"*64)
        self.assertEqual(list(self.base.iterdir()), [])
    def test_traversal(self):
        with self.assertRaises(ValueError):
            self.stage(self.archive("../escape.html"))
        self.assertEqual(list(self.base.iterdir()), [])
    def test_absolute(self):
        with self.assertRaises(ValueError):
            self.stage(self.archive("/escape.html"))
    def test_internal(self):
        with self.assertRaises(ValueError):
            self.stage(self.archive("AGENTS.md"))
    def test_duplicate_stage(self):
        data = self.archive()
        self.stage(data)
        with self.assertRaises(ValueError):
            self.stage(data)
    def test_bad_digest(self):
        with self.assertRaises(ValueError):
            self.stage(self.archive(), "../bad")
