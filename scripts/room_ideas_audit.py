"""Audit Room Ideas navigation, local references, material arithmetic and SEO."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote, parse_qs
import json
import re
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1]
pages = [root / "interior-ideas.html", *sorted(root.glob("idea-*.html"))]
manifest = root / "repo-files.json"
known = set(json.loads(manifest.read_text())) if manifest.exists() else set()
def exists(path):
    return (root / path).exists() or path in known

class Main(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_main = False
        self.links = []
        self.ids = set()
        self.duplicate_ids = []
        self.cards = []
        self.images = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "main":
            self.in_main = True
        if not self.in_main:
            return
        if "id" in a:
            if a["id"] in self.ids:
                self.duplicate_ids.append(a["id"])
            self.ids.add(a["id"])
        if tag == "a" and a.get("id", "").startswith("room-category-"):
            self.cards.append(a)
        for k in ("href", "src"):
            if k in a:
                self.links.append(a[k])
        if tag == "img" and "room-ideas/" in a.get("src", ""):
            self.images.append(a)
    def handle_endtag(self, tag):
        if tag == "main":
            self.in_main = False

errors = []
checked = 0
ns = {"s":"http://www.sitemaps.org/schemas/sitemap/0.9", "i":"http://www.google.com/schemas/sitemap-image/1.1"}
sitemap = ET.parse(root / "sitemap.xml")
image_sitemap = ET.parse(root / "image-sitemap.xml")
urls = [e.text for e in sitemap.findall("s:url/s:loc", ns)]
img_urls = {u.find("s:loc",ns).text: [x.text for x in u.findall("i:image/i:loc",ns)] for u in image_sitemap.findall("s:url",ns)}
assert len(pages) == 10, "Expected collection and nine detail pages"
def check(condition, *details):
    if not condition:
        errors.append(details)

for f in pages:
    source = f.read_text(encoding="utf-8")
    m = Main()
    m.feed(source)
    check(not m.duplicate_ids, f.name, "duplicate IDs", m.duplicate_ids)
    for link in m.links:
        u = urlsplit(link)
        if u.scheme or u.netloc:
            continue
        checked += 1
        path = unquote(u.path).lstrip("/")
        if not path and not u.path:
            check(not u.fragment or u.fragment in m.ids, f.name, "missing anchor", link)
        elif path:
            check(exists(path), f.name, "missing target", link)
        if path == "interior-cost-calculator.html" and u.query:
            q = parse_qs(u.query)
            check(all(k in q for k in ("room","length","width","height","style","tenure")),f.name,"incomplete preset",link)
    check(exists("read/" + f.stem + ".markdown"),f.name,"missing Markdown")
    for raw in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',source,re.S):
        try:
            json.loads(raw)
        except ValueError:
            errors.append((f.name,"invalid JSON-LD"))
    url = "https://www.wallnfloor.com/" + f.name
    check(urls.count(url) == 1,f.name,"sitemap URL not unique")
    check(url in img_urls,f.name,"missing image sitemap")
    check(f'<link rel="canonical" href="{url}">' in source,f.name,"canonical changed")
    for image in m.images:
        check(image.get("width") == image.get("height") == "887",f.name,"incorrect image dimensions",image.get("src"))
        check(image.get("alt"),f.name,"missing image alt",image.get("src"))
    if f.name == "interior-ideas.html":
        check(len(m.cards) == 9,f.name,"card count")
        for c in m.cards:
            check(int(c.get("data-budget-min",0)) > 0,f.name,"missing budget",c)
        continue
    rows = re.findall(r'<tr><td>.*?</td><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td></tr>',source,re.S)
    totals = [0,0]
    for qty,rates,costs in rows:
        q = float(re.match(r'[\d,.]+',qty)[0].replace(",",""))
        nums = lambda s: [float(x.replace(",","")) for x in re.findall(r'[\d,.]+',s)]
        a,b = nums(rates)
        c,d = nums(costs)
        check(abs(q*a-c)<.01 and abs(q*b-d)<.01, f.name,"line arithmetic",qty,rates,costs)
        totals[0] += c
        totals[1] += d
    total = re.search(r'Product total: PKR ([\d,]+)–([\d,]+)',source,re.I)
    check(bool(rows) and total and [int(x.replace(",","")) for x in total.groups()] == totals,f.name,"total mismatch",totals)
    check("data-local-budget" in source and 'id="room-faq"' in source and "roomIdea=" in source,f.name,"missing estimate, FAQ or quote")
    check(len(img_urls.get(url,[])) == 2,f.name,"missing paired images")
print(json.dumps({"pages":len(pages),"local_references_checked":checked,"errors":errors},indent=2))
raise SystemExit(bool(errors))
