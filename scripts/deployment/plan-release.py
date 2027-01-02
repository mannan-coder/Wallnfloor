"""Read-only managed deployment plan. Unknown live files are never deletion candidates."""
import hashlib
import importlib.util
import json
import pathlib
import re
import sys

spec = importlib.util.spec_from_file_location("validator", pathlib.Path(__file__).with_name("validate-release.py"))
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)

def safe_path(root, name):
    if not isinstance(name, str) or any(p in ("", ".", "..") for p in name.split("/")) or "\\" in name or any(ord(c)<32 or ord(c)==127 for c in name):
        raise ValueError("Unsafe manifest path")
    path = root
    for part in name.split("/"):
        path = path / part
        if path.is_symlink():
            raise ValueError("Symlink in live path: " + name)
    return path

def digest(path):
    if not path.exists():
        return None
    if not path.is_file():
        raise ValueError("Not a regular file: " + str(path))
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()

def plan(stage, live, previous):
    live = pathlib.Path(live)
    if live.is_symlink() or not live.is_dir():
        raise ValueError("Invalid live root")
    current = validator.validate(stage)
    if not isinstance(previous, dict):
        raise ValueError("Invalid previous manifest")
    for name, value in previous.items():
        safe_path(live, name)
        if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{64}", value):
            raise ValueError("Invalid previous hash")
    result = dict(create=[], update=[], unchanged=[], delete_candidates=[], conflicts=[], unmanaged_collisions=[])
    for name in sorted(set(current) | set(previous)):
        actual = digest(safe_path(live, name))
        before = previous.get(name)
        after = current.get(name)
        if after is not None and actual == after:
            result["unchanged"].append(name)
        elif before is not None and actual != before:
            result["conflicts"].append(name)
        elif after is None:
            if actual is not None:
                result["delete_candidates"].append(name)
        elif actual is None:
            result["create"].append(name)
        elif before is None:
            result["unmanaged_collisions"].append(name)
        else:
            result["update"].append(name)
    return result

if __name__ == "__main__":
    previous = json.loads(pathlib.Path(sys.argv[3]).read_text()) if len(sys.argv)>3 else {}
    print(json.dumps(plan(sys.argv[1], sys.argv[2], previous), indent=2, sort_keys=True))
