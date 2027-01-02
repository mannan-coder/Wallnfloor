"""Reviewed activation entry point. Run under the gateway deployment lock."""
import pathlib
import importlib.util
import re
import subprocess
import sys
import uuid
import os
import json
import stat
import tempfile
import hashlib

spec = importlib.util.spec_from_file_location("journal", pathlib.Path(__file__).with_name("recovery-journal.py"))
journal = importlib.util.module_from_spec(spec)
spec.loader.exec_module(journal)

def reviewed_manifest(stage):
    stage = pathlib.Path(stage)
    match = re.fullmatch(r"release-([0-9a-f]{64})", stage.name)
    if not match:
        raise ValueError("Invalid staged release name")
    receipt = stage.parent / ("receipt-" + match[1] + ".json")
    info = receipt.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid() or info.st_mode & 0o077:
        raise ValueError("Unsafe release receipt")
    data = json.loads(receipt.read_text())
    manifest = journal.apply.planner.validator.validate(stage)
    if data != {"digest": match[1], "files": manifest}:
        raise ValueError("Staged release differs from upload receipt")
    return manifest

def install_baseline(stage, live):
    """Operator only: adopt an independently reviewed, byte-identical release."""
    stage, live = map(pathlib.Path, (stage, live))
    manifest = reviewed_manifest(stage)
    with journal.locked_control(live) as active:
        if active.exists() or active.is_symlink() or journal.read_manifest(active.parent, live) is not None:
            raise ValueError("Baseline already exists or journal requires review")
        for name, digest in manifest.items():
            if journal.apply.planner.digest(journal.apply.planner.safe_path(live, name)) != digest:
                raise ValueError("Baseline differs from live: " + name)
        journal.write_json(active.parent, "manifest.json", {"live": str(live.resolve()), "files": manifest})
    return manifest

def backup_live(live, backups):
    backups = pathlib.Path(backups)
    info = backups.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.geteuid() or info.st_mode & 0o077:
        raise ValueError("Backup directory must be private")
    fd, temp = tempfile.mkstemp(prefix=".backup-", dir=str(backups))
    os.close(fd)
    archive = backups / ("release-" + uuid.uuid4().hex + ".tar.gz")
    try:
        subprocess.check_call(["tar", "-czf", temp, "-C", str(live), "."])
        subprocess.check_call(["gzip", "-t", temp])
        h = hashlib.sha256()
        with open(temp, "rb") as stream:
            for chunk in iter(lambda: stream.read(1048576), b""):
                h.update(chunk)
            os.fsync(stream.fileno())
        os.rename(temp, str(archive))
        journal.write_json(backups, archive.name + ".sha256.json", {"sha256": h.hexdigest()})
        return archive
    finally:
        if os.path.exists(temp):
            os.unlink(temp)

def activate(stage, live, verify, backup=None):
    stage, live = map(pathlib.Path, (stage, live))
    expected = reviewed_manifest(stage)
    control = journal.control_path(live)
    previous = journal.read_manifest(control, live)
    if previous is None:
        raise ValueError("Verified baseline must be installed by operator")
    plan = journal.apply.planner.plan(stage, live, previous)
    if set(previous) - set(expected) or plan["conflicts"] or plan["unmanaged_collisions"]:
        raise ValueError("Manual review required for deletions or conflicts")
    if (set(expected) - set(previous)) & set(plan["unchanged"]):
        raise ValueError("Manual review required for unmanaged adoption")
    if backup is None:
        backup = lambda: backup_live(live, live.parent / "wallnfloor-backups")
    backup()
    for name in expected:
        (stage / name).chmod(0o644)
    old_umask = os.umask(0o022)
    try:
        result = journal.apply_transaction(stage, live, previous, [], verify,
            expected_manifest=expected)
        journal.finalize_transaction(live, uuid.uuid4().hex)
        return result
    finally:
        os.umask(old_umask)

def health():
    for path in ("/", "/robots.txt", "/sitemap.xml", "/ads.txt"):
        subprocess.check_call(["curl", "-fsSL", "--max-time", "30", "-o", "/dev/null",
            "https://www.wallnfloor.com" + path])
    return True

def main():
    if len(sys.argv) != 2:
        raise ValueError("Expected release digest")
    digest = sys.argv[1]
    if not re.fullmatch("[0-9a-f]{64}", digest):
        raise ValueError("Invalid digest")
    base = pathlib.Path.home() / "domains/wallnfloor.com"
    activate(base / "wallnfloor-release" / ("release-" + digest), base / "public_html", health)
    print("ACTIVATED " + digest)

if __name__ == "__main__":
    main()

