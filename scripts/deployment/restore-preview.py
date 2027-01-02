"""Verify a backup and extract regular files into a private recovery directory.
Never modifies the live website. Rejects links and special files.
"""
import hashlib
import pathlib
import re
import shutil
import sys
import tarfile
import tempfile

def restore_preview(archive, destination, digest):
    archive = pathlib.Path(archive)
    destination = pathlib.Path(destination)
    if archive.is_symlink() or not archive.is_file() or destination.is_symlink() or not destination.is_dir():
        raise ValueError("Invalid recovery paths")
    if not re.fullmatch("[0-9a-f]{64}", digest):
        raise ValueError("Invalid checksum")
    with archive.open("rb") as src:
        h = hashlib.sha256()
        for chunk in iter(lambda: src.read(1048576), b""):
            h.update(chunk)
        if h.hexdigest() != digest:
            raise ValueError("Backup checksum mismatch")
        src.seek(0)
        target = pathlib.Path(tempfile.mkdtemp(prefix="restore-", dir=str(destination)))
        try:
            with tarfile.open(fileobj=src, mode="r:gz") as tar:
                seen = set()
                total = 0
                for member in tar:
                    name = member.name
                    if name in (".", "./") and member.isdir():
                        continue
                    if name.startswith("./"):
                        name = name[2:]
                    parts = name.split("/")
                    if any(p in ("", ".", "..") for p in parts) or "\\" in name or any(ord(c)<32 for c in name) or name in seen:
                        raise ValueError("Unsafe backup path")
                    seen.add(name)
                    total += member.size
                    if len(seen)>100000 or total>2*1024**3:
                        raise ValueError("Recovery limits exceeded")
                    path = target.joinpath(*parts)
                    if member.isdir():
                        path.mkdir(parents=True, exist_ok=True)
                    elif member.isfile():
                        path.parent.mkdir(parents=True, exist_ok=True)
                        with tar.extractfile(member) as data, path.open("xb") as out:
                            shutil.copyfileobj(data, out, 1048576)
                    else:
                        raise ValueError("Unsupported backup entry")
            if not (target / "index.html").is_file():
                raise ValueError("Backup missing homepage")
            return target
        except BaseException:
            shutil.rmtree(str(target))
            raise

if __name__ == "__main__":
    print(restore_preview(sys.argv[1], sys.argv[2], sys.argv[3]))
