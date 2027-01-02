"""Operator-only entry point; never exposed by the forced-command SSH gateway."""
import fcntl
import importlib.util
import os
import pathlib
import re
import sys

spec = importlib.util.spec_from_file_location("activation", pathlib.Path(__file__).with_name("activate-release.py"))
activation = importlib.util.module_from_spec(spec)
spec.loader.exec_module(activation)

if __name__ == "__main__":
    if len(sys.argv) != 2 or not re.fullmatch(r"[0-9a-f]{64}", sys.argv[1]):
        raise SystemExit("Usage: install-baseline.py REVIEWED_LIVE_RELEASE_SHA256")
    os.umask(0o077)
    home = pathlib.Path.home()
    base = home / "domains/wallnfloor.com"
    with (home / ".wallnfloor-deploy/deploy.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        manifest = activation.install_baseline(base / "wallnfloor-release" / ("release-" + sys.argv[1]), base / "public_html")
    print("BASELINE VERIFIED", len(manifest), "files")
