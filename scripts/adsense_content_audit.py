"""Static content audit for sitemap pages. Run: python scripts/adsense_content_audit.py
Heuristic flags require editorial review; this is not a Google approval test.
"""
from pathlib import Path
from html.parser import HTMLParser
from collections import defaultdict, Counter
from urllib.parse import urlsplit, unquote
from itertools import combinations
import xml.etree.ElementTree as ET
import json, re
ROOT = Path(__file__).resolve().parents[1]
VOID = set('area base br col embed hr img input link meta param source track wbr'.split())
def norm(s):
    return ' '.join(s.casefold().split())
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack=[]; self.paras=[]; self.words=[]; self.meta={}; self.canonical=[]; self.links=[]; self.title=[]
    def handle_starttag(self,t,attrs):
        a=dict(attrs); c=a.get('class','').split()
        if t=='meta': self.meta[a.get('name','').lower()]=a.get('content','')
        if t=='link' and 'canonical' in a.get('rel','').split(): self.canonical.append(a.get('href',''))
        if t=='a' and a.get('href'): self.links.append(a['href'])
        if t in VOID:return
        excluded=t in {'script','style','noscript','nav','header','footer','template'} or 'hidden' in a or any(x in c for x in ['wf-info-related','wf-info-cta','wf-editorial-toc'])
        selected=any(x.startswith('wf-detail-') and x!='wf-detail-hero' for x in c) or 'blog-body' in c or 'wf-guide' in c or 'wf-rates' in c
        self.stack.append([t,excluded,selected,[]])
    def handle_endtag(self,t):
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i][0]==t:
                for tag,skip,sel,buf in self.stack[i:]:
                    if tag=='p' and buf:self.paras.append(norm(' '.join(buf)))
                del self.stack[i:];break
    def handle_data(self,d):
        if any(x[0]=='title' for x in self.stack):self.title.append(d)
        if any(x[1] for x in self.stack) or not any(x[2] for x in self.stack):return
        self.words.append(d)
        for x in self.stack:
            if x[0]=='p':x[3].append(d)
def main():
    urls=[x.text for x in ET.parse(ROOT/'sitemap.xml').getroot().findall('{*}url/{*}loc')]
    docs={}; repeated=defaultdict(list); disclosures=defaultdict(list); metadata=defaultdict(list); flags=[]; broken=set()
    for url in urls:
        path=unquote(urlsplit(url).path).lstrip('/') or 'index.html'
        f=ROOT/path
        if not f.is_file():flags.append([path,'missing sitemap target']);continue
        p=Page();p.feed(f.read_text(encoding='utf-8'))
        if p.canonical!=[url]:flags.append([path,'canonical mismatch',p.canonical])
        if 'noindex' in p.meta.get('robots','').lower():flags.append([path,'noindex in sitemap'])
        for k,v in [('title',norm(' '.join(p.title))),('description',norm(p.meta.get('description','')))]:
            if not v:flags.append([path,'missing '+k])
            else:metadata[(k,v)].append(path)
        for link in p.links:
            u=urlsplit(link)
            if u.scheme not in ('','http','https') or u.netloc not in ('','wallnfloor.com','www.wallnfloor.com') or not u.path:continue
            target=(ROOT/unquote(u.path).lstrip('/')) if u.path.startswith('/') or u.netloc else (f.parent/unquote(u.path))
            if target.is_dir():target=target/'index.html'
            if not target.exists():broken.add((path,link))
        words=re.findall(r"\b[\w'-]+\b",norm(' '.join(p.words)))
        if not words:continue
        if len(words)<250:flags.append([path,'short selected content: manual review',len(words)])
        for para in p.paras:
            if para.startswith('the room or facade is an ai-generated illustration.'):disclosures[para].append(path)
            elif len(para.split())>=18:repeated[para].append(path)
        docs[path]=(len(words),set(tuple(words[i:i+5]) for i in range(max(0,len(words)-4))))
    near=[]
    for (a,(_,x)),(b,(_,y)) in combinations(docs.items(),2):
        if x|y:
            score=len(x&y)/len(x|y)
            if score>=.35:near.append([a,b,round(score,3)])
    report={'sitemap_urls':len(urls),'selected_content_pages':len(docs),'word_counts':{k:v[0] for k,v in docs.items()},'flags':flags,'duplicate_metadata':[{'type':k[0],'pages':v} for k,v in metadata.items() if len(v)>1],'repeated_paragraphs':[{'text':k,'pages':v} for k,v in repeated.items() if len(v)>1],'shared_transparency_disclosures':[{'text':k,'pages':v} for k,v in disclosures.items() if len(v)>1],'near_duplicates':near,'missing_static_links':sorted(broken),'limitations':'Selected product and blog sections only for text similarity; static links only; no external originality, rendered UX, traffic or policy certification.'}
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
