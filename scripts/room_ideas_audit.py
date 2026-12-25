"""Check draft room pages, local references and estimate arithmetic."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote, parse_qs
import json, re
root=Path(__file__).resolve().parents[1]
pages=['interior-ideas.html','idea-warm-modern-living-room.html','idea-minimalist-bedroom.html','idea-rental-home-office.html']
class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.main=False; self.links=[]; self.ids=set(); self.duplicates=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='main': self.main=True
        if not self.main: return
        if 'id' in a:
            if a['id'] in self.ids: self.duplicates.append(a['id'])
            self.ids.add(a['id'])
        for k in ('href','src'):
            if k in a: self.links.append(a[k])
    def handle_endtag(self,tag):
        if tag=='main': self.main=False
errors=[]; checked=0
for name in pages:
    source=(root/name).read_text(encoding='utf-8')
    p=Page(); p.feed(source)
    for dup in p.duplicates: errors.append([name,'duplicate id',dup])
    for link in p.links:
        u=urlsplit(link)
        if u.scheme or u.netloc: continue
        checked+=1
        if not u.path:
            if u.fragment and u.fragment not in p.ids: errors.append([name,'missing anchor',link])
        elif not (root/unquote(u.path).lstrip('/')).exists(): errors.append([name,'missing target',link])
        if u.path=='interior-cost-calculator.html' and u.query:
            q=parse_qs(u.query)
            if not all(k in q for k in ('room','length','width','height','style','tenure')): errors.append([name,'incomplete preset',link])
    md=root/'read'/(Path(name).stem+'.markdown')
    if not md.is_file(): errors.append([name,'missing Markdown'])
    for raw in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',source,re.S):
        try: json.loads(raw)
        except ValueError: errors.append([name,'invalid JSON-LD'])
    if name.startswith('idea-'):
        rows=re.findall(r'<tr><td>.*?</td><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td></tr>',source,re.S)
        totals=[0,0]
        for qty,rates,costs in rows:
            q=float(re.match(r'[\d,.]+',qty)[0].replace(',',''))
            nums=lambda s:[float(x.replace(',','')) for x in re.findall(r'[\d,.]+',s)]
            a,b=nums(rates); c,d=nums(costs)
            if abs(q*a-c)>.01 or abs(q*b-d)>.01: errors.append([name,'line arithmetic',qty,rates,costs])
            totals[0]+=c; totals[1]+=d
        if not rows: errors.append([name,'missing budget rows'])
        m=re.search(r'Product total: PKR ([\d,]+)–([\d,]+)',source)
        if not m or [int(x.replace(',','')) for x in m.groups()]!=totals: errors.append([name,'total mismatch',totals])
print(json.dumps({'pages':len(pages),'local_references_checked':checked,'errors':errors},indent=2))
raise SystemExit(bool(errors))
