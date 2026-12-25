"""Review title and heading overlap; Search Console query data is needed to confirm cannibalization."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
from itertools import combinations
import xml.etree.ElementTree as ET
import json,re
ROOT=Path(__file__).resolve().parents[1]
STOP=set('the a an and or for in of to with your how what is are wall floor wallnfloor islamabad rawalpindi pakistan guide ideas'.split())
class Page(HTMLParser):
    def __init__(self):
        super().__init__();self.active=None;self.title=[];self.h1=[]
    def handle_starttag(self,t,a):
        if t in ('title','h1'):self.active=t
    def handle_endtag(self,t):
        if t==self.active:self.active=None
    def handle_data(self,d):
        if self.active:getattr(self,self.active).append(d)
def tokens(s):return set(re.findall(r'[a-z0-9]+',s.lower()))-STOP
def main():
    pages={}
    for x in ET.parse(ROOT/'sitemap.xml').getroot().findall('{*}url/{*}loc'):
        path=urlsplit(x.text).path.lstrip('/') or 'index.html'
        p=Page();p.feed((ROOT/path).read_text(encoding='utf-8'))
        title=' '.join(p.title);heading=' '.join(dict.fromkeys(p.h1))
        intent='informational' if path.startswith('blog-') else 'calculator' if 'calculator' in path else 'other'
        pages[path]={'title':title,'heading':heading,'intent':intent}
    candidates=[]
    for (a,x),(b,y) in combinations(pages.items(),2):
        if x['intent']!=y['intent']:continue
        u,v=tokens(x['title']),tokens(y['title'])
        if len(u&v)>=3 and len(u&v)/len(u|v)>=.65:
            candidates.append({'pages':[a,b],'title_overlap':round(len(u&v)/len(u|v),2),'shared_terms':sorted(u&v)})
    print(json.dumps({'pages':len(pages),'review_candidates':candidates,'inventory':pages,'limitations':'Title overlap is a screening heuristic, not proof of keyword cannibalization. Validate against query/page impressions and clicks in Search Console.'},indent=2))
if __name__=='__main__':main()
