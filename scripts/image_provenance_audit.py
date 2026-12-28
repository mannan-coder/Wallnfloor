"""Inventory image references and exact duplicate files; never infer usage rights."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from collections import defaultdict
import csv, hashlib, json, re, xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
class Images(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs=[]
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=='img' or (tag=='video' and a.get('poster')):
            self.refs.append(a.get('src' if tag=='img' else 'poster',''))
        if tag in ('img','source'):
            self.refs.extend(x.strip().split()[0] for x in a.get('srcset','').split(',') if x.strip())
pages=ET.parse(ROOT/'sitemap.xml').getroot()
uses=defaultdict(set)
external=defaultdict(set)
missing=[]
for loc in pages.findall('{*}url/{*}loc'):
    page=unquote(urlsplit(loc.text).path).lstrip('/') or 'index.html'
    p=ROOT/page
    if not p.is_file(): continue
    parser=Images()
    parser.feed(p.read_text(encoding='utf-8'))
    for ref in filter(None,parser.refs):
        u=urlsplit(ref)
        if u.scheme or u.netloc:
            external[ref].add(page)
            continue
        target=(ROOT/unquote(u.path).lstrip('/')) if u.path.startswith('/') else (p.parent/unquote(u.path))
        target=target.resolve()
        if not target.is_relative_to(ROOT) or not target.is_file():
            missing.append({'page':page,'reference':ref})
            continue
        uses[target.relative_to(ROOT).as_posix()].add(page)
# Inventory CSS image URLs separately: stylesheet references are not proof of page usage.
css_images=defaultdict(set)
css_external=defaultdict(set)
css_missing=[]
for stylesheet in sorted((ROOT/'assets').rglob('*.css')):
    raw=re.sub(r'/\*[\s\S]*?\*/','',stylesheet.read_text(encoding='utf-8',errors='replace'))
    for match in re.finditer(r'url\(\s*([\'"]?)(.*?)\1\s*\)',raw,re.I):
        ref=match.group(2).strip()
        if not ref or ref.startswith(('data:','#')): continue
        u=urlsplit(ref)
        if not re.search(r'\.(?:png|jpe?g|webp|avif|gif|svg|ico|bmp)
for name in sorted(set(uses)|set(css_images)):
    hashes[hashlib.sha256((ROOT/name).read_bytes()).hexdigest()].append(name)
shared_images=sorted(({'path':k,'page_count':len(v),'pages':sorted(v)} for k,v in uses.items() if len(v)>1),key=lambda x:(-x['page_count'],x['path']))
report={'css_images':{k:sorted(v) for k,v in sorted(css_images.items())},'css_external':{k:sorted(v) for k,v in css_external.items()},'css_missing':css_missing,'shared_images':shared_images,'local_images':len(uses),'external_references':{k:sorted(v) for k,v in external.items()},'missing':missing,'exact_duplicate_groups':[v for v in hashes.values() if len(v)>1],'inventory':[{'path':k,'pages':sorted(v),'rights_status':'unverified'} for k,v in sorted(uses.items())],'limitations':'Inventory only; identical bytes do not establish infringement. CSS inventory covers asset stylesheets only; inline styles, responsive derivatives, visual similarity and ownership require separate review. No license is inferred.'}
with (ROOT/'image-rights-review.csv').open('w',encoding='utf-8-sig',newline='') as out:
    writer=csv.writer(out)
    writer.writerow(['image_path','page_count','pages','rights_status','source_or_owner','license_evidence','relevance_review','replacement_required','stylesheet_references'])
    for name in sorted(set(uses)|set(css_images),key=lambda name:(-len(uses.get(name,())),name)):
        refs=uses.get(name,())
        writer.writerow([name,len(refs),' | '.join(sorted(refs)),'unverified','','','','',' | '.join(sorted(css_images.get(name,())))])
print(json.dumps(report,indent=2))
,u.path,re.I): continue
        source=stylesheet.relative_to(ROOT).as_posix()
        if u.scheme or u.netloc:
            css_external[ref].add(source)
            continue
        target=((ROOT/unquote(u.path).lstrip('/')) if u.path.startswith('/') else (stylesheet.parent/unquote(u.path))).resolve()
        if not target.is_relative_to(ROOT) or not target.is_file():
            css_missing.append({'stylesheet':source,'reference':ref})
            continue
        css_images[target.relative_to(ROOT).as_posix()].add(source)
hashes=defaultdict(list)
for name in sorted(uses):
    hashes[hashlib.sha256((ROOT/name).read_bytes()).hexdigest()].append(name)
shared_images=sorted(({'path':k,'page_count':len(v),'pages':sorted(v)} for k,v in uses.items() if len(v)>1),key=lambda x:(-x['page_count'],x['path']))
report={'shared_images':shared_images,'local_images':len(uses),'external_references':{k:sorted(v) for k,v in external.items()},'missing':missing,'exact_duplicate_groups':[v for v in hashes.values() if len(v)>1],'inventory':[{'path':k,'pages':sorted(v),'rights_status':'unverified'} for k,v in sorted(uses.items())],'limitations':'Inventory only; identical bytes do not establish infringement. Responsive derivatives, CSS images, visual similarity and ownership require separate review. No license is inferred.'}
with (ROOT/'image-rights-review.csv').open('w',encoding='utf-8-sig',newline='') as out:
    writer=csv.writer(out)
    writer.writerow(['image_path','page_count','pages','rights_status','source_or_owner','license_evidence','relevance_review','replacement_required'])
    for name, refs in sorted(uses.items(),key=lambda item:(-len(item[1]),item[0])):
        writer.writerow([name,len(refs),' | '.join(sorted(refs)),'unverified','','','',''])
print(json.dumps(report,indent=2))
