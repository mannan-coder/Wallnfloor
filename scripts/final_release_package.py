"""Build a public-only Hostinger/Apache release. No deployment or ad activation."""
from pathlib import Path
from urllib.parse import urlsplit, unquote, quote
import xml.etree.ElementTree as ET
import json, re, shutil, subprocess, zipfile, hashlib

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'release-output'
PUBLIC=OUT/'public'
BASE='https://www.wallnfloor.com/'
NS='{http://www.sitemaps.org/schemas/sitemap/0.9}'
sitemap=ET.parse(ROOT/'sitemap.xml')
pages=[]
for elem in sitemap.findall('.//'+NS+'loc'):
    u=urlsplit(elem.text)
    if u.scheme!='https' or u.netloc!='www.wallnfloor.com' or u.query or u.fragment:
        raise ValueError('Noncanonical sitemap URL: '+elem.text)
    p=unquote(u.path.lstrip('/')) or 'index.html'
    if '/' in p or not p.endswith('.html') or p.startswith('preview-'):
        raise ValueError('Unexpected sitemap page: '+p)
    pages.append(p)
if len(set(pages))!=len(pages):
    raise ValueError('Duplicate sitemap URLs')
root_files=set(pages)|{'rss.xml', 'feeds/blog.xml', 'feeds/products.xml', 'feeds/room-ideas.xml', '404.html','.htaccess','ads.txt','robots.txt','llms.txt','sitemap.xml','image-sitemap.xml','favicon.ico','favicon-16.png','favicon-32.png','gtm-config.js','support.js'}
# Linked preview pages remain noindex until editorial sign-off.
root_files.add('room-planner.html')
root_files |= {'interior-ideas.html','idea-warm-modern-living-room.html','idea-minimalist-bedroom.html','idea-rental-home-office.html'}
root_files|={p.name for p in ROOT.glob('google*.html')}
root_files.add('pinterest-4128b.html')
files={ROOT/p for p in root_files}
# Public Markdown representations and MCP discovery endpoints are part of the release.
files.update(p for p in (ROOT/'read').glob('*.markdown') if p.is_file())
for rel in ('mcp.php','.well-known/mcp/server-card.json','llms-full.txt'):
    p=ROOT/rel
    if p.is_file(): files.add(p)
suffixes={'.css','.js','.mjs','.webp','.png','.jpg','.jpeg','.gif','.svg','.ico','.avif','.woff','.woff2','.ttf','.otf','.mp4','.webm','.mp3','.ogg','.json','.txt'}
for folder in ('assets','_ds'):
    for p in (ROOT/folder).rglob('*'):
        if p.is_file() and p.suffix.lower() in suffixes and not any(x.startswith('.') for x in p.relative_to(ROOT).parts) and p.name!='_adherence.oxlintrc.json':
            files.add(p)
# Original uploads contain unused design references. Include only files named by shipped source.
sources=[]
for p in files:
    if not p.is_file():
        raise FileNotFoundError(str(p))
    if p.suffix.lower() in ('.html','.css','.js','.json','.xml','.txt'):
        sources.append(p.read_text(encoding='utf-8',errors='strict'))
source='\n'.join(sources)
for p in (ROOT/'uploads').rglob('*'):
    if p.is_file() and p.suffix.lower() in suffixes|{'.pdf'}:
        rel=p.relative_to(ROOT).as_posix()
        if rel in source or quote(rel,safe='/') in source:
            files.add(p)
if OUT.exists():
    shutil.rmtree(OUT)
PUBLIC.mkdir(parents=True)
for p in sorted(files):
    rel=p.relative_to(ROOT)
    if p.is_symlink():
        raise ValueError('Symlink in package: '+str(rel))
    dst=PUBLIC/rel
    dst.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(p,dst)
# Validate direct local asset and page references in shipped HTML. Ignore unresolved
# runtime expressions here; browser checks must exercise the rendered site.
from html.parser import HTMLParser
from urllib.parse import urljoin
missing=set()
class Refs(HTMLParser):
    def __init__(self,page):
        super().__init__(convert_charrefs=True);self.page=page
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        values=[a.get(key) for key in ('href','src','poster','data-wf-src')]
        for key in ('srcset','imagesrcset'):
            raw=a.get(key) or ''
            if not raw.startswith('data:'):
                values.extend(part.strip().split()[0] for part in raw.split(',') if part.strip())
        for v in values:
            if not v or '{{' in v or v.startswith(('#','data:','mailto:','tel:','javascript:')):continue
            u=urlsplit(urljoin(BASE+self.page,v))
            if u.netloc not in ('www.wallnfloor.com','wallnfloor.com') or u.scheme not in ('https','http'):continue
            q=unquote(u.path.lstrip('/')) or 'index.html'
            if q=='blog-wallpapers-islamabad.html':continue # configured canonical redirect
            if not (PUBLIC/q).is_file():missing.add((self.page,q))
for page in sorted(root_files):
    if page.endswith('.html'):
        Refs(page).feed((PUBLIC/page).read_text(encoding='utf-8'))
report={'sitemap_pages':len(pages),'packaged_files':len(files),'missing_local_references':sorted(missing),'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()}
(OUT/'package-report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
if missing:
    raise SystemExit('Package blocked: missing local references')
archive=OUT/'WallnFloor-production.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in sorted(PUBLIC.rglob('*')):
        if p.is_file():z.write(p,p.relative_to(PUBLIC).as_posix())
(OUT/'SHA256.txt').write_text(hashlib.sha256(archive.read_bytes()).hexdigest()+'  '+archive.name+'\n')
print('Created',archive)
