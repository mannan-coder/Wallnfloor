"""Make the remaining repeated article covers distinct and synchronize their references."""
from pathlib import Path
from html import escape
from PIL import Image
import re, xml.etree.ElementTree as ET
from batch02_import_photos import ROOT,BASE,download
COVERS=[
('blog-waterproof-pvc-wpc-marble.html','blog_pvc_wpc_wall_panels.webp','wf-panels-crop.webp','Warm backlit marble-look wall with vertical wood-look borders and a television',None,None),
('blog-voice-app-curtains.html','blog_smart_motorized_curtains.webp','batch02-living-room-drapery.webp','Spacious living room with large curtained windows and contemporary seating','5998120','https://www.pexels.com/photo/stylish-living-room-in-light-apartment-5998120/'),
]
def attr(tag,key,val):
    pattern=rf'(\b{key}\s*=\s*")[^"]*(")'
    if re.search(pattern,tag,re.I):
        return re.sub(pattern,lambda m:m[1]+escape(str(val),quote=True)+m[2],tag,count=1,flags=re.I)
    return tag[:-1]+f' {key}="{escape(str(val),quote=True)}">'
def change_img(tag,new,alt,w,h):
    for key,val in [('src','assets/'+new),('alt',alt),('width',w),('height',h)]:
        tag=attr(tag,key,val)
    return tag
def main():
    pages=sorted(ROOT.glob('blog-*.html'))+[ROOT/'blog.html']
    data={p:p.read_text(encoding='utf-8') for p in pages}
    xml=ROOT/'image-sitemap.xml';sitemap=xml.read_text(encoding='utf-8')
    staged={};credits=ROOT/'assets'/'batch02-photo-credits.md'
    credit=credits.read_text(encoding='utf-8')
    for page,old,new,alt,pid,source in COVERS:
        path=ROOT/'assets'/new
        if pid and not path.exists():
            raw,(w,h)=download(pid);staged[path]=raw
        else:
            with Image.open(path) as im:w,h=im.size
        target=ROOT/page;s=data[target]
        heroes=list(re.finditer(r'<img\b[^>]*class="(?:[^"]*\s)?blog-main-img(?:\s[^"]*)?"[^>]*>',s,re.I))
        if len(heroes)!=1:raise ValueError(f'{page}: hero count {len(heroes)}')
        m=heroes[0]
        if f'assets/{old}' in m.group():
            newtag=change_img(m.group(),new,alt,w,h)
            if source:
                newtag+=f'\n<p class="wf-hero-credit">Design inspiration, not an installation or motor specification. <a href="{source}" target="_blank" rel="noopener noreferrer">Photo reference: Max Vakhtbovych / Pexels.</a></p>'
            s=s[:m.start()]+newtag+s[m.end():]
        elif f'assets/{new}' not in m.group():raise ValueError(f'{page}: unexpected cover')
        def meta(m):
            tag=m.group()
            if re.search(r'(?:property|name)="(?:og:image|twitter:image)"',tag):
                return attr(tag,'content',BASE+'assets/'+new)
            for key,val in [('og:image:alt',alt),('twitter:image:alt',alt),('og:image:width',w),('og:image:height',h),('og:image:type','image/webp')]:
                if f'"{key}"' in tag:return attr(tag,'content',val)
            return tag
        s=re.sub(r'<meta\b[^>]*>',meta,s,flags=re.I)
        s=re.sub(r'"image"\s*:\s*\[[\s\S]*?\]',lambda m:m.group().replace(BASE+'assets/'+old,BASE+'assets/'+new),s)
        data[target]=s
        for f,html in data.items():
            pattern=r'<a\b[^>]*href="'+re.escape(page)+r'"[^>]*>[\s\S]*?</a>'
            def fix_card(m):
                return re.sub(r'<img\b[^>]*>',lambda i:change_img(i.group(),new,alt,w,h) if 'assets/'+old in i.group() else i.group(),m.group(),count=1)
            data[f]=re.sub(pattern,fix_card,html,flags=re.I)
        blocks=list(re.finditer(r'<url>[\s\S]*?</url>',sitemap))
        match=[m for m in blocks if f'<loc>{BASE}{page}</loc>' in m.group()]
        if len(match)!=1:raise ValueError(f'{page}: image sitemap missing')
        m=match[0];block=m.group().replace(BASE+'assets/'+old,BASE+'assets/'+new)
        if BASE+'assets/'+new not in block:raise ValueError(f'{page}: image sitemap cover missing')
        sitemap=sitemap[:m.start()]+block+sitemap[m.end():]
        if source and new not in credit:
            credit+=f'\n- [{new}]({source}) — Max Vakhtbovych, Pexels License; third-party design reference, not an installation or motor demonstration.\n'
    for f,s in data.items():
        # Synchronize existing image MIME fields and stylesheet cache version.
        s=s.replace('blog-editorial.css?v=1','blog-editorial.css?v=2')
        og=re.search(r'<meta\b[^>]*property="og:image"[^>]*content="([^"]+)"',s,re.I)
        if og and og[1].lower().endswith('.webp'):
            s=re.sub(r'<meta\b[^>]*property="og:image:type"[^>]*>',lambda m:attr(m.group(),'content','image/webp'),s,flags=re.I)
        if s!=f.read_text(encoding='utf-8'):staged[f]=s.encode()
    ET.fromstring(sitemap)
    staged[xml]=sitemap.encode();staged[credits]=credit.encode()
    for f,raw in staged.items():
        if not f.exists() or raw!=f.read_bytes():f.write_bytes(raw)
    print('Synchronized distinct article covers, blog and related cards, schema, image sitemap and social metadata.')
if __name__=='__main__':main()
