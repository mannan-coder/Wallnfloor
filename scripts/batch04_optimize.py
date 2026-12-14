"""Batch 04 conservative, reproducible asset and document optimization.
Preserves original URLs, design templates, calculator scripts and content.
"""
from pathlib import Path
import hashlib, json, re, subprocess, tempfile, urllib.request, urllib.parse, shutil, os
from collections import Counter
from PIL import Image
from html import escape,unescape
ROOT=Path(__file__).resolve().parents[1]
DS=ROOT/'_ds/wall-floor-design-system-f3f6a496-d4b9-4248-9532-ce0106af83b1'
ASSETS=ROOT/'assets'
BASE='https://www.wallnfloor.com/'
CSS_FILES=['tokens/fonts.css','tokens/colors.css','tokens/typography.css','tokens/spacing.css','tokens/base.css','components/ui.css']
def read(p):return p.read_text(encoding='utf-8')
def write(p,s):
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding='utf-8')
def attr(tag,k):
    m=re.search(r'\b'+re.escape(k)+r'\s*=\s*(["\'])(.*?)\1',tag,re.I|re.S)
    return unescape(m[2]) if m else ''
def set_attr(tag,k,v):
    tag=re.sub(r'\s+'+re.escape(k)+r'\s*=\s*(["\']).*?\1','',tag,flags=re.I|re.S)
    return re.sub(r'\s*/?>$',lambda m:' '+k+'="'+escape(str(v),quote=True)+'"'+m[0],tag)
def remove_attr(tag,k):
    return re.sub(r'\s+'+re.escape(k)+r'(?:\s*=\s*(["\']).*?\1)?(?=\s|/?>)','',tag,flags=re.I|re.S)
def sha(data):return hashlib.sha256(data).hexdigest()
def fetch(url):
    req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'})
    with urllib.request.urlopen(req,timeout=60) as r:
        data=r.read(12*1024*1024)
    if not data:raise ValueError(url)
    return data
def local_fonts():
    f=DS/'tokens/fonts.css';s=read(f)
    if 'fonts.googleapis.com' not in s:return 0
    url=re.search(r'@import url\([\'"]([^\'"]+)',s)[1]
    css=fetch(url).decode()
    if '@font-face' not in css:raise ValueError('font CSS missing faces')
    assets=DS/'fonts';assets.mkdir(exist_ok=True)
    sources={}
    def replace(m):
        url=m[1]
        if url not in sources:
            raw=fetch(url)
            if raw[:4]!=b'wOF2':raise ValueError('expected WOFF2 '+url)
            name=sha(raw)[:20]+'.woff2'
            (assets/name).write_bytes(raw);sources[url]=name
        return 'url("../fonts/'+sources[url]+'")'
    css=re.sub(r'url\((https://fonts\.gstatic\.com/[^)]+)\)',replace,css)
    if 'https://' in css:raise ValueError('external font dependency remains')
    licenses={}
    for name in ('cinzel','outfit','plusjakartasans','playfairdisplay'):
        u='https://raw.githubusercontent.com/google/fonts/main/ofl/'+name+'/OFL.txt'
        raw=fetch(u)
        if b'SIL OPEN FONT LICENSE' not in raw:raise ValueError('license '+name)
        (assets/(name+'-OFL.txt')).write_bytes(raw);licenses[name]=u
    write(assets/'sources.json',json.dumps({'source_css':url,'files':sources,'licenses':licenses},indent=2))
    write(f,'/* Locally hosted original Google Fonts; SIL OFL notices in ../fonts. */\n'+css)
    return len(set(sources.values()))
def local_icons():
    dst=ASSETS/'js/lucide-0.468.0.min.js'
    if dst.exists():return dst.stat().st_size
    u='https://unpkg.com/lucide@0.468.0/dist/umd/lucide.min.js'
    raw=fetch(u)
    if len(raw)<10000 or b'createIcons' not in raw:raise ValueError('unexpected icon build')
    dst.write_bytes(raw)
    license=fetch('https://unpkg.com/lucide@0.468.0/LICENSE')
    (ASSETS/'js/lucide-LICENSE.txt').write_bytes(license)
    return len(raw)
def bundle_css():
    chunks=[]
    for name in CSS_FILES:
        p=DS/name;s=read(p)
        def rewrite(m):
            val=m[2]
            if val.startswith(('data:','http:','https:','/','#')):return m[0]
            absolute=(p.parent/val).resolve()
            rel=os.path.relpath(absolute,DS).replace(os.sep,'/')
            return 'url("'+rel+'")'
        s=re.sub(r'url\(\s*(["\']?)([^)"\']+)\1\s*\)',rewrite,s)
        chunks.append('/* '+name+' */\n'+s)
    body=re.sub(r'@import url\([^)]*\);','',read(DS/'styles.css'))
    output='\n'.join(chunks+[body])
    name='styles-batch04-'+sha(output.encode())[:12]+'.css'
    write(DS/name,output)
    return name
def optimize_videos():
    report=[]
    manifest=ASSETS/'performance-media.json'
    previous=json.loads(read(manifest)) if manifest.exists() else {}
    names=['Hero-2.mp4']+sorted(p.name for p in ASSETS.glob('wf-*-video.mp4'))
    for name in names:
        p=ASSETS/name;before=p.stat().st_size
        old=previous.get(name)
        if old and old.get('sha256')==sha(p.read_bytes()):
            report.append(old);continue
        probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
        src=next(x for x in probe['streams'] if x['codec_type']=='video')
        # Decorative backgrounds are silent. Preserve aspect ratio and duration, capped at 1080 pixels wide.
        tmp=p.with_suffix('.tmp.mp4')
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(p),'-map','0:v:0','-vf',"scale='min(1080,iw)':-2,fps=24",'-c:v','libx264','-preset','medium','-crf','25','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(tmp)],check=True)
        out=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(tmp)]))
        duration=float(src.get('duration') or probe['format']['duration']);actual=float(out['format']['duration'])
        if abs(duration-actual)>.15:raise ValueError('duration changed '+name)
        if tmp.stat().st_size<before*.92:tmp.replace(p)
        else:tmp.unlink()
        report.append({'file':name,'before':before,'after':p.stat().st_size,'original_width':src['width'],'duration_seconds':duration,'sha256':sha(p.read_bytes())})
    write(manifest,json.dumps({r['file']:r for r in report},indent=2))
    return report
def variant(src,w):
    p=ROOT/src
    if not p.is_file():return None
    with Image.open(p) as im:
        if im.width<=w:return None
        # Width-only resize keeps the original aspect and composition.
        out=ASSETS/'responsive'/f'{p.stem}-{sha(p.read_bytes())[:8]}-{w}w.webp'
        if not out.exists():
            out.parent.mkdir(exist_ok=True)
            im=im.convert('RGB');im.thumbnail((w,10000),Image.Resampling.LANCZOS)
            im.save(out,'WEBP',quality=82,method=5)
        if out.stat().st_size>=p.stat().st_size:return None
        return out.relative_to(ROOT).as_posix()
def home_media(s):
    if 'data-wf-motion' in s:return s
    s,n=re.subn(r'<script>\s*\(function\(\)\s*\{\s*function playHeroVideo\(\)[\s\S]*?</script>','',s,count=1)
    assert n==1,'hero legacy interval missing'
    def video(m):
        tag=m[1]
        tag=remove_attr(tag,'autoplay');tag=set_attr(tag,'preload','none');tag=set_attr(tag,'data-wf-motion','true')
        inside=re.sub(r'(<source\b[^>]*?)\bsrc="([^"]+)"',r'\1data-wf-src="\2"',m[2])
        return tag+inside+m[3]
    s,n=re.subn(r'(<video\b[^>]*>)([\s\S]*?)(</video>)',video,s,flags=re.I)
    assert n==9,n
    s,n=re.subn(r'(setVideoRef = \(el\) => \{)[\s\S]*?(?=\n  registerCatVideo\(id\))',r'\1 this._videoEl = el; };\n',s,count=1)
    assert n==1
    s,n=re.subn(r'if \(vid\) \{\s*try \{ vid\.load\(\); const p = vid\.play\(\); if \(p && p\.catch\) p\.catch\(\(\) => \{\}\); \} catch \(e\) \{\}\s*\}','',s,count=1)
    assert n==1
    s,n=re.subn(r'if \(this\.state\.revealed\[id\]\) \{\s*try \{ const p = el\.play\(\); if \(p && p\.catch\) p\.catch\(\(\) => \{\}\); \} catch \(e\) \{\}\s*\}','',s,count=1)
    assert n==1
    s=s.replace('<section id="top"','<section id="top"',1)
    end=s.index('</video>',s.index('<section id="top"'))+len('</video>')
    s=s[:end]+'<button type="button" id="wf-motion-toggle" aria-pressed="false">Play background motion</button>'+s[end:]
    return s.replace('</head>','<script src="assets/js/homepage-motion.js?v=1" defer></script>\n<link rel="stylesheet" href="assets/css/homepage-motion.css?v=1">\n</head>',1)
def optimize_page(p,bundle):
    s=read(p);before=len(s.encode());counts=Counter()
    # Consolidate design styles in both native head and runtime helmet; keep only one link per region.
    def bundle_region(region):
        found=False
        def replace(m):
            nonlocal found
            tag=m[0];href=attr(tag,'href').split('?')[0]
            if not href.startswith('_ds/') or not any(href.endswith('/'+x) for x in CSS_FILES+['styles.css']) and not re.search(r'/styles-batch04-[a-f0-9]+\.css$',href):return tag
            counts['design_links_removed']+=1
            if found:return ''
            found=True
            return '<link rel="stylesheet" href="'+(DS/ bundle).relative_to(ROOT).as_posix()+'">'
        return re.sub(r'<link\b[^>]*>',replace,region,flags=re.I)
    head,sep,body=s.partition('</head>')
    if not sep:return s,counts
    head=bundle_region(head)
    body=re.sub(r'<helmet\b[^>]*>[\s\S]*?</helmet>',lambda m:bundle_region(m[0]),body,flags=re.I)
    s=head+sep+body
    s=s.replace('https://unpkg.com/lucide@latest/dist/umd/lucide.min.js','assets/js/lucide-0.468.0.min.js')
    s=re.sub(r'<link\b[^>]*rel="preconnect"[^>]*href="https://(?:fonts\.googleapis\.com|fonts\.gstatic\.com|unpkg\.com)"[^>]*>\s*','',s,flags=re.I)
    # The static hero is first non-brand image on all non-journal-listing pages.
    hero=None;seen=False
    def img(m):
        nonlocal hero,seen
        tag=m[0];src=attr(tag,'src');q=src.split('?')[0];alt=attr(tag,'alt');cl=attr(tag,'class')
        if not q.startswith('assets/') or not (ROOT/q).is_file():return tag
        tag=set_attr(tag,'decoding','async')
        brand=bool(re.search(r'(?:mark-|logo|favicon)',q,re.I) or 'logo' in alt.lower())
        if brand:
            tag=remove_attr(tag,'fetchpriority')
            return tag
        if not seen and p.name!='index.html':
            seen=True;hero=q
            tag=set_attr(tag,'loading','eager');tag=set_attr(tag,'fetchpriority','high');counts['priority_images']+=1
        elif 'blog-main-img' not in cl:
            tag=remove_attr(tag,'fetchpriority');tag=set_attr(tag,'loading','lazy')
        try:
            with Image.open(ROOT/q) as im:
                w,h=im.size
            # Use true source dimensions, except intentionally sized inline icons.
            if w>100 and h>100:tag=set_attr(set_attr(tag,'width',w),'height',h)
        except (OSError,ValueError):return tag
        if re.search(r'\b(?:subcat-blog-img|related-card-img)\b',cl) or ('blog-card-img-wrapper' in s[max(0,m.start()-130):m.start()]):
            candidates=[(x,variant(q,x)) for x in (480,768)]
            candidates=[(x,y) for x,y in candidates if y]
            if candidates:
                tag=set_attr(tag,'srcset',', '.join(f'{y} {x}w' for x,y in candidates)+f', {q} {w}w')
                tag=set_attr(tag,'sizes','(max-width: 540px) calc(100vw - 32px), (max-width: 900px) 46vw, 360px')
                counts['responsive_images']+=1
        return tag
    s=re.sub(r'<img\b[^>]*>',img,s,flags=re.I)
    if p.name=='index.html':
        s=home_media(s);hero='assets/Hero-2-poster.webp'
    if hero and p.name!='blog.html':
        s=re.sub(r'<link\b[^>]*data-wf-lcp[^>]*>\s*','',s,flags=re.I)
        s=s.replace('</head>','<link rel="preload" as="image" href="'+hero+'" fetchpriority="high" data-wf-lcp="true">\n</head>',1)
    counts['before_html_bytes']=before;counts['after_html_bytes']=len(s.encode())
    return s,counts
def main():
    fonts=local_fonts();icons=local_icons();bundle=bundle_css();videos=optimize_videos()
    totals=Counter();changed=0
    for p in sorted(ROOT.glob('*.html')):
        if p.name.startswith('google') or p.name=='404.html':continue
        s,c=optimize_page(p,bundle);totals.update(c)
        if s!=read(p):write(p,s);changed+=1
    # Restrict large media cache to revalidation-friendly max-age since URLs remain unchanged.
    ht=ROOT/'.htaccess';s=read(ht)
    if '# Batch 04 media caching' not in s:
        s+='\n# Batch 04 media caching; no immutable directive for mutable URLs.\n<IfModule mod_headers.c>\n    <FilesMatch "\\.(mp4|mp3|woff2)$">\n        Header set Cache-Control "public, max-age=604800"\n    </FilesMatch>\n    <FilesMatch "^styles-batch04-[a-f0-9]+\\.css$">\n        Header set Cache-Control "public, max-age=31536000, immutable"\n    </FilesMatch>\n</IfModule>\n<IfModule mod_brotli.c>\n    AddOutputFilterByType BROTLI_COMPRESS text/html text/plain text/xml text/css application/javascript application/json image/svg+xml\n</IfModule>\n'
        write(ht,s)
    report={'changed_pages':changed,'design_bundle':bundle,'local_font_files':fonts,'local_icon_bytes':icons,'video_files':videos,'video_bytes_before':sum(v['before'] for v in videos),'video_bytes_after':sum(v['after'] for v in videos),'responsive_variants':len(list((ASSETS/'responsive').glob('*.webp'))),'totals':dict(totals)}
    write(ROOT/'batch04-assets-report.json',json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__':main()
