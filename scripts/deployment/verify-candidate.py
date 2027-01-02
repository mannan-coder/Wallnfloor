"""Verify the exact CI release bundle using the same receiver as Hostinger."""
import importlib.util
import pathlib
import re
import tempfile
import sys

spec = importlib.util.spec_from_file_location("receiver", pathlib.Path(__file__).with_name("receive-release.py"))
receiver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(receiver)

def verify_candidate(directory):
    directory = pathlib.Path(directory)
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError("Invalid candidate directory")
    if {p.name for p in directory.iterdir()} != {"SHA256.txt", "WallnFloor-production.zip"}:
        raise ValueError("Unexpected candidate contents")
    checksum = directory / "SHA256.txt"
    archive = directory / "WallnFloor-production.zip"
    if any(p.is_symlink() or not p.is_file() for p in (checksum, archive)):
        raise ValueError("Invalid candidate files")
    if checksum.stat().st_size > 128:
        raise ValueError("Invalid checksum sidecar")
    match = re.fullmatch(r"([0-9a-f]{64})  WallnFloor-production\.zip\n?", checksum.read_text())
    if not match:
        raise ValueError("Invalid checksum sidecar")
    digest = match.group(1)
    with tempfile.TemporaryDirectory() as tmp, archive.open("rb") as stream:
        receiver.receive(tmp, digest, stream)
    return digest

if __name__ == "__main__":
    print("Candidate verified: " + verify_candidate(sys.argv[1]))
