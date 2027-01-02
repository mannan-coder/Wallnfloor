import importlib.util
import pathlib
import tempfile
import unittest
import hashlib
spec = importlib.util.spec_from_file_location("journal", pathlib.Path(__file__).resolve().parents[1] / "scripts/deployment/recovery-journal.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
class JournalTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = pathlib.Path(tmp.name)
        self.stage, self.live, self.journal = root/"stage", root/"live", root/"journal"
        self.stage.mkdir()
        self.live.mkdir()
        for name in ("index.html", ".htaccess", "robots.txt", "sitemap.xml", "ads.txt"):
            (self.stage/name).write_text("new")
        (self.live/"index.html").write_text("old")
        self.previous = {"index.html":hashlib.sha256(b"old").hexdigest()}
    def test_interrupted_recovery(self):
        mod.prepare(self.stage,self.live,self.previous,self.journal,[])
        (self.live/"index.html").write_text("new")
        (self.live/"robots.txt").write_text("new")
        mod.recover(self.live,self.journal)
        self.assertEqual((self.live/"index.html").read_text(),"old")
        self.assertFalse((self.live/"robots.txt").exists())
    def test_corrupt_backup(self):
        mod.prepare(self.stage,self.live,self.previous,self.journal,[])
        (self.journal/"files/index.html").write_text("bad")
        with self.assertRaises(ValueError):
            mod.recover(self.live,self.journal)
    def test_existing_journal_blocks(self):
        mod.prepare(self.stage,self.live,self.previous,self.journal,[])
        with self.assertRaises(FileExistsError):
            mod.prepare(self.stage,self.live,self.previous,self.journal,[])
