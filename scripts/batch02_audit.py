"""Batch 02 static acceptance checks; run from any working directory."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from collections import Counter
import json, re, xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
SITE='www.wallnfloor.com'
BASE='https://'+SITE+'/'
NS={'s':'http://www.sitemaps.org/schemas/sitemap/0.9','i':'http://www.google.com/schemas/sitemap-image/1.1'}
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.h1=0;self.no=0;self.ids=[];self.links=[];self.images=[];self.meta={};self.canonical=[];self.jsons=[];self.ld=False;self.buf='';self.faq=0
    def handle_starttag(self,t,attrs):
        a=dict(attrs)
        if t=='noscript':self.no+=1
        if self.no:return
        if t=='h1':self.h1+=1
        if a.get('id'):self.ids.append(a['id'])
        if t=='details':self.faq+=1
        if t=='meta':self.meta[a.get('name') or a.get('property')]=a.get('content','')
        if t=='link' and a.get('rel')=='canonical':self.canonical.append(a.get('href'))
        if t=='script' and a.get('type')=='application/ld+json':self.ld=True;self.buf=''
        if t=='img':self.images.append(a)
        for k in ['href','src']:
            if a.get(k):self.links.append(a[k])
    def handle_endtag(self,t):
        if t=='noscript':self.no=max(0,self.no-1)
        if t=='script' and self.ld:self.jsons.append(self.buf);self.ld=False
    def handle_data(self,d):
        if self.ld:self.buf+=d
def local(u):
    v=urlsplit(u)
    if v.scheme and (v.scheme not in ('http','https') or v.netloc!=SITE):return None
    if v.netloc and v.netloc!=SITE:return None
    p=unquote(v.path).lstrip('/')
    return ROOT/p if p else None
def main():
    errors=[];warnings=[];reports=[];hero_counts=Counter()
    pages=sorted(ROOT.glob('blog-*.html'))
    index=Page();index.feed((ROOT/'blog.html').read_text(encoding='utf-8'))
    listed={urlsplit(u).path.lstrip('/') for u in index.links}
    maps={}
    for name in ['sitemap.xml','image-sitemap.xml']:
        try:
            root=ET.parse(ROOT/name).getroot()
            urls=root.findall('s:url',NS)
            locs=[u.findtext('s:loc',namespaces=NS) for u in urls]
            maps[name]={u.findtext('s:loc',namespaces=NS):{i.text for i in u.findall('i:image/i:loc',NS)} for u in urls}
            if len(set(locs))!=len(locs):errors.append(f'{name}: duplicate page URLs')
        except ET.ParseError as e:errors.append(f'{name}: {e}')
    for f in pages:
        p=Page();p.feed(f.read_text(encoding='utf-8'))
        issues=[]
        if p.h1!=1:issues.append(f'{p.h1} visible H1s')
        if not p.meta.get('description'):issues.append('missing meta description')
        if p.canonical!=[BASE+f.name]:issues.append(f'canonical {p.canonical}')
        if f.name not in listed:issues.append('not linked in blog index')
        for k in maps:
            if BASE+f.name not in maps[k]:issues.append(f'missing in {k}')
        if not p.jsons:issues.append('no JSON-LD')
        for j in p.jsons:
            try:json.loads(j)
            except ValueError as e:issues.append(f'JSON-LD {e}')
        for u in sorted(set(p.links)):
            q=local(u)
            if q and not q.exists():issues.append(f'missing local link {u}')
        for a in p.images:
            if 'alt' not in a:issues.append(f'missing alt {a.get("src")}')
            if 'blog-main-img' in a.get('class','').split() or 'wf-editorial-hero' in a.get('class','').split():
                hero_counts[a.get('src')]+=1
                if not a.get('width') or not a.get('height'):issues.append('hero dimensions missing')
        if p.faq==0:warnings.append(f'{f.name}: no native details FAQ')
        repeated=[i for i,c in Counter(p.ids).items() if c>1]
        if repeated:warnings.append(f'{f.name}: duplicate IDs {repeated}')
        errors.extend(f'{f.name}: {i}' for i in issues)
        reports.append({'page':f.name,'visible_h1':p.h1,'faq_details':p.faq,'images':len(p.images),'issues':issues})
    if len(pages)!=34:errors.append(f'Expected 34 articles; found {len(pages)}')
    report={'articles':len(pages),'errors':errors,'warnings':warnings,'shared_hero_images':{k:v for k,v in hero_counts.items() if v>1},'pages':reports}
    print(json.dumps(report,indent=2))
    if errors:raise SystemExit(1)
if __name__=='__main__':main()
