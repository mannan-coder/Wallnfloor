"""Persistent offline recovery journal; caller must hold exclusive deployment lock."""
import json
import os
import pathlib
import tempfile
import importlib.util
import fcntl
import stat
from contextlib import contextmanager

spec = importlib.util.spec_from_file_location("apply", pathlib.Path(__file__).with_name("apply-release.py"))
apply = importlib.util.module_from_spec(spec)
spec.loader.exec_module(apply)

def sync_dir(path):
    fd = os.open(str(path), os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)

def write_state(root, state):
    fd, name = tempfile.mkstemp(dir=str(root))
    with os.fdopen(fd, "w") as out:
        json.dump(state, out, sort_keys=True)
        out.flush()
        os.fsync(out.fileno())
    os.replace(name, str(root / "journal.json"))
    sync_dir(root)

def prepare(stage, live, previous, journal, approved, approved_adoptions=()):
    stage, live, journal = map(pathlib.Path, (stage, live, journal))
    if journal.resolve() == live.resolve() or live.resolve() in journal.resolve().parents or stage.resolve() in journal.resolve().parents:
        raise ValueError("Journal must be outside release and live roots")
    manifest = apply.planner.validator.validate(stage)
    plan = apply.planner.plan(stage, live, previous)
    if manifest != apply.planner.validator.validate(stage):
        raise ValueError("Stage changed during planning")
    if set(approved_adoptions) != set(plan["unchanged"]) - set(previous):
        raise ValueError("Adoption approval mismatch")
    if plan["conflicts"] or plan["unmanaged_collisions"] or set(approved) != set(plan["delete_candidates"]):
        raise ValueError("Unapproved plan")
    journal.mkdir(mode=0o700)
    sync_dir(journal.parent)
    records = {}
    for name in plan["create"] + plan["update"] + plan["delete_candidates"]:
        src = apply.planner.safe_path(live, name)
        before = apply.planner.digest(src)
        if before is not None:
            dst = journal / "files" / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            apply.replace_file(src, dst)
            with dst.open("rb") as f:
                os.fsync(f.fileno())
            if apply.planner.digest(dst) != before:
                raise ValueError("Prepared copy mismatch")
            for parent in dst.parents:
                sync_dir(parent)
                if parent == journal:
                    break
        records[name] = before
    write_state(journal, {"status":"prepared", "live":str(live.resolve()), "before":records, "after":manifest})
    return plan, manifest

def recover(live, journal):
    live, journal = map(pathlib.Path, (live, journal))
    state = json.loads((journal / "journal.json").read_text())
    if state["live"] != str(live.resolve()) or state["status"] not in ("prepared", "recovering"):
        raise ValueError("Recovery state mismatch")
    for name, digest in state["before"].items():
        apply.planner.safe_path(live, name)
        if digest is not None and apply.planner.digest(apply.planner.safe_path(journal / "files", name)) != digest:
            raise ValueError("Recovery copy mismatch")
    write_state(journal, dict(state, status="recovering"))
    for name, digest in state["before"].items():
        dst = apply.planner.safe_path(live, name)
        if digest is None:
            if dst.exists():
                dst.unlink()
        else:
            apply.replace_file(journal / "files" / name, dst)
            with dst.open("rb") as f:
                os.fsync(f.fileno())
        if dst.parent.exists():
            sync_ancestry(dst.parent.resolve(), live.resolve())
    for name, digest in state["before"].items():
        if apply.planner.digest(apply.planner.safe_path(live, name)) != digest:
            raise ValueError("Recovery verification failed")
    write_state(journal, dict(state, status="recovered"))


def control_path(live):
    live = pathlib.Path(live)
    if live.is_symlink() or not live.is_dir():
        raise ValueError("Invalid live root")
    live = live.resolve()
    return live.parent / ("." + live.name + ".deploy-control")

@contextmanager
def locked_control(live):
    control = control_path(live)
    control.mkdir(mode=0o700, exist_ok=True)
    info = control.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.geteuid() or info.st_mode & 0o077:
        raise ValueError("Control directory must be private and owned by caller")
    sync_dir(control.parent)
    fd = os.open(str(control / "lock"), os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid() or info.st_mode & 0o077 or info.st_nlink != 1:
            raise ValueError("Invalid deployment lock")
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield control / "active"
    finally:
        os.close(fd)

def sync_ancestry(path, live):
    while True:
        sync_dir(path)
        if path == live:
            break
        path = path.parent

def apply_transaction(stage, live, previous, approved_deletions, verify, approved_adoptions=()):
    """Durable offline apply; one active journal per destination. No remote entry point."""
    stage, live = map(pathlib.Path, (stage, live))
    if stage.is_symlink() or live.is_symlink():
        raise ValueError("Invalid root")
    stage, live = stage.resolve(), live.resolve()
    if stage == live or stage in live.parents or live in stage.parents:
        raise ValueError("Overlapping roots")
    control = control_path(live)
    if stage == control or stage in control.parents or control in stage.parents:
        raise ValueError("Stage overlaps control directory")
    with locked_control(live) as journal:
        if journal.exists() or journal.is_symlink():
            raise ValueError("Existing journal requires recovery or reviewed archival")
        plan, manifest = prepare(stage, live, previous, journal, approved_deletions, approved_adoptions)
        try:
            if apply.planner.validator.validate(stage) != manifest:
                raise ValueError("Stage changed after prepare")
            for name in plan["create"] + plan["update"] + plan["delete_candidates"]:
                dst = apply.planner.safe_path(live, name)
                if name in plan["delete_candidates"]:
                    dst.unlink()
                else:
                    apply.replace_file(stage / name, dst)
                    with dst.open("rb") as f:
                        os.fsync(f.fileno())
                sync_ancestry(dst.parent, live)
            for name, digest in manifest.items():
                if apply.planner.digest(apply.planner.safe_path(live, name)) != digest:
                    raise ValueError("Post-apply hash mismatch")
            for name in plan["delete_candidates"]:
                if apply.planner.safe_path(live, name).exists():
                    raise ValueError("Post-apply deletion mismatch")
            if not verify():
                raise ValueError("Health check failed")
        except BaseException:
            recover(live, journal)
            raise
        # If persisting success fails, leave the journal for operator inspection.
        # Never silently roll back a potentially committed transaction.
        state = json.loads((journal / "journal.json").read_text())
        write_state(journal, dict(state, status="committed"))
    return manifest

def recover_transaction(live):
    """Recover a prepared/recovering transaction under the same exclusive lock."""
    live = pathlib.Path(live)
    with locked_control(live) as journal:
        recover(live.resolve(), journal)
