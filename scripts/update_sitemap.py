"""Regenerate canonical page and image sitemaps from the current checkout."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit, unquote
import subprocess
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://www.wallnfloor.com/"
NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
IMG = "http://www.google.com/schemas/sitemap-image/1.1"
ET.register_namespace("", NS)
ET.register_namespace("image", IMG)

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonical = None
        self.noindex = False
        self.images = set()
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canonical = a.get("href")
        if tag == "meta":
            key = (a.get("name") or a.get("property") or "").lower()
            if key in ("robots", "googlebot") and "noindex" in a.get("content", "").lower():
                self.noindex = True
            if key == "og:image":
                self.images.add(a.get("content", ""))
        if tag == "img":
            self.images.add(a.get("src", ""))
        if tag == "button":
            self.images.update(a.get(k, "") for k in ("data-photo", "data-preview-src"))

def local_url(value):
    if not value:
        return None
    u = urlsplit(urljoin(BASE, value))
    if u.scheme != "https" or u.netloc not in ("www.wallnfloor.com", "wallnfloor.com"):
        return None
    return BASE.rstrip("/") + u.path

def write(root, filename):
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(ROOT / filename, encoding="utf-8", xml_declaration=True)
    ET.parse(ROOT / filename)

def main():
    pages = ET.Element(f"{{{NS}}}urlset")
    images = ET.Element(f"{{{NS}}}urlset")
    old = {}
    existing = ROOT / "sitemap.xml"
    if existing.exists():
        for item in ET.parse(existing).getroot():
            old[item.findtext(f"{{{NS}}}loc")] = item.findtext(f"{{{NS}}}lastmod")
    count = 0
    for path in sorted(ROOT.glob("*.html"), key=lambda p: (p.name != "index.html", p.name)):
        name = path.name
        if name == "404.html" or name.startswith(("preview-", "google", "pinterest-")) or "-print" in name:
            continue
        page = Page()
        page.feed(path.read_text(encoding="utf-8"))
        loc = BASE if name == "index.html" else BASE + name
        if page.noindex or (page.canonical and local_url(page.canonical) != loc):
            continue
        item = ET.SubElement(pages, f"{{{NS}}}url")
        ET.SubElement(item, f"{{{NS}}}loc").text = loc
        try:
            date = subprocess.check_output(["git", "log", "-1", "--format=%cs", "--", name], cwd=ROOT, text=True).strip()
        except (OSError, subprocess.CalledProcessError):
            date = ""
        dates = [d for d in (date, old.get(loc)) if d]
        if dates:
            ET.SubElement(item, f"{{{NS}}}lastmod").text = max(dates)
        valid = set()
        for raw in page.images:
            url = local_url(raw)
            if url and (ROOT / unquote(urlsplit(url).path).lstrip("/")).is_file():
                valid.add(url)
        if valid:
            node = ET.SubElement(images, f"{{{NS}}}url")
            ET.SubElement(node, f"{{{NS}}}loc").text = loc
            for url in sorted(valid):
                image = ET.SubElement(node, f"{{{IMG}}}image")
                ET.SubElement(image, f"{{{IMG}}}loc").text = url
                count += 1
    write(pages, "sitemap.xml")
    write(images, "image-sitemap.xml")
    print(f"{len(pages)} pages; {count} image mappings")

if __name__ == "__main__":
    main()
