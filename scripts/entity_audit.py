"""Check canonical business identity and internal JSON-LD entity references."""
from pathlib import Path
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
import json,re
ROOT=Path(__file__).resolve().parents[1]
ORG='https://www.wallnfloor.com/#organization'
SITE='https://www.wallnfloor.com/#website'
def walk(x):
    if isinstance(x,dict):
        yield x
        for v in x.values():yield from walk(v)
    elif isinstance(x,list):
        for v in x:yield from walk(v)
def main():
    pages={};flags=[];definitions={};refs=[]
    for x in ET.parse(ROOT/'sitemap.xml').getroot().findall('{*}url/{*}loc'):
        path=urlsplit(x.text).path.lstrip('/') or 'index.html'
        raw=(ROOT/path).read_text(encoding='utf-8')
        nodes=[]
        for m in re.finditer(r'<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',raw,re.S|re.I):
            try:nodes.extend(walk(json.loads(m.group(1))))
            except ValueError:flags.append([path,'invalid JSON-LD'])
        pages[path]=nodes
        for n in nodes:
            i=n.get('@id')
            if not isinstance(i,str):continue
            if n.get('@type'):definitions.setdefault(i,[]).append((path,n))
            else:refs.append((path,i))
    for path,i in refs:
        if i.startswith('https://www.wallnfloor.com/') and i not in definitions:flags.append([path,'unresolved entity',i])
    for i in (ORG,SITE):
        if i not in definitions:flags.append(['index.html','missing canonical entity',i])
    fields=('name','url','telephone','email','address','areaServed')
    orgs=definitions.get(ORG,[])
    if orgs:
        base=orgs[0][1]
        for path,n in orgs:
            for k in fields:
                if n.get(k)!=base.get(k):flags.append([path,'business identity mismatch',k])
    calculators=0
    for path,nodes in pages.items():
        if not path.endswith('calculator.html'):continue
        calculators+=1
        apps=[n for n in nodes if n.get('@type')=='WebApplication']
        if len(apps)!=1 or apps[0].get('provider',{}).get('@id')!=ORG:flags.append([path,'calculator provider mismatch'])
    print(json.dumps({'pages':len(pages),'canonical_business_definitions':len(orgs),'entity_ids':len(definitions),'calculators':calculators,'flags':flags,'limitations':'Static consistency only; business details and Google rich result eligibility require independent verification.'},indent=2))
if __name__=='__main__':main()
