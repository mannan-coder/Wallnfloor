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


    def test_transaction_commits_and_blocks_recovery(self):
        manifest = mod.apply_transaction(self.stage, self.live, self.previous, [], lambda: True)
        self.assertEqual(manifest["index.html"], hashlib.sha256(b"new").hexdigest())
        journal = mod.control_path(self.live) / "active"
        self.assertEqual(mod.json.loads((journal/"journal.json").read_text())["status"], "committed")
        with self.assertRaises(ValueError):
            mod.recover_transaction(self.live)
        with self.assertRaises(ValueError):
            mod.apply_transaction(self.stage, self.live, manifest, [], lambda: True)

    def test_health_failure_recovers(self):
        with self.assertRaisesRegex(ValueError, "Health check"):
            mod.apply_transaction(self.stage, self.live, self.previous, [], lambda: False)
        self.assertEqual((self.live/"index.html").read_text(), "old")
        self.assertFalse((self.live/"robots.txt").exists())
        journal = mod.control_path(self.live) / "active"
        self.assertEqual(mod.json.loads((journal/"journal.json").read_text())["status"], "recovered")

    def test_concurrent_lock_blocks(self):
        with mod.locked_control(self.live):
            with self.assertRaises(BlockingIOError):
                mod.apply_transaction(self.stage, self.live, self.previous, [], lambda: True)
        self.assertEqual((self.live/"index.html").read_text(), "old")

    def test_matching_unmanaged_requires_adoption(self):
        (self.live/"robots.txt").write_text("new")
        with self.assertRaisesRegex(ValueError, "Adoption"):
            mod.apply_transaction(self.stage, self.live, self.previous, [], lambda: True)
        mod.apply_transaction(self.stage, self.live, self.previous, [], lambda: True, ["robots.txt"])
        self.assertEqual((self.live/"robots.txt").read_text(), "new")

    def test_interrupted_transaction_recovery(self):
        with mod.locked_control(self.live) as journal:
            mod.prepare(self.stage, self.live, self.previous, journal, [])
            (self.live/"index.html").write_text("new")
        mod.recover_transaction(self.live)
        self.assertEqual((self.live/"index.html").read_text(), "old")

    def test_process_exit_before_commit(self):
        import os
        pid = os.fork()
        if pid == 0:
            try:
                mod.apply_transaction(self.stage, self.live, self.previous, [], lambda: os._exit(23))
            finally:
                os._exit(99)
        _, status = os.waitpid(pid, 0)
        self.assertEqual(os.WEXITSTATUS(status), 23)
        self.assertEqual((self.live/"index.html").read_text(), "new")
        mod.recover_transaction(self.live)
        self.assertEqual((self.live/"index.html").read_text(), "old")
        self.assertFalse((self.live/"robots.txt").exists())

    def test_finalize_commit_then_next_release(self):
        manifest = mod.apply_transaction(self.stage, self.live, self.previous, [], lambda: True)
        self.assertEqual(mod.finalize_transaction(self.live, "first"), "committed")
        control = mod.control_path(self.live)
        self.assertTrue((control/"archive-first/journal.json").is_file())
        self.assertEqual(mod.read_manifest(control, self.live), manifest)
        (self.stage/"index.html").write_text("next")
        with self.assertRaisesRegex(ValueError, "promoted manifest"):
            mod.apply_transaction(self.stage, self.live, self.previous, [], lambda: True)
        self.assertEqual((self.live/"index.html").read_text(), "new")
        mod.apply_transaction(self.stage, self.live, manifest, [], lambda: True)

    def test_finalize_refuses_drift(self):
        mod.apply_transaction(self.stage, self.live, self.previous, [], lambda: True)
        (self.live/"index.html").write_text("drift")
        with self.assertRaisesRegex(ValueError, "verification mismatch"):
            mod.finalize_transaction(self.live, "drift")
        self.assertFalse((mod.control_path(self.live)/"manifest.json").exists())

    def test_finalize_refuses_prepared(self):
        with mod.locked_control(self.live) as journal:
            mod.prepare(self.stage, self.live, self.previous, journal, [])
        with self.assertRaisesRegex(ValueError, "cannot be archived"):
            mod.finalize_transaction(self.live, "prepared", approve_incomplete=True)
        mod.recover_transaction(self.live)
        self.assertEqual(mod.finalize_transaction(self.live, "recovered"), "recovered")
        self.assertFalse((mod.control_path(self.live)/"manifest.json").exists())

    def test_incomplete_prepare_requires_approval(self):
        with mod.locked_control(self.live) as journal:
            journal.mkdir(mode=0o700)
        with self.assertRaisesRegex(ValueError, "explicit approval"):
            mod.finalize_transaction(self.live, "partial")
        self.assertEqual(mod.finalize_transaction(self.live, "partial", approve_incomplete=True), "incomplete-prepare")

    def test_retry_manifest_promotion(self):
        manifest = mod.apply_transaction(self.stage, self.live, self.previous, [], lambda: True)
        control = mod.control_path(self.live)
        mod.write_json(control, "manifest.json", {"live":str(self.live), "files":manifest})
        self.assertEqual(mod.finalize_transaction(self.live, "retry"), "committed")
        with self.assertRaisesRegex(ValueError, "already exists"):
            mod.finalize_transaction(self.live, "retry")
