#!/usr/bin/env python3
"""Generate synchronized checkpoint from explicitly reviewed staged changes."""
import argparse
import json
import re
from pathlib import Path
from resume_validator import STATE, DOCS, git, inventory, delta, block, check

def generate(review):
    old = json.loads(STATE.read_text(encoding="utf-8"))
    current = inventory()
    changes = delta(old["inventory"], current)
    if review["changes"] != changes:
        raise ValueError("Review does not match actual staged changes")
    if not review.get("evidence", "").strip():
        raise ValueError("Evidence required")
    if git("diff", "--name-only") or git("ls-files", "--others", "--exclude-standard"):
        raise ValueError("Stage all changes first")
    affected = set(changes["added"] + changes["modified"] + changes["deleted"])
    if set(review["path_reviews"]) != affected or any(not v.strip() for v in review["path_reviews"].values()):
        raise ValueError("Every changed path requires reconciliation evidence")
    s = dict(old)
    for k in ("batch_id", "active_task", "next_action", "evidence", "progress", "heading_audited_paths", "workstreams"):
        s[k] = review[k]
    if not set(old["workstreams"]).issubset(s["workstreams"]):
        raise ValueError("Existing workstreams cannot disappear")
    s.update(status="READY", base_commit=git("rev-parse", "HEAD").strip(), inventory=current,
             last_changes=changes, path_reviews=review["path_reviews"])
    documents = {}
    for p in DOCS:
        c = Path(p).read_text(encoding="utf-8")
        pattern = r"<!-- RESUME-SYNC START -->[\s\S]*?<!-- RESUME-SYNC END -->"
        if len(re.findall(pattern, c)) != 1:
            raise ValueError("Missing or duplicate sync block: " + p)
        documents[p] = re.sub(pattern, lambda _: block(s), c)
    errors = check(s, current, documents, s["base_commit"])
    if errors:
        raise ValueError("; ".join(errors))
    for p, c in documents.items():
        Path(p).write_text(c, encoding="utf-8")
    git("add", "--", *DOCS)
    s["tracker_blobs"] = {p:git("hash-object", p).strip() for p in DOCS}
    STATE.write_text(json.dumps(s, indent=2, sort_keys=True)+"\n", encoding="utf-8")
    git("add", "--", str(STATE))
    return s

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--review", required=True, help="Reviewed batch JSON outside repository")
    args = parser.parse_args()
    s = generate(json.loads(Path(args.review).read_text(encoding="utf-8")))
    print("Generated", s["batch_id"], s["base_commit"])
if __name__ == "__main__":
    main()
