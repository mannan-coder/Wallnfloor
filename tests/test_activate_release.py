import hashlib
import importlib.util
import io
import pathlib
import shutil
import tempfile
import unittest
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1] / "scripts/deployment"
def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / (name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

activation = load("activate-release")
receiver = load("receive-release")

class ActivationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = pathlib.Path(temp.name)
        self.live = self.root / "public_html"
        self.live.mkdir()
        self.staging = self.root / "staging"
        self.staging.mkdir(mode=0o700)
        self.backups = self.root / "wallnfloor-backups"
        self.backups.mkdir(mode=0o700)
        self.old = self.stage("old")
        for path in self.old.iterdir():
            shutil.copy2(path, self.live / path.name)
        self.new = self.stage("new")

    def stage(self, value, extra=False):
        data = io.BytesIO()
        with zipfile.ZipFile(data, "w") as z:
            for name in ("index.html", ".htaccess", "robots.txt", "sitemap.xml", "ads.txt"):
                z.writestr(name, value)
            if extra:
                z.writestr("extra.html", value)
        digest = hashlib.sha256(data.getvalue()).hexdigest()
        data.seek(0)
        receiver.receive(self.staging, digest, data)
        return self.staging / ("release-" + digest)

    def baseline(self):
        return activation.install_baseline(self.old, self.live)

    def test_activation_backup_and_promotion(self):
        self.baseline()
        (self.live / "unmanaged.txt").write_text("keep")
        result = activation.activate(self.new, self.live, lambda: True)
        self.assertEqual((self.live / "index.html").read_text(), "new")
        self.assertEqual((self.live / "unmanaged.txt").read_text(), "keep")
        self.assertEqual(result, activation.journal.read_manifest(activation.journal.control_path(self.live), self.live))
        self.assertEqual(len(list(self.backups.glob("*.tar.gz"))), 1)
        self.assertEqual((self.live / "index.html").stat().st_mode & 0o777, 0o644)

    def test_no_baseline(self):
        with self.assertRaisesRegex(ValueError, "baseline"):
            activation.activate(self.new, self.live, lambda: True)

    def test_baseline_drift(self):
        (self.live / "index.html").write_text("drift")
        with self.assertRaisesRegex(ValueError, "differs from live"):
            self.baseline()

    def test_stage_tampering(self):
        self.baseline()
        (self.new / "index.html").write_text("tampered")
        with self.assertRaisesRegex(ValueError, "upload receipt"):
            activation.activate(self.new, self.live, lambda: True)

    def test_backup_failure(self):
        self.baseline()
        def fail():
            raise OSError("backup failed")
        with self.assertRaisesRegex(OSError, "backup failed"):
            activation.activate(self.new, self.live, lambda: True, fail)
        self.assertEqual((self.live / "index.html").read_text(), "old")

    def test_health_failure(self):
        self.baseline()
        with self.assertRaisesRegex(ValueError, "Health check"):
            activation.activate(self.new, self.live, lambda: False)
        self.assertEqual((self.live / "index.html").read_text(), "old")

    def test_collision(self):
        self.baseline()
        extra = self.stage("third", extra=True)
        (self.live / "extra.html").write_text("unmanaged")
        with self.assertRaisesRegex(ValueError, "conflicts"):
            activation.activate(extra, self.live, lambda: True)

    def test_baseline_cannot_overwrite(self):
        self.baseline()
        with self.assertRaisesRegex(ValueError, "already exists"):
            self.baseline()
