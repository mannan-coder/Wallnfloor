"""Reviewed activation entry point. Run under the gateway deployment lock."""
import pathlib
import importlib.util
import re
import subprocess
import sys
import uuid
import os

spec = importlib.util.spec_from_file_location("journal", pathlib.Path(__file__).with_name("recovery-journal.py"))
journal = importlib.util.module_from_spec(spec)
spec.loader.exec_module(journal)

def activate(stage, live, verify):
    stage, live = map(pathlib.Path, (stage, live))
    control = journal.control_path(live)
    previous = journal.read_manifest(control, live)
    if previous is None:
        raise ValueError("Verified baseline must be installed by operator")
    plan = journal.apply.planner.plan(stage, live, previous)
    if plan["delete_candidates"] or plan["conflicts"] or plan["unmanaged_collisions"]:
        raise ValueError("Manual review required for deletions or conflicts")
    # Staging is private; normalize file modes before copying to public root.
    for name in journal.apply.planner.validator.validate(stage):
        (stage / name).chmod(0o644)
    old_umask = os.umask(0o022)
    try:
        result = journal.apply_transaction(stage, live, previous, [], verify,
            approved_adoptions=set(plan["unchanged"]) - set(previous))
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
    digest = sys.argv[1]
    if not re.fullmatch("[0-9a-f]{64}", digest):
        raise ValueError("Invalid digest")
    base = pathlib.Path.home() / "domains/wallnfloor.com"
    activate(base / "wallnfloor-release" / ("release-" + digest), base / "public_html", health)
    print("ACTIVATED " + digest)

if __name__ == "__main__":
    main()
