"""Check FAQ question/answer parity between public HTML and Markdown alternates."""
from pathlib import Path
from html.parser import HTMLParser
import re, json, html
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
def norm(s):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>','',re.sub(r'<span\b[^>]*class="wf-faq-plus"[^>]*>.*?</span>','',s,flags=re.S))).split()).casefold()
def main():
    pages=0; questions=0; flags=[]
    for loc in ET.parse(ROOT/'sitemap.xml').getroot().findall('{*}url/{*}loc'):
        name=urlsplit(loc.text).path.lstrip('/') or 'index.html'
        p=ROOT/name
        md=ROOT/'read'/(p.stem+'.markdown')
        if not md.is_file(): continue
        source=p.read_text(encoding='utf-8')
        markdown=md.read_text(encoding='utf-8')
        pairs=re.findall(r'<summary\b[^>]*>(.*?)</summary>\s*<div class="wf-faq-answer">(.*?)</div>',source,re.S)
        if not pairs: continue
        pages+=1
        headings=list(re.finditer(r'^#{2,6}\s+(.+)$',markdown,re.M))
        seen=set()
        for q,a in pairs:
            key=norm(q)
            if key in seen: continue
            seen.add(key)
            questions+=1
            hits=[i for i,h in enumerate(headings) if norm(h.group(1))==norm(q)]
            if not hits:
                flags.append({'page':name,'question':norm(q),'issue':'question heading missing'})
                continue
            if not any(markdown[headings[i].end():headings[i+1].start() if i+1<len(headings) else len(markdown)].strip() for i in hits):
                flags.append({'page':name,'question':norm(q),'issue':'empty answer'})
    print(json.dumps({'pages':pages,'questions':questions,'flags':flags,'limitations':'Checks recognized HTML FAQ blocks and Markdown heading/answer presence, not semantic equivalence.'},indent=2))
if __name__=='__main__': main()
