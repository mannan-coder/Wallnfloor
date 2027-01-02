import hashlib
import importlib.util
import io
import pathlib
import tarfile
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("restore", pathlib.Path(__file__).resolve().parents[1] / "scripts/deployment/restore-preview.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

class RestoreTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        self.archive = self.root / "backup.tar.gz"
    def build(self, extra=None, link=False):
        with tarfile.open(str(self.archive), "w:gz") as t:
            item = tarfile.TarInfo("./index.html")
            item.size = 4
            t.addfile(item, io.BytesIO(b"home"))
            if extra:
                item = tarfile.TarInfo(extra)
                if link:
                    item.type = tarfile.SYMTYPE
                    item.linkname = "/etc/passwd"
                t.addfile(item)
        return hashlib.sha256(self.archive.read_bytes()).hexdigest()
    def test_restore(self):
        result = mod.restore_preview(self.archive, self.root, self.build())
        self.assertEqual((result / "index.html").read_bytes(), b"home")
    def test_checksum(self):
        self.build()
        with self.assertRaises(ValueError):
            mod.restore_preview(self.archive, self.root, "0"*64)
    def test_traversal(self):
        with self.assertRaises(ValueError):
            mod.restore_preview(self.archive, self.root, self.build("../escape"))
        self.assertEqual(list(self.root.glob("restore-*")), [])
    def test_link(self):
        with self.assertRaises(ValueError):
            mod.restore_preview(self.archive, self.root, self.build("alias", True))
