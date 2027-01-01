"""Batch 03: idempotent, source-aware SEO migration and site-wide acceptance.
Run from repository root (or anywhere). --apply writes the reviewed metadata,
internal planning links and XML sitemaps; default mode only audits. Never changes URLs.
"""
from pathlib import Path
from html import escape, unescape
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote, quote, urljoin
from collections import Counter, deque
from datetime import date
import argparse, json, re, xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
BASE='https://www.wallnfloor.com/'
NS='http://www.sitemaps.org/schemas/sitemap/0.9'
IMG='http://www.google.com/schemas/sitemap-image/1.1'
ET.register_namespace('',NS);ET.register_namespace('image',IMG)
CSS='<link rel="stylesheet" href="assets/css/seo-planning.css?v=1">'
MANIFEST=json.loads((ROOT/'scripts/seo-content/page-intents.json').read_text(encoding='utf-8'))
PRODUCTS={}
for parent,group in MANIFEST['groups'].items():
    for slug,topic,desc in group['pages']:
        PRODUCTS[slug+'.html']={'topic':topic,'title':topic+' in Islamabad & Rawalpindi','description':desc+' Available for projects in Islamabad and Rawalpindi.','parent':parent+'.html','calculator':group['calculator']+'.html','pillar':group['pillar']+'.html','intent':'commercial service' if parent=='turnkey-interior-works' else 'commercial product'}
SPECIAL={p+'.html':{'title':t,'description':d,'topic':t.split(' | ')[0],'intent':'estimation tool' if p.endswith('-calculator') else 'business information'} for p,(t,d) in MANIFEST['special'].items()}
EXCLUDED={'404.html','pinterest-4128b.html'} | {p.name for p in ROOT.glob('google*.html')} | {p.name for p in ROOT.glob('preview-*.html')}
DRAFTS={'interior-ideas.html','idea-warm-modern-living-room.html','idea-minimalist-bedroom.html','idea-rental-home-office.html'}
DRAFTS.add('room-planner.html')
EXCLUDED |= {p for p in DRAFTS if re.search(r'<meta name="robots" content="noindex', (ROOT/p).read_text(encoding='utf-8'))}
SITE={p.name for p in ROOT.glob('*.html')}-EXCLUDED
def canonical(p):return BASE+('' if p=='index.html' else p)
def plain(s):return re.sub(r'\s+',' ',unescape(re.sub(r'<[^>]*>',' ',s))).strip()
def attr(tag,key):
    m=re.search(r'\b'+re.escape(key)+r'\s*=\s*(["\'])(.*?)\1',tag,re.I|re.S)
    return unescape(m[2]) if m else ''
def tag_attr(tag,key,val):
    m=re.search(r'(\b'+re.escape(key)+r'\s*=\s*)(["\']).*?\2',tag,re.I|re.S)
    encoded=escape(str(val),quote=True)
    if m:return tag[:m.start()]+m[1]+'"'+encoded+'"'+tag[m.end():]
    return re.sub(r'\s*/?>$',lambda m:' '+key+'="'+encoded+'"'+m[0],tag)
def schema_tags(s):
    return list(re.finditer(r'(<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>)([\s\S]*?)(</script\s*>)',s,re.I))
def schema_markup(j):
    return '<script type="application/ld+json">\n'+json.dumps(j,ensure_ascii=False,indent=2).replace('</','<\\/')+'\n</script>'
def extract_head(s):
    return s.split('</head>',1)[0]
def meta(s,key):
    for m in re.finditer(r'<meta\b[^>]*>',extract_head(s),re.I):
        if (attr(m[0],'name') or attr(m[0],'property')).lower()==key:return attr(m[0],'content')
    return ''
def title(s):
    m=re.search(r'<title\b[^>]*>([\s\S]*?)</title>',extract_head(s),re.I)
    return plain(m[1]) if m else ''
def put_meta(s,key,value,kind='name'):
    head,sep,rest=s.partition('</head>')
    if not sep:raise ValueError('head missing')
    used=False
    def f(m):
        nonlocal used
        tag=m[0]
        if (attr(tag,'name') or attr(tag,'property')).lower()!=key:return tag
        if used:return ''
        used=True
        return f'<meta {kind}="{key}" content="{escape(value,quote=True)}" />'
    head=re.sub(r'<meta\b[^>]*>',f,head,flags=re.I)
    if not used:head+=f'\n<meta {kind}="{key}" content="{escape(value,quote=True)}" />\n'
    return head+sep+rest
def put_canonical(s,url):
    head,sep,rest=s.partition('</head>')
    seen=False
    def f(m):
        nonlocal seen
        if 'canonical' not in attr(m[0],'rel').lower().split():return m[0]
        if seen:return ''
        seen=True;return '<link rel="canonical" href="'+url+'" />'
    head=re.sub(r'<link\b[^>]*>',f,head,flags=re.I)
    if not seen:head+='\n<link rel="canonical" href="'+url+'" />\n'
    return head+sep+rest
def pathname(u):
    if not u or any(x in u for x in ('{{','}}','<%')):return None
    try:v=urlsplit(u)
    except ValueError:return None
    if v.scheme not in ('','http','https'):return None
    if v.netloc and v.netloc.lower() not in ('wallnfloor.com','www.wallnfloor.com'):return None
    p=unquote(v.path).lstrip('/')
    if not p:return 'index.html' if v.netloc or u.startswith('/') else None
    if p.startswith('./'):p=p[2:]
    if p=='index.html':return p
    return p
class Page(HTMLParser):
    def __init__(self,s):
        super().__init__(convert_charrefs=True)
        self.noscript=0;self.helmet=0;self.h1=0;self.h1_text=[];self.in_h1=False
        self.images=[];self.posters=[];self.links=[];self.ids=[];self.heading=[];self.text=[];self.ignore=0;self.feed(s)
    def handle_starttag(self,t,attrs):
        a=dict(attrs)
        if t=='noscript':self.noscript+=1
        if t=='helmet':self.helmet+=1
        if self.noscript or self.helmet:return
        if t in ('script','style'):self.ignore+=1;return
        if self.ignore:return
        if t=='h1':self.h1+=1;self.in_h1=True
        if t in ('h1','h2','h3','h4','h5','h6'):self.heading.append(int(t[1]))
        if a.get('id'):self.ids.append(a['id'])
        if t=='a' and a.get('href'):self.links.append(a['href'])
        if t=='img':self.images.append(a)
        if t=='video' and a.get('poster'):self.posters.append(a['poster'])
        if t in ('script','link','source','iframe') and (a.get('src') or a.get('href')):self.links.append(a.get('src') or a.get('href'))
    def handle_endtag(self,t):
        if t=='noscript':self.noscript=max(0,self.noscript-1)
        if t=='helmet':self.helmet=max(0,self.helmet-1)
        if t in ('script','style'):self.ignore=max(0,self.ignore-1)
        if t=='h1':self.in_h1=False
    def handle_data(self,d):
        if not(self.noscript or self.helmet or self.ignore):
            self.text.append(d)
            if self.in_h1:self.h1_text.append(d)
def content_images(page,p):
    found=[]
    for a in page.images:
        q=pathname(a.get('src',''))
        if not q or not (ROOT/q).is_file() or not re.search(r'\.(?:webp|jpg|jpeg|png|gif|avif)$',q,re.I):continue
        if re.search(r'(^|/)(?:mark-|logo|favicon)',q,re.I) or 'logo' in a.get('alt','').lower():continue
        cl=a.get('class','')
        if 'related-card-img' in cl or 'subcat-blog-img' in cl:continue
        if q not in found:found.append(q)
    for u in page.posters:
        q=pathname(u)
        if q and (ROOT/q).is_file() and q not in found:found.append(q)
    return found
def social_image(s,p,page):
    old=pathname(meta(s,'og:image'))
    candidates=content_images(page,p)
    if p.startswith('blog-') and old and old in candidates:return old
    if old and old in candidates:return old
    if p=='index.html' and 'assets/room-classic.webp' in candidates:return 'assets/room-classic.webp'
    return candidates[0] if candidates else old
def org():
    # Existing contact page explicitly lists this address, number and opening hours.
    # Omit unsupported exact stock/price offers, conflicting coordinates and unverified wider coverage.
    return {'@context':'https://schema.org','@type':['LocalBusiness','HomeAndConstructionBusiness'],'@id':BASE+'#organization','name':'Wall & Floor Home Interior','url':BASE,'logo':BASE+'assets/mark-light.webp','image':BASE+'assets/mark-light.webp','telephone':'+923002444460','email':'info@wallnfloor.com','address':{'@type':'PostalAddress','streetAddress':'Shop # 1, Ashraf Plaza, Opposite Meezan Bank, Adyala Road','addressLocality':'Rawalpindi','addressRegion':'Punjab','addressCountry':'PK','postalCode':'46000'},'areaServed':[{'@type':'City','name':'Rawalpindi'},{'@type':'City','name':'Islamabad'}],'openingHoursSpecification':[{'@type':'OpeningHoursSpecification','dayOfWeek':['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'],'opens':'09:00','closes':'21:00'}],'sameAs':['https://www.facebook.com/wallnfloor16/','https://www.instagram.com/wallnfloor_lnterior/','https://www.linkedin.com/company/wallnfloor']}
def crumbs(p,r):
    items=[('Home',BASE)]
    if p in PRODUCTS and r['parent']!=p:items.append((PRODUCTS[r['parent']]['topic'],canonical(r['parent'])))
    elif p.startswith('blog-'):items.append(('Interior design journal',BASE+'blog.html'))
    if p!='index.html':items.append((r['topic'],canonical(p)))
    return items
def breadcrumb_schema(p,r):
    return {'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':n,'item':u} for i,(n,u) in enumerate(crumbs(p,r),1)]}
def product_planning(s,p,r):
    # Real navigation in the source, not a hidden keyword block.
    s=re.sub(r'<!-- wf-seo-planning-start -->[\s\S]*?<!-- wf-seo-planning-end -->\s*','',s)
    b=[]
    for n,u in crumbs(p,r):
        target=pathname(u)
        b.append(f'<a href="{escape("./" if target=="index.html" else target,quote=True)}">{escape(n)}</a>' if u!=canonical(p) else f'<span aria-current="page">{escape(n)}</span>')
    parent=r['parent'];calc=r['calculator'];pillar=r['pillar']
    parent_text=PRODUCTS[parent]['topic']
    intro=(f'Explore the wider <a href="{parent}">{escape(parent_text.lower())} collection</a> or ' if p!=parent else 'Compare the available options on this page or ')
    intro+=f'use the <a href="{calc}">{escape(SPECIAL[calc]["topic"].replace(" Pakistan","").lower())}</a> to plan quantities and an indicative budget.'
    guide=f'Read our <a href="{pillar}">{escape(title((ROOT/pillar).read_text(encoding="utf-8")))}</a> for practical design and material advice before requesting a measured quotation.'
    section='<section class="wf-seo-planning" aria-label="Material planning and related advice"><nav aria-label="Material breadcrumb" class="wf-seo-breadcrumb">'+'<span aria-hidden="true"> / </span>'.join(b)+'</nav><h2>Plan your selection</h2><p>'+intro+'</p><p>'+guide+'</p><a class="wf-seo-contact" href="contact-us.html">Discuss samples and installation in Islamabad or Rawalpindi</a></section>'
    m=re.search(r'<div\b[^>]*class="[^"]*\bsubcat-related-blogs\b[^"]*"[^>]*>',s)
    if not m:m=re.search(r'<footer\b[^>]*>',s)
    if not m:raise ValueError(p+': planning insertion point missing')
    s=s[:m.start()]+'<!-- wf-seo-planning-start -->'+section+'<!-- wf-seo-planning-end -->\n'+s[m.start():]
    return s if CSS in s else s.replace('</head>',CSS+'\n</head>',1)
def patch_schema(s,p,r,image,visible):
    seen_org=False;seen_page=False;seen_crumb=False
    def change(m):
        nonlocal seen_org,seen_page,seen_crumb
        j=json.loads(m[2]);kind=j.get('@type') if isinstance(j,dict) else None
        if kind=='LocalBusiness' or isinstance(kind,list) and 'LocalBusiness' in kind:
            if seen_org:return ''
            seen_org=True;return schema_markup(org())
        if kind in ('WebPage','CollectionPage','ContactPage','AboutPage'):
            seen_page=True
            j.update(name=r['title'],description=r['description'],url=canonical(p))
            if kind in ('WebPage','CollectionPage'):j['@id']=canonical(p)+'#webpage'
            j.setdefault('isPartOf',{'@id':BASE+'#website'})
            j.setdefault('inLanguage','en-PK')
            if image:j['primaryImageOfPage']={'@type':'ImageObject','url':BASE+image}
            return schema_markup(j)
        if kind=='BreadcrumbList':
            if seen_crumb or p=='index.html':return ''
            seen_crumb=True
            # Product breadcrumb is visible in the newly added navigation; blog category is already linked.
            if p in PRODUCTS or p.startswith('blog-'):return schema_markup(breadcrumb_schema(p,r))
            return m[0]
        if kind in ('BlogPosting','Article'):
            j['headline']=r['title'];j['description']=r['description']
            j['mainEntityOfPage']={'@type':'WebPage','@id':canonical(p)+'#webpage'}
            if 'url' in j:j['url']=canonical(p)
            return schema_markup(j)
        if kind=='FAQPage':
            # Keep only questions and answers supported by visible source text.
            # This business is not eligible for Google's usual FAQ-rich-result categories.
            hay=plain(visible).casefold()
            good=[]
            for q in j.get('mainEntity',[]):
                name=plain(str(q.get('name',''))).casefold();answer=plain(str(q.get('acceptedAnswer',{}).get('text',''))).casefold()
                if name and answer and name in hay and answer in hay:good.append(q)
            if not good:return ''
            j['mainEntity']=good
            return schema_markup(j)
        return m[0]
    s=re.sub(r'(<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>)([\s\S]*?)(</script\s*>)',change,s,flags=re.I)
    add=[]
    if not seen_org and p in PRODUCTS:add.append(org())
    if not seen_page:
        k='CollectionPage' if p in MANIFEST['groups'] or p=='blog.html' else 'WebPage'
        if p.removesuffix('.html') in MANIFEST['groups']:k='CollectionPage'
        j={'@context':'https://schema.org','@type':k,'@id':canonical(p)+'#webpage','url':canonical(p),'name':r['title'],'description':r['description'],'inLanguage':'en-PK','isPartOf':{'@id':BASE+'#website'},'publisher':{'@id':BASE+'#organization'}}
        if image:j['primaryImageOfPage']={'@type':'ImageObject','url':BASE+image}
        add.append(j)
    if not seen_crumb and p in PRODUCTS:add.append(breadcrumb_schema(p,r))
    if add:s=s.replace('</head>','\n'.join(schema_markup(x) for x in add)+'\n</head>',1)
    return s
def record(p,s):
    if p in PRODUCTS:return dict(PRODUCTS[p])
    if p in SPECIAL:return dict(SPECIAL[p])
    if p in DRAFTS or p in {'idea-luxury-tv-lounge.html','idea-modern-dining-room.html','idea-kids-bedroom.html','idea-executive-office.html','idea-modern-apartment.html','idea-premium-reception.html'}:
        return {'title':title(s),'description':meta(s,'description'),'topic':title(s),'intent':'room design guidance'}
    if p in {'turnkey-products.html','wall-cushioning.html','pvc-folding-doors.html','ss-metallic-gold-strips.html','beveled-glass.html','artificial-hedge-tiles.html','acrylic-mirror-tiles.html','artificial-planters.html','contemporary-furniture.html','sensor-profile-lights.html','landscaping.html'}:
        return {'title':title(s),'description':meta(s,'description'),'topic':title(s),'intent':'commercial collection' if p=='turnkey-products.html' else 'commercial product or service'}
    if p=='zain-ashraf.html':
        return {'title':title(s),'description':meta(s,'description'),'topic':title(s),'intent':'business owner profile'}
    if p=='blog.html' or p.startswith('blog-'):return {'title':title(s),'description':meta(s,'description'),'topic':title(s),'intent':'informational journal'}
    if p in {'compare-interior-quotes.html','guide-standards.html','room-measurement-guide.html','faq.html','cookie-policy.html','disclaimer.html','gallery.html','editorial-policy.html'}:
        return {'title':title(s),'description':meta(s,'description'),'topic':title(s),'intent':'public information and buyer guidance'}
    raise ValueError('Unmapped indexable page '+p)
def update(p,s,r):
    url=canonical(p)
    h,sep,rest=s.partition('</head>')
    h=re.sub(r'<title\b[^>]*>[\s\S]*?</title>',lambda _: '<title>'+escape(r['title'])+'</title>',h,count=1,flags=re.I)
    if not re.search(r'<title\b',h,re.I):h+='<title>'+escape(r['title'])+'</title>'
    s=h+sep+rest
    s=put_canonical(s,url)
    for key,value in [('description',r['description']),('robots','index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1'),('twitter:title',r['title']),('twitter:description',r['description'])]:s=put_meta(s,key,value)
    for key,value in [('og:title',r['title']),('og:description',r['description']),('og:url',url),('og:locale','en_PK')]:s=put_meta(s,key,value,'property')
    page=Page(s);image=social_image(s,p,page)
    if image:
        old=pathname(meta(s,'og:image'))
        s=put_meta(s,'og:image',BASE+image,'property')
        s=put_meta(s,'twitter:image',BASE+image)
        im=next((a for a in page.images if pathname(a.get('src',''))==image),{})
        if im.get('alt'):
            s=put_meta(s,'og:image:alt',im['alt'],'property');s=put_meta(s,'twitter:image:alt',im['alt'])
        # Update dimensions only when actually provided; remove stale dimensions otherwise.
        for key in ('width','height'):
            prop='og:image:'+key
            if re.fullmatch(r'[1-9]\d*',im.get(key,'') or ''):s=put_meta(s,prop,im[key],'property')
            elif old!=image:s=re.sub(r'<meta\b[^>]*property="'+prop+r'"[^>]*>\s*','',s,flags=re.I)
        typ={'.webp':'image/webp','.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.gif':'image/gif','.avif':'image/avif'}.get(Path(image).suffix.lower())
        if typ:s=put_meta(s,'og:image:type',typ,'property')
    # Existing noscript summary remains truthful and consistent with metadata.
    if p in PRODUCTS:
        s=re.sub(r'(<noscript\b[^>]*>\s*<div[^>]*>\s*<h1\b[^>]*>)[\s\S]*?(</h1>\s*<p\b[^>]*>)[\s\S]*?(</p>)',lambda m:m[1]+escape(r['topic'])+m[2]+escape(r['description'])+m[3],s,count=1,flags=re.I)
        s=product_planning(s,p,r)
    # Check no unsupported claims in FAQ schema against actual visible text.
    visible=' '.join(Page(s).text)
    return patch_schema(s,p,r,image,visible)
def xml_write(path,root):
    ET.indent(root,space='  ')
    path.write_bytes(ET.tostring(root,encoding='utf-8',xml_declaration=True)+b'\n')
def sitemaps(pages,changed):
    path=ROOT/'sitemap.xml';old={}
    if path.exists():
        for e in ET.parse(path).getroot().findall('{'+NS+'}url'):
            old[e.findtext('{'+NS+'}loc')]=e.findtext('{'+NS+'}lastmod')
    root=ET.Element('{'+NS+'}urlset');images=ET.Element('{'+NS+'}urlset')
    for p in sorted(pages,key=lambda p:(p!='index.html',p)):
        u=canonical(p);node=ET.SubElement(root,'{'+NS+'}url');ET.SubElement(node,'{'+NS+'}loc').text=u
        dt=date.today().isoformat() if p in changed else old.get(u)
        if dt and re.fullmatch(r'\d{4}-\d{2}-\d{2}',dt):ET.SubElement(node,'{'+NS+'}lastmod').text=dt
        raw=pages[p];names=content_images(Page(raw),p)
        # Lead with the actual social/hero image when it is content rather than branding.
        social=pathname(meta(raw,'og:image'))
        if social in names:names=[social]+[q for q in names if q!=social]
        if names:
            im=ET.SubElement(images,'{'+NS+'}url');ET.SubElement(im,'{'+NS+'}loc').text=u
            for q in names:
                x=ET.SubElement(im,'{'+IMG+'}image');ET.SubElement(x,'{'+IMG+'}loc').text=BASE+quote(q,safe='/')
    xml_write(path,root);xml_write(ROOT/'image-sitemap.xml',images)
def audit(pages,records):
    errors=[];warnings=[];graph={};report=[];alltitles=Counter();alldesc=Counter();image_total=0;schemas_total=0;broken=[];missing_alt=[];heading_issues=[];planning_links=0
    for p,s in pages.items():
        page=Page(s);h=extract_head(s);t=title(s);d=meta(s,'description');r=records[p];alltitles[t.casefold()]+=1;alldesc[d.casefold()]+=1
        canon=[attr(m[0],'href') for m in re.finditer(r'<link\b[^>]*>',h,re.I) if 'canonical' in attr(m[0],'rel').lower().split()]
        if canon!=[canonical(p)]:errors.append([p,'canonical',canon])
        if not t or not d:errors.append([p,'missing title/description'])
        if 'noindex' in meta(s,'robots').lower():errors.append([p,'unexpected noindex'])
        if page.h1!=1:heading_issues.append([p,page.h1]);warnings.append([p,'visible source H1 count',page.h1])
        if len(t)>90 or len(d)>190:warnings.append([p,'long title or description',len(t),len(d)])
        if meta(s,'og:title')!=t or meta(s,'twitter:title')!=t or meta(s,'og:description')!=d or meta(s,'twitter:description')!=d:errors.append([p,'social metadata mismatch'])
        js=[]
        for m in schema_tags(s):
            try:js.append(json.loads(m[2]))
            except ValueError as exc:errors.append([p,'JSON-LD',str(exc)])
        if not js:errors.append([p,'no JSON-LD'])
        schemas_total+=len(js)
        for a in page.images:
            src=a.get('src','');q=pathname(src)
            if q and not (ROOT/q).is_file():broken.append([p,src])
            if 'alt' not in a:missing_alt.append([p,src])
        image_total+=len(page.images)
        out=set()
        for u in page.links:
            q=pathname(u)
            if q and q in SITE:out.add(q)
            elif q and not (ROOT/q).exists() and not q.startswith(('api/','_api/')):broken.append([p,u])
        graph[p]=out-{p}
        if p in PRODUCTS and 'wf-seo-planning-start' in s:
            planning_links+=1
            for q in [r['parent'],r['calculator'],r['pillar']]:
                if q!=p and q not in out:errors.append([p,'missing planning link',q])
        report.append({'page':p,'canonical':canonical(p),'title':t,'description':d,'search_intent':r['intent'],'visible_h1_count':page.h1,'h1':plain(' '.join(page.h1_text)),'outgoing_internal_pages':len(out),'image_tags':len(page.images),'schema_objects':len(js)})
    for key,c in [('title',alltitles),('description',alldesc)]:
        for val,n in c.items():
            if n>1:errors.append(['duplicate '+key,n,val])
    reached={'index.html'};todo=deque(reached)
    while todo:
        for q in graph.get(todo.popleft(),set())-reached:reached.add(q);todo.append(q)
    orphan=sorted(SITE-reached)
    if orphan:errors.append(['unreachable from home',orphan])
    urls={canonical(p) for p in SITE}
    sm=ET.parse(ROOT/'sitemap.xml').getroot();smurls=[e.text for e in sm.findall('.//{'+NS+'}loc')]
    if set(smurls)!=urls or len(smurls)!=len(urls):errors.append(['sitemap coverage mismatch',sorted(urls-set(smurls)),sorted(set(smurls)-urls)])
    ims=ET.parse(ROOT/'image-sitemap.xml').getroot();imurls=[];image_count=0
    for node in ims.findall('{'+NS+'}url'):
        u=node.findtext('{'+NS+'}loc');imurls.append(u)
        if u not in urls:errors.append(['image sitemap noncanonical page',u])
        seen=set()
        for im in node.findall('.//{'+IMG+'}loc'):
            q=pathname(im.text);image_count+=1
            if not q or not (ROOT/q).is_file():errors.append(['missing image sitemap asset',im.text])
            if im.text in seen:errors.append(['duplicate image entry',u,im.text])
            seen.add(im.text)
    if len(imurls)!=len(set(imurls)):errors.append(['duplicate image sitemap pages'])
    # Broken paths are concrete local file references; report separately so existing dynamic/template
    # exceptions can be reviewed rather than replaced with arbitrary unrelated links.
    broken=sorted({tuple(x) for x in broken});missing_alt=sorted({tuple(x) for x in missing_alt})
    result={'indexable_pages':len(pages),'excluded_files':sorted(EXCLUDED),'unique_titles':len(alltitles),'unique_descriptions':len(alldesc),'pages_reachable_from_home':len(reached),'internal_link_edges':sum(map(len,graph.values())),'planning_sections':planning_links,'sitemap_urls':len(smurls),'image_sitemap_pages':len(imurls),'image_sitemap_images':image_count,'image_tags_audited':image_total,'schema_objects':schemas_total,'heading_issues':heading_issues,'broken_local_references':broken,'missing_alt_attributes':missing_alt,'errors':errors,'warnings':warnings,'pages':report}
    return result
def detailed_inventory(pages):
    """Advisory source findings; not Google ranking rules or live HTTP checks."""
    findings=[]
    def add(p,code,value):
        findings.append({"page":p,"check":code,"value":value})
    for p,raw in sorted(pages.items()):
        page=Page(raw)
        for code,value,lo,hi in (("title_length",title(raw),45,60),("description_length",meta(raw,"description"),130,155)):
            if not lo <= len(value) <= hi:
                add(p,code,{"length":len(value),"text":value})
        for m in re.finditer(r"<(h[12])\b[^>]*>([\s\S]*?)</\1\s*>", re.sub(r"<(?:noscript|script|style)\b[^>]*>[\s\S]*?</(?:noscript|script|style)\s*>", "", raw, flags=re.I), re.I):
            heading=plain(m[2])
            if len(heading)>70:
                add(p,"long_"+m[1].lower(),{"length":len(heading),"text":heading})
        external=set()
        for u in page.links:
            try:
                v=urlsplit(u)
            except ValueError:
                continue
            if v.scheme in ("http","https") and v.hostname not in ("wallnfloor.com","www.wallnfloor.com"):
                external.add(u)
        if external:
            add(p,"external_urls_for_review",sorted(external))
        for a in page.images:
            src=a.get("src","")
            if any(not re.fullmatch(r"[1-9][0-9]*",a.get(k) or "") for k in ("width","height")):
                add(p,"image_dimensions",src)
            if "alt" not in a:
                add(p,"missing_alt",src)
            elif len(a["alt"] or "")>125:
                add(p,"long_alt",src)
            q=pathname(src)
            if q and (ROOT/q).is_file():
                size=(ROOT/q).stat().st_size
                if size>100*1024:
                    add(p,"image_over_100_kib",{"src":src,"bytes":size})
                if Path(q).suffix.lower() in (".jpg",".jpeg",".png",".gif"):
                    add(p,"legacy_raster_format",src)
    return {"scope":"static source; advisory thresholds; no live verification",
            "counts":dict(sorted(Counter(x["check"] for x in findings).items())),
            "findings":findings}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--apply',action='store_true');a=ap.parse_args()
    pages={p:(ROOT/p).read_text(encoding='utf-8') for p in sorted(SITE)}
    records={p:record(p,s) for p,s in pages.items()}
    baseline=audit(pages,records)
    if a.apply:
        staged={p:update(p,s,records[p]) for p,s in pages.items()}
        changed=[p for p in staged if staged[p]!=pages[p]]
        for p in changed:(ROOT/p).write_text(staged[p],encoding='utf-8')
        sitemaps(staged,set(changed));pages=staged
    else:changed=[]
    result=audit(pages,records);result['changed_pages']=len(changed);result['detailed_inventory']=detailed_inventory(pages)
    result['before']={k:v for k,v in baseline.items() if k!='pages'}
    (ROOT/'batch03-seo-report.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('pages','before','warnings','detailed_inventory')},ensure_ascii=False,indent=2))
    if result['errors']:raise SystemExit(1)
if __name__=='__main__':main()
