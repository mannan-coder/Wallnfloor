"""Offline transaction prototype. Not exposed through SSH or a live CLI."""
import importlib.util
import pathlib
import os
import shutil
import tempfile

spec = importlib.util.spec_from_file_location("planner", pathlib.Path(__file__).with_name("plan-release.py"))
planner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(planner)

def replace_file(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".deploy-", dir=str(dst.parent))
    os.close(fd)
    try:
        shutil.copy2(str(src), name)
        os.replace(name, str(dst))
    finally:
        if os.path.exists(name):
            os.unlink(name)

def apply(stage, live, previous, approved_deletions, verify):
    stage, live = pathlib.Path(stage), pathlib.Path(live)
    if stage.resolve() == live.resolve() or live.resolve() in stage.resolve().parents or stage.resolve() in live.resolve().parents:
        raise ValueError("Overlapping roots")
    plan = planner.plan(stage, live, previous)
    if plan["conflicts"] or plan["unmanaged_collisions"]:
        raise ValueError("Unresolved conflicts")
    if set(approved_deletions) != set(plan["delete_candidates"]):
        raise ValueError("Deletion approval mismatch")
    manifest = planner.validator.validate(stage)
    changes = plan["create"] + plan["update"] + plan["delete_candidates"]
    # Caller must provide exclusive access and a durable verified backup.
    with tempfile.TemporaryDirectory(prefix="transaction-", dir=str(live.parent)) as tmp:
        backup = pathlib.Path(tmp)
        for name in plan["update"] + plan["delete_candidates"]:
            dst = backup / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(str(planner.safe_path(live, name)), str(dst))
        touched = []
        try:
            for name in changes:
                dst = planner.safe_path(live, name)
                touched.append(name)
                if name in plan["delete_candidates"]:
                    dst.unlink()
                else:
                    replace_file(stage / name, dst)
            for name, digest in manifest.items():
                if planner.digest(planner.safe_path(live, name)) != digest:
                    raise ValueError("Post-apply hash mismatch")
            if not verify():
                raise ValueError("Health check failed")
        except BaseException:
            for name in reversed(touched):
                dst = planner.safe_path(live, name)
                if (backup / name).is_file():
                    replace_file(backup / name, dst)
                elif dst.exists():
                    dst.unlink()
            raise
    return manifest
