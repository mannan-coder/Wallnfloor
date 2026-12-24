"""Audit editorial identity and topical links on public journal articles.
Structural checks are not proof of expertise, originality or ranking.
"""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
import json
ROOT=Path(__file__).resolve().parents[1]
class Page(HTMLParser):
    def __init__(self):
        super().__init__();self.links=set();self.schemas=[];self.buf=None;self.ids=set()
    def handle_starttag(self,t,attrs):
        a=dict(attrs)
        if a.get('id'):self.ids.add(a['id'])
        if t=='a' and a.get('href'):self.links.add(a['href'])
        if t=='script' and a.get('type')=='application/ld+json':self.buf=[]
    def handle_data(self,d):
        if self.buf is not None:self.buf.append(d)
    def handle_endtag(self,t):
        if t=='script' and self.buf is not None:
            self.schemas.append(json.loads(''.join(self.buf)));self.buf=None
def load(path):
    p=Page();p.feed((ROOT/path).read_text(encoding='utf-8'));return p
def local(h):
    u=urlsplit(h)
    return u.path.lstrip('/') if u.netloc in ('','www.wallnfloor.com','wallnfloor.com') else ''
def main():
    urls=[urlsplit(x.text).path.lstrip('/') or 'index.html' for x in ET.parse(ROOT/'sitemap.xml').getroot().findall('{*}url/{*}loc')]
    articles={x for x in urls if x.startswith('blog-')}
    pages={x:load(x) for x in urls}
    flags=[];details=[]
    for name in sorted(articles):
        p=pages[name];schemas=[s for s in p.schemas if isinstance(s,dict) and s.get('@type')=='BlogPosting']
        if len(schemas)!=1:flags.append([name,'expected one BlogPosting'])
        for s in schemas:
            a=s.get('author',{})
            if not a.get('name') or not a.get('url'):flags.append([name,'missing author identity'])
            if a.get('url'):
                u=urlsplit(a['url']);target=local(a['url'])
                if target not in pages or (u.fragment and u.fragment not in pages[target].ids):flags.append([name,'author target missing'])
            if not s.get('publisher'):flags.append([name,'missing publisher'])
        related=sorted({local(h) for h in p.links}&(articles-{name}))
        incoming=sorted(x for x,q in pages.items() if x!=name and name in {local(h) for h in q.links})
        if not related:flags.append([name,'no related journal link'])
        if not any(x!='blog.html' for x in incoming):flags.append([name,'only journal hub links or orphan'])
        details.append({'article':name,'related_articles':related,'incoming_pages':incoming})
    print(json.dumps({'articles':len(articles),'flags':flags,'details':details,'limitations':'Link presence and author schema only; relevance, actual experience, external reputation and source accuracy require manual review.'},indent=2))
if __name__=='__main__':main()
