"""Receive a bounded ZIP on stdin, validate and stage outside the document root."""
import hashlib
import json
import os
import pathlib
import re
import shutil
import stat
import sys
import tempfile
import zipfile
import importlib.util

spec = importlib.util.spec_from_file_location("validator", pathlib.Path(__file__).with_name("validate-release.py"))
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)
LIMIT = 512 * 1024 * 1024

def receive(base, digest, stream):
    if not re.fullmatch("[0-9a-f]{64}", digest):
        raise ValueError("Invalid digest")
    base = pathlib.Path(base)
    if not base.is_dir() or base.is_symlink():
        raise ValueError("Invalid staging root")
    with tempfile.TemporaryDirectory(prefix=".incoming-", dir=str(base)) as tmp:
        tmp = pathlib.Path(tmp)
        archive = tmp / "release.zip"
        h = hashlib.sha256()
        total = 0
        with archive.open("wb") as out:
            while True:
                chunk = stream.read(1048576)
                if not chunk:
                    break
                total += len(chunk)
                if total > LIMIT:
                    raise ValueError("Upload too large")
                h.update(chunk)
                out.write(chunk)
        if h.hexdigest() != digest:
            raise ValueError("Checksum mismatch")
        public = tmp / "public"
        public.mkdir()
        with zipfile.ZipFile(str(archive)) as z:
            entries = z.infolist()
            if len(entries) > 20000 or sum(i.file_size for i in entries) > LIMIT:
                raise ValueError("Archive limits exceeded")
            seen = set()
            for i in entries:
                name = i.filename
                parts = name.split("/")
                mode = (i.external_attr >> 16) & 0xffff
                if any(p in ("", ".", "..") for p in parts) or "\\" in name or any(ord(c)<32 or ord(c)==127 for c in name) or name in seen or i.is_dir() or stat.S_IFMT(mode) not in (0, stat.S_IFREG):
                    raise ValueError("Unsafe archive entry")
                seen.add(name)
                dest = public.joinpath(*parts)
                dest.parent.mkdir(parents=True, exist_ok=True)
                with z.open(i) as src, dest.open("xb") as dst:
                    shutil.copyfileobj(src, dst, 1048576)
        manifest = validator.validate(public)
        target = base / ("release-" + digest)
        if target.exists() or target.is_symlink():
            raise ValueError("Release already staged")
        receipt = base / ("receipt-" + digest + ".json")
        if receipt.exists() or receipt.is_symlink():
            raise ValueError("Receipt already exists")
        public.chmod(0o700)
        record = tmp / "receipt.json"
        with record.open("x") as out:
            json.dump({"digest": digest, "files": manifest}, out, sort_keys=True)
            out.flush()
            os.fsync(out.fileno())
        record.chmod(0o600)
        os.rename(str(public), str(target))
        os.rename(str(record), str(receipt))
        fd = os.open(str(base), os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
        print("STAGED " + digest)

if __name__ == "__main__":
    receive(pathlib.Path.home() / "domains/wallnfloor.com/wallnfloor-release", sys.argv[1], sys.stdin.buffer)

