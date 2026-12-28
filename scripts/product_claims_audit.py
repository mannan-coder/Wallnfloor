"""Read-only screening of visible HTML claims; findings require manual verification."""
import re
import json
from pathlib import Path
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[1]
RULES = {
    "absolute_waterproof": r"\b(?:100\s*%\s*waterproof|completely waterproof|fully waterproof)\b",
    "absolute_fire": r"\b(?:fire[\s-]?proof|non[\s-]?combustible|100\s*%\s*fire resistant)\b",
    "absolute_pest": r"\b(?:termite[\s-]?proof|insect[\s-]?proof)\b",
    "absolute_performance": r"\b(?:scratch[\s-]?proof|maintenance[\s-]?free|100\s*%\s*blackout|sound[\s-]?proof)\b",
    "guarantee": r"\b(?:lifetime warranty|lifetime guarantee|guaranteed for life)\b",
    "business_volume": r"\b\d[\d,]*\s*\+\s*(?:completed\s+)?(?:projects|customers|installations)\b",
}

class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = []
        self.parts = []
    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "template", "noscript", "x-dc"}:
            self.skip.append(tag)
    def handle_endtag(self, tag):
        if self.skip and self.skip[-1] == tag:
            self.skip.pop()
    def handle_data(self, data):
        if not self.skip and data.strip():
            self.parts.append(data.strip())

def scan(source):
    parser = VisibleText()
    parser.feed(source)
    body = re.sub(r"\s+", " ", " ".join(parser.parts))
    findings = []
    for category, pattern in RULES.items():
        for match in re.finditer(pattern, body, re.I):
            findings.append({"category": category, "match": match.group(),
                             "context": body[max(0, match.start()-100):match.end()+100]})
    return findings

def main():
    pages = sorted(ROOT.glob("*.html"))
    findings = []
    for page in pages:
        for finding in scan(page.read_text(encoding="utf-8")):
            findings.append({"page": page.name, **finding})
    print(json.dumps({"pages_scanned": len(pages), "findings": findings,
        "scope": "Root HTML text screening only; not rendered visibility, factual certification or policy approval. Negated and qualified claims may be flagged."}, indent=2))

if __name__ == "__main__":
    main()
