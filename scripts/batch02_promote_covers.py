"""Promote visually relevant editorial photographs, retain complementary gallery imagery and credits."""
import json,re,xml.etree.ElementTree as ET
from html import escape
from batch02_journal import ROOT,BASE,attr,set_attr,hero
CONFIG={
'blog-kids-suede-vinyl.html':('batch02-childrens-wall-design.webp','Adult bedroom botanical wallpaper reference: deeper tones and delicate finishes can suit a lower-contact room; select a documented washable finish for children.'),
'blog-office-gym-laminate.html':('batch02-gym-rubber-floor.webp','Office and commercial interior reference: select a separate floor assembly for rolling chairs, circulation and exercise equipment.'),
'blog-customized-3d-wallpapers-living-room-bedroom.html':('batch02-custom-wall-mural.webp','Living room design inspiration: compare the scale and colour of a large botanical pattern with your furniture and lighting.'),
'blog-vinyl-pvc-outdoor.html':('batch02-artificial-grass-terrace.webp','Indoor flooring reference: choose a separate exterior-rated surface and drainage detail beyond the threshold.'),
}
def main():
    sitemap=ROOT/'image-sitemap.xml';xml=sitemap.read_text(encoding='utf-8');staged={}
    for p,(name,gallery_caption) in CONFIG.items():
        f=ROOT/p;s=f.read_text(encoding='utf-8');old=hero(s);new_src='assets/'+name
        if old['src']==new_src:continue
        figure=next((m for m in re.finditer(r'<figure\b[^>]*>[\s\S]*?</figure>',s,re.I) if f'src="{new_src}"' in m[0]),None)
        if not figure:raise ValueError(p+': imported image figure missing')
        img=re.search(r'<img\b[^>]*>',figure[0],re.I)[0]
        new={k:attr(img,k) for k in ('src','alt','width','height')}
        caption=re.search(r'<figcaption\b[^>]*>([\s\S]*?)</figcaption>',figure[0],re.I)[1]
        altgallery='<figure class="wf-editorial-figure"><img '+' '.join(f'{k}="{escape(v,quote=True)}"' for k,v in old.items())+' loading="lazy" decoding="async"><figcaption>'+escape(gallery_caption)+'</figcaption></figure>'
        s=s[:figure.start()]+altgallery+s[figure.end():]
        old_tag=next(m for m in re.finditer(r'<img\b[^>]*>',s,re.I) if 'blog-main-img' in attr(m[0],'class').split() or 'wf-editorial-hero' in attr(m[0],'class').split())
        tag=old_tag[0]
        for k,v in new.items():tag=set_attr(tag,k,v)
        s=s[:old_tag.start()]+tag+s[old_tag.end():]
        # Credit follows the hero container rather than changing its image aspect ratio.
        if 'blog-main-img-box' in s:
            m=re.search(r'(<div\b[^>]*class="[^"]*blog-main-img-box[^"]*"[^>]*>[\s\S]*?</div>)',s,re.I)
            if not m:raise ValueError(p+': hero wrapper')
            s=s[:m.end()]+'<p class="wf-hero-credit">'+caption+'</p>'+s[m.end():]
        else:
            s=re.sub(re.escape(tag),lambda m:m[0]+'<p class="wf-hero-credit">'+caption+'</p>',s,count=1)
        mapping={'og:image':BASE+new_src,'twitter:image':BASE+new_src,'og:image:alt':new['alt'],'twitter:image:alt':new['alt'],'og:image:width':new['width'],'og:image:height':new['height'],'og:image:type':'image/webp'}
        def meta(m):
            key=attr(m[0],'property') or attr(m[0],'name')
            return set_attr(m[0],'content',mapping[key]) if key in mapping else m[0]
        s=re.sub(r'<meta\b[^>]*>',meta,s,flags=re.I)
        def reorder(m):
            j=json.loads(m[2])
            if isinstance(j,dict) and j.get('@type') in ('BlogPosting','Article') and isinstance(j.get('image'),list):
                arr=j['image'];j['image']=list(dict.fromkeys([BASE+new_src]+arr+[BASE+old['src']]))
            elif isinstance(j,dict) and j.get('@type')=='ImageObject' and j.get('contentUrl')==BASE+old['src']:
                j.update(contentUrl=BASE+new_src,url=BASE+new_src,width=int(new['width']),height=int(new['height']))
            else:return m[0]
            return m[1]+'\n'+json.dumps(j,ensure_ascii=False,indent=2)+'\n'+m[3]
        s=re.sub(r'(<script\b[^>]*type="application/ld\+json"[^>]*>)([\s\S]*?)(</script>)',reorder,s,flags=re.I)
        block=next(m for m in re.finditer(r'<url>[\s\S]*?</url>',xml) if f'<loc>{BASE+p}</loc>' in m[0])
        oldurl=BASE+old['src'];newurl=BASE+new_src
        # Reorder only matching image entries without dropping the supporting image.
        b=block[0];b=b.replace(oldurl,'__WF_TEMP_HERO__').replace(newurl,oldurl).replace('__WF_TEMP_HERO__',newurl)
        xml=xml[:block.start()]+b+xml[block.end():]
        staged[f]=s
    ET.fromstring(xml)
    for f,s in staged.items():f.write_text(s,encoding='utf-8')
    sitemap.write_text(xml,encoding='utf-8')
    print(f'Promoted {len(staged)} relevant article cover photographs; credits and gallery retained.')
if __name__=='__main__':main()
