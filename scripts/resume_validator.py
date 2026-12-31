#!/usr/bin/env python3
"""Fail-closed repository resume checkpoint. Standard library only."""
import argparse
import json
import re
import subprocess
from pathlib import Path

STATE = Path("docs/RESUME-STATE.json")
DOCS = ["AGENTS.md", "docs/PROJECT-STATUS.md", "docs/RESUME-LEDGER.md",
        "docs/SEO-ADSENSE-TRACKER.md", "docs/PROGRESS.md", "docs/HANDOVER.md",
        "docs/CHANGELOG.md"]
CONTROL = set(DOCS + [str(STATE)])
def git(*args):
    return subprocess.check_output(["git", *args]).decode("utf-8", "surrogateescape")
def inventory():
    result = {}
    for row in git("ls-files", "--stage", "-z").split("\0"):
        if not row:
            continue
        meta, path = row.split("\t", 1)
        mode, sha, stage = meta.split()
        if stage != "0":
            raise ValueError("Unmerged path: " + path)
        if path not in CONTROL:
            result[path] = mode + ":" + sha
    return result
def delta(old, new):
    return {"added": sorted(new.keys() - old.keys()),
            "deleted": sorted(old.keys() - new.keys()),
            "modified": sorted(p for p in old.keys() & new.keys() if old[p] != new[p])}
def block(s):
    return ("<!-- RESUME-SYNC START -->\n"
            + "Batch: " + s["batch_id"] + "\n\n"
            + "Active task: " + s["active_task"] + "\n\n"
            + "Next action: " + s["next_action"] + "\n\n"
            + "State: " + s["status"] + "\n\n"
            + "Heading audit: " + str(s["progress"]["heading_checked"]) + "/" + str(s["progress"]["sitemap_pages"])
            + "; fixes: " + str(s["progress"]["heading_fixes"]) + "\n\n"
            + "Image fixes (reported): " + str(s["progress"]["image_fixes_reported"]) + "\n"
            + "<!-- RESUME-SYNC END -->")
# Only the canonical block may declare current task or next action.
SYNC_PATTERN = r"<!-- RESUME-SYNC START -->[\s\S]*?<!-- RESUME-SYNC END -->"
CURRENT_LABEL = re.compile(r"^\s*(?:[-*]\s+)?(?:\*\*)?(?:current task|active task|next action|current priority|next task)(?:\*\*)?\s*:", re.I | re.M)
def summary_errors(path, content, s):
    errors = []
    if len(re.findall(SYNC_PATTERN, content)) != 1 or content.count(block(s)) != 1:
        errors.append("Tracker mismatch: " + path)
    outside = re.sub(SYNC_PATTERN, "", content)
    if CURRENT_LABEL.search(outside):
        errors.append("Conflicting current-status declaration: " + path)
    if path in ("docs/PROJECT-STATUS.md", "docs/RESUME-LEDGER.md"):
        first_section = re.search(r"^## ", content, re.M)
        if first_section and content.find(block(s)) > first_section.start():
            errors.append("Canonical summary must precede first section: " + path)
    return errors

def check(s, current, documents, head):
    errors = []
    if s.get("schema_version") != 1 or s.get("status") != "READY":
        errors.append("Checkpoint is not READY or schema unsupported")
    for k in ("batch_id", "active_task", "next_action", "evidence"):
        if not isinstance(s.get(k), str) or not s[k].strip():
            errors.append("Missing " + k)
    if not s.get("workstreams") or any(not v for v in s["workstreams"].values()):
        errors.append("Missing workstream state")
    p = s["progress"]
    if not 0 <= p["heading_checked"] <= p["sitemap_pages"] or p["heading_fixes"] < 0:
        errors.append("Invalid progress counts")
    if len(set(s["heading_audited_paths"])) != p["heading_checked"]:
        errors.append("Heading path count mismatch")
    if any(path not in current for path in s["heading_audited_paths"]):
        errors.append("Audited path deleted without reconciliation")
    changes = delta(s["inventory"], current)
    if any(changes.values()):
        errors.append("Stale inventory: " + json.dumps(changes))
    for path in DOCS:
        errors.extend(summary_errors(path, documents.get(path, ""), s))
    if subprocess.run(["git", "merge-base", "--is-ancestor", s["base_commit"], head],
                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
        errors.append("Checkpoint base is not an ancestor of HEAD")
    return errors
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--changes", action="store_true", help="Show staged additions/modifications/deletions since checkpoint")
    args = parser.parse_args()
    s = json.loads(STATE.read_text(encoding="utf-8"))
    current = inventory()
    if args.changes:
        print(json.dumps(delta(s["inventory"], current), indent=2))
        return 0
    if git("diff", "--name-only") or git("ls-files", "--others", "--exclude-standard"):
        print("Unstaged or untracked files: stage/reconcile before validation")
        return 1
    documents = {p: Path(p).read_text(encoding="utf-8") for p in DOCS}
    head = git("rev-parse", "HEAD").strip()
    errors = check(s, current, documents, head)
    # Detect changes to tracker prose outside the canonical summary as well.
    for path in DOCS:
        if git("hash-object", path).strip() != s["tracker_blobs"].get(path):
            errors.append("Unreconciled tracker edit: " + path)
    if errors:
        print("\n".join(errors))
        return 1
    print("READY", head, s["active_task"], s["next_action"])
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
