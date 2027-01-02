"""Persistent offline recovery journal; caller must hold exclusive deployment lock."""
import json
import os
import pathlib
import tempfile
import importlib.util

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

def prepare(stage, live, previous, journal, approved):
    stage, live, journal = map(pathlib.Path, (stage, live, journal))
    if journal.resolve() == live.resolve() or live.resolve() in journal.resolve().parents or stage.resolve() in journal.resolve().parents:
        raise ValueError("Journal must be outside release and live roots")
    plan = apply.planner.plan(stage, live, previous)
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
            for parent in dst.parents:
                sync_dir(parent)
                if parent == journal:
                    break
        records[name] = before
    write_state(journal, {"status":"prepared", "live":str(live.resolve()), "before":records})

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
            sync_dir(dst.parent)
    for name, digest in state["before"].items():
        if apply.planner.digest(apply.planner.safe_path(live, name)) != digest:
            raise ValueError("Recovery verification failed")
    write_state(journal, dict(state, status="recovered"))
