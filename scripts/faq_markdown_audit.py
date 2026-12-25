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
        source=re.sub(r'<noscript\b[^>]*>.*?</noscript>', '', p.read_text(encoding='utf-8'), flags=re.S|re.I)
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

def faq_nodes(value):
    if isinstance(value, list):
        for item in value: yield from faq_nodes(item)
    elif isinstance(value, dict):
        types=value.get('@type', [])
        if isinstance(types,str): types=[types]
        if 'FAQPage' in types: yield value
        for item in value.values(): yield from faq_nodes(item)

def detailed_audit():
    from collections import defaultdict
    from difflib import SequenceMatcher
    findings=[]; repeated=defaultdict(list); schema_pages=0; visible_pages=0; compared=0
    for loc in ET.parse(ROOT/'sitemap.xml').getroot().findall('{*}url/{*}loc'):
        name=urlsplit(loc.text).path.lstrip('/') or 'index.html'
        p=ROOT/name
        if not p.is_file(): continue
        source=re.sub(r'<noscript\b[^>]*>.*?</noscript>', '', p.read_text(encoding='utf-8'), flags=re.S|re.I)
        pairs=re.findall(r'<summary\b[^>]*>(.*?)</summary>\s*<div class="wf-faq-answer">(.*?)</div>',source,re.S)
        visible=defaultdict(list)
        for q,a in pairs:
            key=norm(q); answer=norm(a)
            visible[key].append(answer)
            if answer: repeated[answer].append({'page':name,'question':key})
        if visible: visible_pages+=1
        for q,answers in visible.items():
            if len(answers)>1: findings.append({'page':name,'question':q,'issue':'duplicate visible question'})
        schema=defaultdict(list)
        for raw in re.findall(r'<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',source,re.S|re.I):
            try: data=json.loads(raw)
            except ValueError: continue
            for node in faq_nodes(data):
                entities=node.get('mainEntity',[])
                if isinstance(entities,dict): entities=[entities]
                for item in entities:
                    if not isinstance(item,dict): continue
                    answer=item.get('acceptedAnswer',{})
                    if isinstance(answer,dict): schema[norm(str(item.get('name','')))].append(norm(str(answer.get('text',''))))
        if schema:
            schema_pages+=1
            for q,answers in schema.items():
                if q not in visible: findings.append({'page':name,'question':q,'issue':'schema question not found in recognized visible FAQ'})
                elif not any(a in visible[q] for a in answers): findings.append({'page':name,'question':q,'issue':'schema answer text differs'})
            for q in visible.keys()-schema.keys(): findings.append({'page':name,'question':q,'issue':'visible question absent from existing FAQ schema'})
        md=ROOT/'read'/(p.stem+'.markdown')
        if not md.is_file():
            if visible: findings.append({'page':name,'issue':'missing Markdown alternate'})
            continue
        markdown=md.read_text(encoding='utf-8')
        headings=list(re.finditer(r'^#{2,6}\s+(.+)$',markdown,re.M))
        for q,answers in visible.items():
            for i,h in enumerate(headings):
                if norm(h.group(1))!=q: continue
                body=norm(markdown[h.end():headings[i+1].start() if i+1<len(headings) else len(markdown)])
                if not body: continue
                compared+=1
                if not any(a and (a in body or SequenceMatcher(None,a,body,autojunk=False).ratio()>=.95) for a in answers):
                    findings.append({'page':name,'question':q,'issue':'Markdown answer text differs; manual review'})
    duplicates=[{'answer':a,'occurrences':v} for a,v in repeated.items() if len(v)>1]
    return {'visible_pages':visible_pages,'schema_pages':schema_pages,'markdown_answers_compared':compared,'findings':findings,'repeated_answer_candidates':duplicates,'limitations':'Text comparison of recognized FAQ markup only; differences and shared answers require editorial review, not automatic deletion. No FAQ schema is required on every page.'}

if __name__=='__main__':
    import sys
    if '--detailed' in sys.argv: print(json.dumps(detailed_audit(),indent=2))
    else: main()

