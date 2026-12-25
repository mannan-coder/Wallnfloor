"""Check repository crawler policy and public discovery resources."""
from pathlib import Path
from urllib.robotparser import RobotFileParser
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
import json
import re

root = Path(__file__).resolve().parents[1]
base = "https://www.wallnfloor.com"
robots = (root / "robots.txt").read_text(encoding="utf-8")
parser = RobotFileParser()
parser.parse(robots.splitlines())
agents = ["Googlebot", "Googlebot-Image", "Googlebot-Video", "AdsBot-Google",
          "AdsBot-Google-Mobile", "Mediapartners-Google", "bingbot", "Applebot",
          "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot",
          "Claude-SearchBot", "Claude-User", "PerplexityBot", "Google-Extended",
          "Applebot-Extended", "Bytespider", "FutureDiscoveryBot"]
ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
urls = [n.text for n in ET.parse(root / "sitemap.xml").findall(".//s:url/s:loc", ns)]
urls += [base + "/" + p for p in ("robots.txt", "sitemap.xml", "image-sitemap.xml",
                                   "llms.txt", "read/index.markdown")]
errors = []
for agent in agents:
    for url in urls:
        if not parser.can_fetch(agent, url):
            errors.append({"agent": agent, "blocked": url})
for name in ("sitemap.xml", "image-sitemap.xml"):
    if "Sitemap: " + base + "/" + name not in robots:
        errors.append({"missing_sitemap_directive": name})
if not re.search(r"(?im)^Content-Signal:\s*search=yes,\s*ai-input=yes,\s*ai-train=yes\s*$", robots):
    errors.append({"content_signal": "Expected open discovery and training policy"})
for url in urls:
    path = urlsplit(url).path.lstrip("/") or "index.html"
    if not (root / path).is_file():
        errors.append({"missing_resource": url})
report = {"agents": len(agents), "urls": len(urls), "permission_checks": len(agents)*len(urls),
          "errors": errors, "scope": "Repository policy only; live firewall and HTTP responses not tested"}
print(json.dumps(report, indent=2))
raise SystemExit(bool(errors))
