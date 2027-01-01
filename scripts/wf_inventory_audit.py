#!/usr/bin/env python3
"""Reproducible, read-only product register and media inventory audit.

Usage: python3 scripts/wf_inventory_audit.py --json reports/wf-inventory.json
No mutation, network access, or speculative product classification.
"""
import argparse
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from html import unescape
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".avif", ".gif"}
SRC = re.compile(r"""(?:src|poster|data-src|data-wf-src|data-full|data-image)\s*=\s*["']([^"']+)["']""", re.I)
META = re.compile(r"""<meta\b[^>]*>""", re.I)
ATTR = re.compile(r"""([\w:-]+)\s*=\s*(["'])(.*?)\2""", re.S)
HEAD = re.compile(r"""<head\b[^>]*>(.*?)</head>""", re.I | re.S)


def attribute(tag, key):
    return next((unescape(v) for name, _, v in ATTR.findall(tag) if name.lower() == key), "")


def description(html):
    m = HEAD.search(html)
    if not m:
        return ""
    for tag in META.findall(m.group(1)):
        if attribute(tag, "name").lower() == "description":
            return attribute(tag, "content").strip()
    return ""


def sitemap_paths():
    root = ET.parse(ROOT / "sitemap.xml").getroot()
    result = []
    for element in root.iter():
        if element.tag.endswith("loc") and element.text:
            p = urlsplit(element.text.strip()).path.lstrip("/")
            result.append(p or "index.html")
    return result


def local_path(url):
    value = unescape(url).strip()
    if not value or value.startswith(("data:", "//", "#")):
        return None
    parsed = urlsplit(value)
    if parsed.scheme and parsed.scheme not in ("http", "https"):
        return None
    if parsed.netloc and parsed.netloc.lower() not in ("www.wallnfloor.com", "wallnfloor.com"):
        return None
    value = unquote(parsed.path).lstrip("/")
    if not value or value.startswith("../") or "/../" in value:
        return None
    return value if Path(value).suffix.lower() in IMAGE_EXTS else None


def audit():
    catalogue = json.loads((ROOT / "tools/product-detail-scope.json").read_text(encoding="utf-8"))
    pages = sitemap_paths()
    duplicates = sorted(p for p, n in Counter(pages).items() if n > 1)
    missing_pages = sorted(p for p in pages if not (ROOT / p).is_file())
    missing_products = sorted(p for p in catalogue if not (ROOT / p).is_file())
    product_not_sitemapped = sorted(set(catalogue) - set(pages))
    group_counts = dict(sorted(Counter(v[1] for v in catalogue.values()).items()))
    descriptions = {}
    refs = Counter()
    referring_pages = {}
    for name in sorted(set(pages) | set(catalogue)):
        path = ROOT / name
        if not path.is_file() or path.suffix.lower() != ".html":
            continue
        html = path.read_text(encoding="utf-8")
        if name in catalogue:
            desc = description(html)
            descriptions[name] = {"characters": len(desc), "present": bool(desc)}
        for raw in SRC.findall(html):
            asset = local_path(raw)
            if asset:
                refs[asset] += 1
                referring_pages.setdefault(asset, set()).add(name)
    images = [p for p in (ROOT / "assets").rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_EXTS]
    assets = []
    for p in images:
        name = p.relative_to(ROOT).as_posix()
        size = p.stat().st_size
        assets.append({"path": name, "bytes": size, "references": refs.get(name, 0), "page_count": len(referring_pages.get(name, ()))})
    sources = {}
    for p in ROOT.rglob("*"):
        rel = p.relative_to(ROOT)
        if any(part in {".git", "node_modules", "docs", "reports", "tools", "scripts", ".github"} for part in rel.parts):
            continue
        if p.is_file() and p.suffix.lower() in {".html", ".css", ".js", ".json", ".mjs"} and p.stat().st_size <= 10 * 1024 * 1024:
            sources[rel.as_posix()] = p.read_text(encoding="utf-8", errors="replace")
    for a in assets:
        if a["bytes"] > 300 * 1024:
            pattern = re.compile(r"(?<![\w.-])" + re.escape(Path(a["path"]).name) + r"(?![\w.-])", re.I)
            a["literal_source_files"] = sorted(name for name, content in sources.items() if pattern.search(content))
    heavy = sorted((a for a in assets if a["bytes"] > 300 * 1024), key=lambda a: (-a["bytes"], a["path"]))
    missing_media = sorted(a for a in refs if a.startswith("assets/") and not (ROOT / a).is_file())
    webp = {p.with_suffix("").relative_to(ROOT).as_posix() for p in images if p.suffix.lower() == ".webp"}
    pairs = sorted(p.relative_to(ROOT).as_posix() for p in images if p.suffix.lower() in (".png", ".jpg", ".jpeg") and p.with_suffix("").relative_to(ROOT).as_posix() in webp)
    return {
        "catalogue": {"registered": len(catalogue), "groups": group_counts, "missing_files": missing_products, "not_in_sitemap": product_not_sitemapped},
        "sitemap": {"entries": len(pages), "unique": len(set(pages)), "duplicates": duplicates, "missing_files": missing_pages},
        "product_descriptions": {"present": sum(x["present"] for x in descriptions.values()), "missing": sorted(p for p, x in descriptions.items() if not x["present"]), "lengths": descriptions},
        "media": {"asset_count": len(assets), "total_bytes": sum(a["bytes"] for a in assets), "heavy_over_300k_count": len(heavy), "heavy_assets": heavy, "format_counts": dict(sorted(Counter(Path(a["path"]).suffix.lower() for a in assets).items())), "legacy_with_webp_sibling": pairs, "missing_local_references": missing_media},
        "note": "References are extracted from static HTML attributes; JS-built paths, CSS background URLs, network bytes and rendered LCP require separate verification. Legacy assets are NOT safe to delete based on this report."
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", dest="output")
    args = parser.parse_args()
    result = audit()
    if args.output:
        path = Path(args.output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "product_descriptions" and k != "media"} | {"product_descriptions": {k: v for k, v in result["product_descriptions"].items() if k != "lengths"}, "media": {k: v for k, v in result["media"].items() if k not in ("heavy_assets", "legacy_with_webp_sibling")}}, indent=2))


if __name__ == "__main__":
    main()
