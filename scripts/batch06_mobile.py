"""Target Lighthouse findings: correct React image props, use responsive heroes,
keep featured image selection consistent, and avoid shipping the full icon catalog.
No framework replacement or artificial Lighthouse scoring changes."""
from pathlib import Path
from PIL import Image,ImageOps
from collections import Counter
from html import escape,unescape
import re,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'assets'
def read(p):return p.read_text(encoding='utf-8')
def write(p,s):p.write_text(s,encoding='utf-8')
def attr(t,k):
    m=re.search(r'\b'+re.escape(k)+r'\s*=\s*(["\'])(.*?)\1',t,re.I|re.S)
    return unescape(m[2]) if m else ''
def put(t,k,v):
    t=re.sub(r'\s+'+re.escape(k)+r'\s*=\s*(["\']).*?\1','',t,flags=re.I|re.S)
    return re.sub(r'\s*/?>$',lambda m:' '+k+'="'+escape(str(v),quote=True)+'"'+m[0],t)
def variant(q,w):
    p=ROOT/q
    with Image.open(p) as im:
        im=ImageOps.exif_transpose(im)
        if im.width<=w:return None
        name=p.stem+'-'+hashlib.sha256(p.read_bytes()).hexdigest()[:8]+'-'+str(w)+'w.webp'
        out=ASSETS/'responsive'/name
        if not out.exists():
            im.thumbnail((w,10000),Image.Resampling.LANCZOS)
            im=im.convert('RGBA' if 'A' in im.getbands() else 'RGB')
            im.save(out,'WEBP',quality=82,method=5)
        return out.relative_to(ROOT).as_posix() if out.stat().st_size<p.stat().st_size else None
cache={}
def candidates(q):
    if q in cache:return cache[q]
    with Image.open(ROOT/q) as im:w,h=ImageOps.exif_transpose(im).size
    vals=[(x,variant(q,x)) for x in (480,768,1200) if x<w]
    vals=[(x,y) for x,y in vals if y]
    value=(', '.join(f'{y} {x}w' for x,y in vals+[(w,q)]) if vals else '',w,h)
    cache[q]=value;return value
def main():
    counts=Counter();pages=sorted(p for p in ROOT.glob('*.html') if not p.name.startswith('google') and p.name!='404.html')
    for p in pages:
        old=read(p);s=old
        s=s.replace('assets/js/lucide-0.468.0.min.js','assets/js/lucide-site.min.js?v=1')
        s=s.replace('./support.js?v=2','./support.js?v=3')
        s=s.replace('assets/js/blog-featured-daily.js?v=2','assets/js/blog-featured-daily.js?v=3')
        # Only remove duplicate stylesheet within helmet when the exact link already exists in native head.
        head,sep,body=s.partition('</head>')
        urls={attr(x,'href') for x in re.findall(r'<link\b[^>]*>',head,re.I) if attr(x,'rel')=='stylesheet'}
        def helmet(m):
            def duplicate(n):
                if attr(n[0],'rel')=='stylesheet' and attr(n[0],'href') in urls:
                    counts['duplicate_stylesheets_removed']+=1;return ''
                return n[0]
            return re.sub(r'<link\b[^>]*>',duplicate,m[0],flags=re.I)
        s=head+sep+re.sub(r'<helmet\b[^>]*>[\s\S]*?</helmet>',helmet,body,flags=re.I)
        heroes={}
        def img(m):
            tag=m[0];q=attr(tag,'src').split('?')[0];cl=attr(tag,'class');alt=attr(tag,'alt')
            if not q.startswith('assets/') or not (ROOT/q).is_file() or re.search(r'(?:mark-|logo|favicon)',q,re.I) or 'logo' in alt.lower():return tag
            if not re.search(r'\.(?:webp|png|jpe?g)$',q,re.I):return tag
            try:srcset,w,h=candidates(q)
            except (OSError,ValueError):return tag
            if not srcset:return tag
            before=s[max(0,m.start()-250):m.start()]
            # Preserve known card widths; use generous sizes for galleries and hero images.
            if re.search(r'\b(?:subcat-blog-img|related-card-img)\b',cl) or 'blog-card-img-wrapper' in before:
                sizes='(max-width: 540px) calc(100vw - 32px), (max-width: 900px) 46vw, 360px'
            elif 'wf-journal-feature-side' in before:
                sizes='(max-width: 540px) calc(100vw - 32px), 50vw'
            elif 'blog-main-img' in cl or 'wf-editorial-hero' in cl:
                sizes='(max-width: 900px) calc(100vw - 32px), 900px'
            else:sizes='100vw'
            tag=put(put(tag,'srcset',srcset),'sizes',sizes)
            tag=put(put(tag,'width',w),'height',h)
            if attr(tag,'fetchpriority')=='high':heroes[q]=(srcset,sizes)
            counts['responsive_images']+=1
            return tag
        s=re.sub(r'<img\b[^>]*>',img,s,flags=re.I)
        def preload(m):
            t=m[0];q=attr(t,'href')
            if 'data-wf-lcp' in t and q in heroes:
                # Matching responsive preload avoids downloading the original unnecessarily.
                ss,sz=heroes[q];t=put(put(t,'imagesrcset',ss),'imagesizes',sz);counts['responsive_preloads']+=1
            return t
        s=re.sub(r'<link\b[^>]*>',preload,s,flags=re.I)
        if s!=old:write(p,s);counts['pages_updated']+=1
    report={'counts':dict(counts),'responsive_source_images':len(cache),'responsive_variants_total':len(list((ASSETS/'responsive').glob('*.webp')))}
    write(ROOT/'batch06-mobile-assets-report.json',json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__':main()
