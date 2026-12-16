"""Audit original article-body text, exact paragraph reuse and near duplication; no automated authorship or plagiarism claims."""
from pathlib import Path
from collections import Counter, defaultdict
from html.parser import HTMLParser
from itertools import combinations
import re,json,hashlib,unicodedata
ROOT=Path(__file__).resolve().parents[1]
VOID={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
def norm(s):
    return re.sub(r'\s+',' ',unicodedata.normalize('NFKC',s).casefold()).strip()
class Body(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.stack=[];self.body=0;self.skip=0;self.p=0;self.current=[];self.paras=[];self.all=[];self.hero=[]
    def handle_starttag(self,t,attrs):
        a=dict(attrs);cls=set(a.get('class','').split());start='blog-body' in cls
        skip=t in {'script','style','noscript','nav'} or 'wf-editorial-toc' in cls
        if t=='img' and ('wf-editorial-hero' in cls or 'blog-main-img' in cls):
            self.hero.append(a.get('src',''))
        if t in VOID:return
        self.stack.append((t,start,skip))
        self.body+=int(start);self.skip+=int(skip)
        if self.body and not self.skip and t=='p':self.p=1;self.current=[]
    def handle_endtag(self,t):
        if t=='p' and self.p:
            v=norm(' '.join(self.current))
            if v:self.paras.append(v)
            self.p=0
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i][0]==t:
                for _,start,skip in self.stack[i:]:self.body-=int(start);self.skip-=int(skip)
                del self.stack[i:];break
    def handle_data(self,d):
        if self.body and not self.skip:
            self.all.append(d)
            if self.p:self.current.append(d)
docs={};paras=defaultdict(list);hero=defaultdict(list);issues=[]
for f in sorted(ROOT.glob('blog-*.html')):
    p=Body();p.feed(f.read_text(encoding='utf-8'))
    text=norm(' '.join(p.all));words=re.findall(r"\b[\w’'-]+\b",text)
    if not text:issues.append([f.name,'missing article body'])
    for para in p.paras:
        if len(para.split())>=18:paras[para].append(f.name)
    for h in set(p.hero):
        if h:hero[h].append(f.name)
    grams=set(tuple(words[i:i+5]) for i in range(max(0,len(words)-4)))
    docs[f.name]={'words':len(words),'paragraphs':len(p.paras),'grams':grams}
exact=[{'text':v,'pages':names} for v,names in paras.items() if len(names)>1]
near=[]
for (a,x),(b,y) in combinations(docs.items(),2):
    union=x['grams']|y['grams'];sim=len(x['grams']&y['grams'])/len(union) if union else 0
    if sim>=.35:near.append({'a':a,'b':b,'jaccard_5gram':round(sim,3)})
if len(docs)!=34:issues.append(['article count',len(docs)])
report={'articles':len(docs),'article_details':{k:{'words':v['words'],'paragraphs':v['paragraphs']} for k,v in docs.items()},'repeated_long_paragraphs':exact,'near_duplicate_article_pairs':near,'shared_hero_paths':{k:v for k,v in hero.items() if len(v)>1},'issues':issues,'scope':'Internal article body only; excludes shared navigation, fallback and legal boilerplate. Not external plagiarism or human-authorship certification.'}
(ROOT/'final-editorial-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
if issues or near or exact:raise SystemExit(1)
