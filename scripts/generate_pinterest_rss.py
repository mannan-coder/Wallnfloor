#!/usr/bin/env python3
"""Regenerate Pinterest-ready RSS 2.0 feeds from public Wall & Floor HTML metadata.

Run: python scripts/generate_pinterest_rss.py
Generated: rss.xml, feeds/blog.xml, feeds/products.xml, feeds/room-ideas.xml
"""
from __future__ import annotations

from datetime import datetime, timezone
from email.utils import format_datetime
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, urljoin
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://www.wallnfloor.com/"
ATOM = "http://www.w3.org/2005/Atom"
MEDIA = "http://search.yahoo.com/mrss/"
ET.register_namespace("atom", ATOM)
ET.register_namespace("media", MEDIA)

# Editorial, category, navigation, utility and interior service landing pages
# are not individual Pinterest product listings.
EXCLUDED = {
    "404.html", "index.html", "about-us.html", "contact-us.html", "blog.html",
    "faq.html", "privacy-policy.html", "cookie-policy.html",
    "terms-conditions.html", "disclaimer.html", "guide-standards.html",
    "zain-ashraf.html", "editorial-policy.html", "gallery.html", "interior-ideas.html",
    "turnkey-products.html", "room-planner.html", "room-measurement-guide.html",
    "compare-interior-quotes.html", "installation-services.html",
    "interior-consultation.html", "wallpapers.html", "wall-panels.html",
    "wall-blinds.html", "ceiling.html", "moulding.html", "flooring.html",
    "motorized-curtains.html", "turnkey-interior-works.html",
}
# Service/design category pages are deliberately not product Pins.
SERVICE_PAGES = {
    "apartment-interior.html", "bedroom-interior.html", "commercial-interior.html",
    "complete-home-interior.html", "full-renovation.html",
    "kitchen-finishing.html", "landscaping.html", "living-room-interior.html",
    "modern-concepts.html", "office-interior.html", "tv-lounge-interior.html",
    "villa-interior.html", "3d-ceiling-designs.html",
    "ceiling-moulding.html", "cove-lighting.html", "false-ceiling.html",
    "gypsum-ceiling.html", "led-ceiling-designs.html",
}
EXCLUDED |= SERVICE_PAGES


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.meta = {}
        self.canonical = None
        self.title = ""
        self.in_title = False

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == "title":
            self.in_title = True
        elif tag == "meta":
            key = (attr.get("property") or attr.get("name") or "").lower()
            if key and key not in self.meta:
                self.meta[key] = attr.get("content", "").strip()
        elif tag == "link" and "canonical" in (attr.get("rel") or "").lower().split():
            self.canonical = attr.get("href", "").strip()

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data


def as_url(url: str, page: str) -> str | None:
    if not url:
        return None
    resolved = urljoin(BASE + page, url.strip())
    parts = urlparse(resolved)
    if parts.scheme != "https" or parts.netloc not in ("wallnfloor.com", "www.wallnfloor.com"):
        return None
    return "https://www.wallnfloor.com" + parts.path


def read_page(path: Path, kind: str) -> dict | None:
    name = path.name
    parser = Metadata()
    parser.feed(path.read_text(encoding="utf-8"))
    robots = parser.meta.get("robots", "index").lower().replace(" ", "")
    if "noindex" in robots:
        return None
    canonical = as_url(parser.canonical or name, name)
    if canonical != BASE + name:
        return None  # Skip redirects and non-canonical duplicates.
    image = as_url(parser.meta.get("og:image", ""), name)
    if not image:
        return None
    image_path = ROOT / urlparse(image).path.lstrip("/")
    if not image_path.is_file() or image_path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
        return None
    title = unescape(parser.meta.get("og:title") or parser.title).strip()
    description = unescape(parser.meta.get("description") or parser.meta.get("og:description") or "").strip()
    if not title or not description:
        return None
    # Only URLs present in the local release are included.
    return {"title": title, "description": description, "url": canonical, "image": image, "kind": kind}


def collect():
    groups = {"blog": [], "products": [], "room-ideas": []}
    for page in sorted(ROOT.glob("*.html")):
        name = page.name
        if name.startswith("blog-"):
            kind = "blog"
        elif name.startswith("idea-"):
            kind = "room-ideas"
        elif (name not in EXCLUDED and not name.startswith("preview-")
              and not name.startswith(("google", "pinterest-")) and "calculator" not in name):
            kind = "products"
        else:
            continue
        entry = read_page(page, kind)
        if entry:
            groups[kind].append(entry)
    return groups


def write_feed(path: Path, entries: list[dict], title: str, description: str):
    relative = path.relative_to(ROOT).as_posix()
    rss = ET.Element("rss", {"version": "2.0"})
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = title
    ET.SubElement(channel, "link").text = BASE
    ET.SubElement(channel, "description").text = description
    ET.SubElement(channel, "language").text = "en"
    ET.SubElement(channel, f"{{{ATOM}}}link", {
        "href": BASE + relative, "rel": "self", "type": "application/rss+xml"
    })
    for entry in entries:
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, "title").text = entry["title"]
        ET.SubElement(item, "link").text = entry["url"]
        ET.SubElement(item, "guid", {"isPermaLink": "true"}).text = entry["url"]
        ET.SubElement(item, "description").text = entry["description"]
        ET.SubElement(item, f"{{{MEDIA}}}content", {"url": entry["image"], "medium": "image"})
        ET.SubElement(item, f"{{{MEDIA}}}thumbnail", {"url": entry["image"]})
        ET.SubElement(item, "category").text = entry["kind"]
    ET.indent(rss, space="  ")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(ET.tostring(rss, encoding="utf-8", xml_declaration=True))
    ET.parse(path)
    print(f"{relative}: {len(entries)} items")


def main():
    groups = collect()
    # Validate before publishing any feed.
    for kind, entries in groups.items():
        if not entries:
            raise RuntimeError(f"Empty content feed: {kind}")
        urls = [entry["url"] for entry in entries]
        if len(urls) != len(set(urls)):
            raise RuntimeError(f"Duplicate canonical URLs: {kind}")
    write_feed(ROOT / "feeds/blog.xml", groups["blog"],
               "Wall & Floor Design Guides", "Practical interior design guides.")
    write_feed(ROOT / "feeds/products.xml", groups["products"],
               "Wall & Floor Interior Products", "Explore interior finishing products and materials.")
    write_feed(ROOT / "feeds/room-ideas.xml", groups["room-ideas"],
               "Wall & Floor Room Ideas", "Living room, bedroom and office design inspiration.")
    combined = groups["blog"] + groups["products"] + groups["room-ideas"]
    write_feed(ROOT / "rss.xml", combined,
               "Wall & Floor Interior Design, Products and Room Ideas",
               "Guides, product inspiration and practical room makeovers.")


if __name__ == "__main__":
    main()
