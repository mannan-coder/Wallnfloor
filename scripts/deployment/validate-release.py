"""Validate the public release before any transfer. Python 3.6+."""
import hashlib
import json
import pathlib
import re
import sys

def validate(root):
    root = pathlib.Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Invalid release directory")
    required = {"index.html", ".htaccess", "robots.txt", "sitemap.xml", "ads.txt"}
    seen = set()
    assets = {".css",".js",".mjs",".webp",".png",".jpg",".jpeg",".gif",".svg",".ico",".avif",".woff",".woff2",".ttf",".otf",".mp4",".webm",".mp3",".ogg",".json",".txt"}
    manifest = {}
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root).as_posix()
        if p.is_symlink() or any(x in (".git",".env","..") for x in p.relative_to(root).parts):
            raise ValueError("Unsafe path: " + rel)
        if p.is_dir():
            continue
        if not p.is_file() or any(ord(c)<32 or ord(c)==127 for c in rel):
            raise ValueError("Unsafe file: " + rel)
        parts = rel.split("/")
        suffix = p.suffix.lower()
        allowed = (len(parts)==1 and (suffix in {".html",".xml",".txt",".ico",".png",".js"} or rel in {".htaccess","mcp.php"})) or (parts[0] in {"assets","_ds","uploads"} and suffix in assets | ({".pdf"} if parts[0]=="uploads" else set()) and not any(x.startswith(".") for x in parts)) or (parts[0]=="read" and len(parts)==2 and suffix==".markdown") or rel in {"feeds/blog.xml","feeds/products.xml","feeds/room-ideas.xml",".well-known/mcp/server-card.json"}
        if not allowed or rel.lower() in {"agents.md","readme.md"}:
            raise ValueError("Unexpected release file: " + rel)
        h=hashlib.sha256()
        with p.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1048576), b""):
                h.update(chunk)
        manifest[rel]=h.hexdigest()
        seen.add(rel)
    if required-seen:
        raise ValueError("Missing required files: " + str(required-seen))
    return manifest

if __name__=="__main__":
    print(json.dumps(validate(sys.argv[1]), sort_keys=True, indent=2))
