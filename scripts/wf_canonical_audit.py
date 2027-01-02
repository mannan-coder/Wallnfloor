"""Fail CI on sitemap/canonical inconsistencies in public HTML."""
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, urljoin, unquote

ROOT = Path(__file__).resolve().parents[1]
HOST = "https://www.wallnfloor.com"

class Head(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inside = False
        self.canonicals = []
        self.noindex = False
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "head":
            self.inside = True
        if not self.inside:
            return
        if tag == "link" and "canonical" in (a.get("rel") or "").lower().split():
            self.canonicals.append(a.get("href"))
        if tag == "meta" and (a.get("name") or "").lower() in {"robots", "googlebot"}:
            if re.search(r"\b(?:noindex|none)\b", a.get("content") or "", re.I):
                self.noindex = True
    def handle_endtag(self, tag):
        if tag == "head":
            self.inside = False

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []
    def handle_starttag(self, tag, attrs):
        if tag in {"a", "area"}:
            href = dict(attrs).get("href")
            if href:
                self.hrefs.append(href)

def decoded_href(href):
    """Handle raw, mixed-case and nested percent encoding, with a bounded loop."""
    for _ in range(4):
        decoded = unquote(href)
        if decoded == href:
            break
        href = decoded
    return href

def navigation_issue(page_url, href):
    """Return a blocking finding for known GSC regressions, otherwise None."""
    decoded = decoded_href(href)
    if "{{" in decoded:
        return "unresolved template href"
    target = urlsplit(urljoin(page_url, decoded))
    page = urlsplit(page_url)
    # The browser QA uses localhost. Treat its own origin as an internal URL.
    internal = target.hostname in {"wallnfloor.com", "www.wallnfloor.com"} or (
        page.hostname == "127.0.0.1" and target.netloc == page.netloc
    )
    if internal and target.path.lower() == "/curtains.html":
        return "legacy curtains href"
    return None

def audit():
    urls = [e.text.strip() for e in ET.parse(ROOT / "sitemap.xml").getroot().findall("{*}url/{*}loc")]
    issues = []
    seen = set()
    for url in urls:
        u = urlsplit(url)
        if url in seen:
            issues.append([url, "duplicate sitemap URL"])
        seen.add(url)
        if u.scheme != "https" or u.netloc != "www.wallnfloor.com" or u.query or u.fragment or u.path == "/index.html":
            issues.append([url, "nonpreferred sitemap URL"])
            continue
        if not re.fullmatch(r"/(?:[a-zA-Z0-9_-]+\.html)?", u.path):
            issues.append([url, "unexpected sitemap path"])
            continue
        p = ROOT / (u.path.lstrip("/") or "index.html")
        if not p.is_file():
            issues.append([url, "missing file"])
            continue
        h = Head()
        h.feed(p.read_text(encoding="utf-8"))
        if h.canonicals != [url]:
            issues.append([url, "canonical mismatch", h.canonicals])
        if h.noindex:
            issues.append([url, "noindex in sitemap"])
    link_findings = []
    for url in sorted(seen):
        path = urlsplit(url).path
        p = ROOT / (path.lstrip("/") or "index.html")
        if not p.is_file():
            continue
        links = Links()
        links.feed(p.read_text(encoding="utf-8"))
        for href in sorted(set(links.hrefs)):
            finding = navigation_issue(url, href)
            if finding:
                issues.append([url, finding, href])
                continue
            target = urlsplit(urljoin(url, href))
            if target.hostname not in {"wallnfloor.com", "www.wallnfloor.com"}:
                continue
            if target.scheme != "https" or target.netloc != "www.wallnfloor.com" or target.path in {"/index.html", "/blog-wallpapers-islamabad.html", "/curtains.html"}:
                link_findings.append([url, href, "nonpreferred internal URL"])
            elif target.path.endswith(".html") and not (ROOT / target.path.lstrip("/")).is_file():
                link_findings.append([url, href, "missing internal HTML target"])
    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    if not any(line.strip() == "Sitemap: " + HOST + "/sitemap.xml" for line in robots.splitlines()):
        issues.append(["robots.txt", "missing preferred sitemap declaration"])
    return {"checked": len(urls), "issues": issues, "internal_link_findings": link_findings}

if __name__ == "__main__":
    result = audit()
    print(json.dumps(result, indent=2))
    raise SystemExit(bool(result["issues"]))
