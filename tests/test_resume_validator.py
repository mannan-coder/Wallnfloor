import sys
import unittest
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from resume_validator import delta, check, block, DOCS

class ResumeTests(unittest.TestCase):
    def setUp(self):
        self.s = {"schema_version":1,"status":"READY","batch_id":"test",
                  "active_task":"S03","next_action":"next","evidence":"test",
                  "workstreams":{"S03":"pending"},"progress":{"heading_checked":1,"sitemap_pages":2,"heading_fixes":1,"image_fixes_reported":0},
                  "heading_audited_paths":["a"],"inventory":{"a":"100644:x"},"base_commit":"base"}
        self.docs = {p:block(self.s) for p in DOCS}
    @patch("resume_validator.subprocess.run")
    def test_ready(self, run):
        run.return_value.returncode = 0
        self.assertEqual(check(self.s, self.s["inventory"], self.docs, "head"), [])
    @patch("resume_validator.subprocess.run")
    def test_stale_and_mismatch(self, run):
        run.return_value.returncode = 0
        self.docs[DOCS[0]] = ""
        errors = check(self.s, {"b":"100644:y"}, self.docs, "head")
        self.assertTrue(any("Stale inventory" in e for e in errors))
        self.assertTrue(any("Tracker mismatch" in e for e in errors))
        self.assertTrue(any("deleted" in e for e in errors))
    @patch("resume_validator.subprocess.run")
    def test_conflicting_upper_summary(self, run):
        run.return_value.returncode = 0
        for path in ("docs/PROJECT-STATUS.md", "docs/RESUME-LEDGER.md"):
            with self.subTest(path=path):
                docs = dict(self.docs)
                docs[path] = "Current task: stale heading audit\n" + docs[path]
                self.assertTrue(any("Conflicting current-status" in e for e in check(self.s, self.s["inventory"], docs, "head")))
                docs[path] = "## Historical section\n" + self.docs[path]
                self.assertTrue(any("precede first section" in e for e in check(self.s, self.s["inventory"], docs, "head")))
                docs[path] = self.docs[path] + "\n<!-- RESUME-SYNC START -->\nstale\n<!-- RESUME-SYNC END -->"
                self.assertTrue(any("Tracker mismatch" in e for e in check(self.s, self.s["inventory"], docs, "head")))
    def test_delta(self):
        self.assertEqual(delta({"a":"1","b":"2"},{"b":"3","c":"4"}),
                         {"added":["c"],"deleted":["a"],"modified":["b"]})
    @patch("resume_validator.subprocess.run")
    def test_incomplete(self, run):
        run.return_value.returncode = 1
        self.s["status"] = "IN_PROGRESS"
        errors = check(self.s, self.s["inventory"], self.docs, "head")
        self.assertTrue(any("not READY" in e for e in errors))
        self.assertTrue(any("ancestor" in e for e in errors))
