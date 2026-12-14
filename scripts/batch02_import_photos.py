"""One-time, idempotent editorial photo import. Run from repository root.
Requires Pillow. Only fixed, licensed photo URLs are downloaded; no hotlinks.
Existing HTML is changed only after every image has been decoded successfully.
"""
from pathlib import Path
from urllib.request import Request, urlopen
from io import BytesIO
from html import escape
import re, json, xml.etree.ElementTree as ET
from PIL import Image, ImageOps
ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://www.wallnfloor.com/'
# article, existing gallery image, new image, Pexels ID, source page, descriptive alt, caption
PHOTOS = [
('blog-office-gym-laminate.html','cat_flooring.webp','batch02-gym-rubber-floor.webp','8611382','https://www.pexels.com/photo/gym-equipment-on-the-black-rubber-mat-8611382/','Rowing machines arranged on dark gym flooring','Gym flooring reference: verify impact performance, rolling loads and cleaning requirements for the selected material.'),
('blog-vinyl-pvc-outdoor.html','flooring_showcase.webp','batch02-artificial-grass-terrace.webp','34989777','https://www.pexels.com/photo/modern-rooftop-terrace-with-green-turf-34989777/','Rooftop terrace with green artificial turf and outdoor furniture','Terrace design reference: plan drainage, edge fixing and access to the substrate before laying artificial grass.'),
('blog-kids-suede-vinyl.html','wallpaper_showcase_3.webp','batch02-childrens-wall-design.webp','6835044','https://www.pexels.com/photo/a-cozy-nursery-room-with-a-gray-and-white-theme-6835044/','Nursery with a mountain-themed wall design and neutral furniture','Children’s room design inspiration: a mural can create a focal wall; confirm the actual wallcovering material and cleanability with the supplier.'),
('blog-customized-3d-wallpapers-living-room-bedroom.html','wallpaper_showcase_4.webp','batch02-custom-wall-mural.webp','7045860','https://www.pexels.com/photo/modern-apartment-with-wall-mural-and-soft-white-chair-7045860/','Contemporary room with a large forest wall mural and wooden desk','Mural design reference: approve the printed crop at actual wall dimensions and check alignment before installation.'),
('blog-office-outdoor-wooden.html','cat_blinds.webp','batch02-exterior-roller-shutters.webp','19013695','https://www.pexels.com/photo/balcony-doors-covered-with-exterior-roller-blinds-19013695/','Balcony doors with exterior roller shutters and a metal railing','Exterior roller covering reference: distinguish shutter systems from fabric outdoor shades and confirm wind resistance and fitting requirements.'),
]
def download(pid):
    url = f'https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg?auto=compress&cs=tinysrgb&w=1600'
    req = Request(url, headers={'User-Agent':'Mozilla/5.0 (compatible; WallnFloorEditorial/1.0)'})
    with urlopen(req, timeout=45) as r:
        data = r.read(20*1024*1024+1)
    if len(data)>20*1024*1024: raise ValueError('image too large')
    with Image.open(BytesIO(data)) as source:
        img = ImageOps.exif_transpose(source).convert('RGB')
        img.thumbnail((1280, 1280), Image.Resampling.LANCZOS)
        if min(img.size)<450: raise ValueError(f'Image resolution too low: {pid}')
        out = BytesIO(); img.save(out, 'WEBP', quality=83, method=6)
        return out.getvalue(), img.size
def main():
    xmlpath = ROOT/'image-sitemap.xml'
    sitemap = xmlpath.read_text(encoding='utf-8')
    staged = {}; credits = []
    for page,old,new,pid,source,alt,caption in PHOTOS:
        f = ROOT/page; content=f.read_text(encoding='utf-8')
        target=ROOT/'assets'/new
        if target.exists():
            with Image.open(target) as im:
                im.verify()
            with Image.open(target) as im: dims=im.size
            data=target.read_bytes()
        else: data,dims=download(pid)
        if not 0<len(data)<1024*1024: raise ValueError(f'Unexpected image size: {new}')
        w,h=dims
        figure=f'<figure class="wf-editorial-figure wf-editorial-photo"><img src="assets/{new}" alt="{escape(alt,quote=True)}" width="{w}" height="{h}" loading="lazy" decoding="async"><figcaption>{escape(caption)} <a href="{source}" rel="noopener noreferrer" target="_blank">Photo reference</a>.</figcaption></figure>'
        if f'src="assets/{new}"' not in content:
            matches=list(re.finditer(r'<figure\b[^>]*>[\s\S]*?</figure>',content))
            matching=[m for m in matches if f'src="assets/{old}"' in m.group()]
            if len(matching)!=1: raise ValueError(f'Expected one gallery match in {page}, got {len(matching)}')
            m=matching[0]; content=content[:m.start()]+figure+content[m.end():]
            # Only change the article image array, not unrelated card images.
            pattern=r'("image"\s*:\s*\[[\s\S]*?\])'
            def replace_array(m):
                return m.group().replace(BASE+'assets/'+old,BASE+'assets/'+new)
            content,n=re.subn(pattern,replace_array,content)
            if not n or BASE+'assets/'+new not in content: raise ValueError(f'Article schema image missing: {page}')
        blocks=list(re.finditer(r'<url>[\s\S]*?</url>',sitemap))
        matching=[m for m in blocks if f'<loc>{BASE}{page}</loc>' in m.group()]
        if len(matching)!=1: raise ValueError(f'Image sitemap page missing/duplicated: {page}')
        m=matching[0]; block=m.group()
        if BASE+'assets/'+new not in block:
            if BASE+'assets/'+old not in block: raise ValueError(f'Gallery image not in sitemap: {page}')
            block=block.replace(BASE+'assets/'+old,BASE+'assets/'+new)
            sitemap=sitemap[:m.start()]+block+sitemap[m.end():]
        staged[f]=content.encode();staged[target]=data
        credits.append(f'- [{new}]({source}) — editorial design reference, Pexels License. Not a Wall & Floor installation or product endorsement.')
    ET.fromstring(sitemap)
    staged[xmlpath]=sitemap.encode()
    staged[ROOT/'assets'/'batch02-photo-credits.md']=('# Batch 02 editorial photo sources\n\nLicense: https://www.pexels.com/license/ . These images are third-party inspiration, not project portfolio photographs.\n\n'+'\n'.join(credits)+'\n').encode()
    for path,data in staged.items():
        path.write_bytes(data)
    print(f'Imported/verified {len(PHOTOS)} local WebP assets and synchronized article galleries and image sitemap.')
if __name__=='__main__': main()
