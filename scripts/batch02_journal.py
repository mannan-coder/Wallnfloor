"""Apply the authored Batch 02 journal content without changing public URLs.
All source files are staged in memory and verified before any changes are written.
Re-running replaces the same editorial block rather than duplicating it.
"""
from pathlib import Path
from html import escape, unescape
from urllib.parse import quote
from collections import Counter
import re, json, math, xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
BASE='https://www.wallnfloor.com/'
CSS='<link rel="stylesheet" href="assets/css/blog-journal.css?v=1">'
DATA={}
for path in sorted((ROOT/'scripts/editorial-content').glob('part-*.json')):
    for slug,title,dek,kind,sections in json.loads(path.read_text(encoding='utf-8')):
        assert slug not in DATA,slug
        DATA[slug+'.html']={'title':title,'dek':dek,'kind':kind,'sections':sections}
def plain(x):
    return re.sub(r'\s+',' ',unescape(re.sub(r'<[^>]*>',' ',x))).strip()
def attr(tag,key):
    m=re.search(r'\b'+re.escape(key)+r'\s*=\s*(["\'])(.*?)\1',tag,re.I|re.S)
    return unescape(m[2]) if m else ''
def set_attr(tag,key,val):
    pattern=r'(\b'+re.escape(key)+r'\s*=\s*")[^"]*(")'
    if re.search(pattern,tag,re.I):
        return re.sub(pattern,lambda m:m[1]+escape(str(val),quote=True)+m[2],tag,count=1,flags=re.I)
    return tag[:-1]+f' {key}="{escape(str(val),quote=True)}">'
def cls(tag,c):
    names=attr(tag,'class').split()
    return set_attr(tag,'class',' '.join(dict.fromkeys(names+[c])))
def div_block(s,m):
    depth=0
    for token in re.finditer(r'<(/?)div\b[^>]*>',s[m.start():],re.I):
        depth+=-1 if token[1] else 1
        if depth==0:return m.start()+token.end()
    raise ValueError('Unclosed div at '+str(m.start()))
def find_div(s,classname):
    return next((m for m in re.finditer(r'<div\b[^>]*>',s,re.I) if classname in attr(m[0],'class').split()),None)
def links(x):
    return list(re.finditer(r'\[([^\]]+)\]\(([\w-]+\.html)\)',x))
def render(x):
    out=[];last=0
    for m in links(x):
        assert (ROOT/m[2]).is_file(),m[2]
        out.extend([escape(x[last:m.start()]),f'<a href="{m[2]}">{escape(m[1])}</a>'])
        last=m.end()
    out.append(escape(x[last:]))
    return ''.join(out)
def body_bounds(s):
    m=find_div(s,'wf-editorial-body') or find_div(s,'blog-body')
    if not m:raise ValueError('article body missing')
    return m,div_block(s,m)
def article_h1(s):
    clean=re.sub(r'<noscript\b[^>]*>[\s\S]*?</noscript>','',s,flags=re.I)
    h=re.findall(r'<h1\b[^>]*>([\s\S]*?)</h1>',clean,re.I)
    assert len(h)==1,h
    return plain(h[0])
def patch_meta(s,title,dek):
    def change(m):
        tag=m[0];key=attr(tag,'property') or attr(tag,'name')
        if key in ('og:title','twitter:title'):return set_attr(tag,'content',title)
        if key in ('description','og:description','twitter:description'):return set_attr(tag,'content',dek)
        return tag
    s=re.sub(r'<meta\b[^>]*>',change,s,flags=re.I)
    return re.sub(r'<title\b[^>]*>[\s\S]*?</title>',lambda m:'<title>'+escape(title)+'</title>',s,count=1,flags=re.I)
def schema(s,filename,rec,wordcount=None):
    def replace(m):
        x=json.loads(m[2])
        def visit(j):
            if isinstance(j,list):
                for v in j:visit(v)
            elif isinstance(j,dict):
                kind=j.get('@type')
                if isinstance(kind,str) and kind in ('BlogPosting','Article','WebPage','CollectionPage'):
                    if filename=='blog.html' and kind=='CollectionPage' or filename!='blog.html' and kind in ('BlogPosting','Article','WebPage'):
                        if kind in ('BlogPosting','Article'):
                            j['headline']=rec['title']
                            if wordcount is not None:j['wordCount']=wordcount
                        if kind in ('WebPage','CollectionPage'):j['name']=rec['title']
                        j['description']=rec['dek']
                        if 'dateModified' in j:j['dateModified']='2026-12-14'
                if kind=='ListItem':
                    u=j.get('url') or j.get('item')
                    if isinstance(u,str):
                        path=u.split('/')[-1]
                        if path in DATA:j['name']=DATA[path]['title']
                        elif path=='blog.html' and 'name' in j:j['name']='Interior Design Ideas, Expert Advice & Inspiration'
                    elif isinstance(u,dict):
                        path=str(u.get('@id','')).split('/')[-1]
                        if path in DATA:
                            if 'name' in j:j['name']=DATA[path]['title']
                            if 'name' in u:u['name']=DATA[path]['title']
                for v in j.values():visit(v)
        visit(x)
        return m[1]+'\n'+json.dumps(x,ensure_ascii=False,indent=2).replace('</','<\\/')+'\n'+m[3]
    return re.sub(r'(<script\b[^>]*type="application/ld\+json"[^>]*>)([\s\S]*?)(</script>)',replace,s,flags=re.I)
def add_css(s):
    return s if CSS in s else re.sub(r'</head>',lambda m:CSS+'\n'+m[0],s,count=1,flags=re.I)
def fallback(s,title,dek):
    s=re.sub(r'(<noscript\b[^>]*>\s*<div[^>]*>\s*<h1\b[^>]*>)[\s\S]*?(</h1>\s*<p\b[^>]*>)[\s\S]*?(</p>)',lambda m:m[1]+escape(title)+m[2]+escape(dek)+m[3],s,count=1,flags=re.I)
    return s
LABELS={'wallpaper-calculator.html':'estimate wallpaper rolls and installation costs','wall-panel-calculator.html':'estimate wall panel quantities and costs','flooring-calculator.html':'estimate floor quantities and installation costs','ceiling-calculator.html':'estimate false ceiling materials and costs','curtains-calculator.html':'estimate curtain quantities and cost','blinds-calculator.html':'estimate blind sizes and cost','moulding-calculator.html':'estimate moulding lengths and cost','interior-cost-calculator.html':'prepare a combined interior budget','installation-services.html':'installation and preparation services','contact-us.html':'contact the interior team','about-us.html':'about the Wall & Floor team','non-woven.html':'non-woven wallpaper options','grass-cloth-jute.html':'grass-cloth and jute wallcoverings','ps-solid-panel.html':'PS solid wall panels','pu-panel.html':'PU decorative wall panels','customized-pictures.html':'customized wall artwork'}
def label(p):
    return LABELS.get(p,p.removesuffix('.html').replace('-',' '))
def clean_generic(b):
    # Keep the destination; change vague or standalone anchors into meaningful copy.
    def standalone(m):
        href=m[1];a=label(href)
        return f'<p class="wf-inline-reference">For the material or planning details, see <a href="{href}">{escape(a)}</a>.</p>'
    b=re.sub(r'<p>\s*<a href="([\w-]+\.html)">(?:Related:|Explore\b)[\s\S]*?</a>\s*</p>',standalone,b,flags=re.I)
    def generic(m):
        href=m[1];a=label(href)
        return f'<a href="{href}">{escape(a[0].upper()+a[1:])}</a>.'
    b=re.sub(r'<a href="([\w-]+\.html)">(?:Explore\b|Related:)[^<]*</a>\.?',generic,b,flags=re.I)
    return b
def title_block(s,rec):
    # Change only visible article H1 and keep the preexisting layout hooks.
    def change(m):
        return m[1]+escape(rec['title'])+m[3]
    s=re.sub(r'(<h1\b[^>]*>)([\s\S]*?)(</h1>)',change,s,flags=re.I)
    return fallback(s,rec['title'],rec['dek'])
def new_sections(rec):
    sections=[]
    for i,(heading,paragraph) in enumerate(rec['sections'],1):
        sections.append(f'<h2 id="editorial-insight-{i}">{escape(heading)}</h2>\n<p>{render(paragraph)}</p>')
    return '<!-- journal-insights-start -->\n'+ '\n'.join(sections)+'\n<!-- journal-insights-end -->\n'
def update_article(s,p,rec):
    s=patch_meta(title_block(s,rec),rec['title'],rec['dek'])
    # The actual introduction is a short editorial standfirst; detailed opening text remains in the body.
    s=re.sub(r'(<p\b[^>]*class="[^"]*\bblog-intro-text\b[^"]*"[^>]*>)[\s\S]*?(</p>)',lambda m:m[1]+escape(rec['dek'])+m[2],s,count=1,flags=re.I)
    m,end=body_bounds(s);b=s[m.start():end]
    b=re.sub(r'<!-- journal-insights-start -->[\s\S]*?<!-- journal-insights-end -->\s*','',b)
    b=clean_generic(b)
    # The original opening of two legacy pages was a repeated meta description.
    b=re.sub(r'(<div\b[^>]*>\s*)<p>[^<]*The following guidance helps compare the actual products and plan a quotation; confirm manufacturer specifications before purchasing\.</p>',lambda q:q[1]+'<p>'+escape(rec['dek'])+'</p>',b,count=1,flags=re.I)
    fq=re.search(r'<h2\b[^>]*>(?:\s*<[^>]+>)*\s*(?:Frequently asked questions|FAQs?\b)[\s\S]*?</h2>',b,re.I)
    if not fq:
        fq=re.search(r'<h2\b[^>]*\bid="faq"[^>]*>[\s\S]*?</h2>',b,re.I)
    if not fq:raise ValueError(p+': FAQ heading not found')
    b=b[:fq.start()]+new_sections(rec)+b[fq.start():]
    s=s[:m.start()]+b+s[end:]
    # Append links to the existing table of contents immediately before its FAQ entry.
    s=re.sub(r'<!-- journal-toc-start -->[\s\S]*?<!-- journal-toc-end -->\s*','',s)
    toc='<!-- journal-toc-start -->'+''.join(f'<li><a href="#editorial-insight-{i}">{escape(h)}</a></li>' for i,(h,_) in enumerate(rec['sections'],1))+'<!-- journal-toc-end -->\n'
    s,n=re.subn(r'(<li\b[^>]*>\s*<a\b[^>]*href="#[^"]+"[^>]*>\s*(?:Frequently asked questions|FAQs?)[\s\S]*?</a>\s*</li>)',lambda q:toc+q[1],s,count=1,flags=re.I)
    if n!=1:raise ValueError(p+': FAQ TOC entry not found')
    # Synchronize share text (only the article's own URL).
    enc=quote(BASE+p,safe='')
    s=re.sub(r'(https://twitter\.com/share\?url='+re.escape(enc)+r'&amp;text=)[^"]*',lambda q:q[1]+quote(rec['title'],safe=''),s)
    s=re.sub(r'https://wa\.me/\?text=[^"]*'+re.escape(enc),lambda q:'https://wa.me/?text='+quote(rec['title']+' — '+BASE+p,safe=''),s)
    m,end=body_bounds(s);b=s[m.end():end-6]
    text=plain(re.sub(r'<nav\b[^>]*>[\s\S]*?</nav>','',b,flags=re.I))
    words=len(re.findall(r"\b[\w]+(?:[’'-][\w]+)*\b",text))
    rec['words']=words;rec['minutes']=max(1,math.ceil(words/200))
    s=re.sub(r'(<span>\s*)\d+\s+min read(\s*</span>)',lambda q:q[1]+str(rec['minutes'])+' min read'+q[2],s,flags=re.I)
    s=schema(s,p,rec,words)
    # Scope a single shared title and editorial layout to blog pages.
    s=re.sub(r'<body\b[^>]*>',lambda q:cls(q[0],'wf-journal-article'),s,count=1,flags=re.I)
    return add_css(s)
def hero(s):
    img=next((m[0] for m in re.finditer(r'<img\b[^>]*>',s,re.I) if {'blog-main-img','wf-editorial-hero'} & set(attr(m[0],'class').split())),None)
    if not img:raise ValueError('missing hero')
    return {k:attr(img,k) for k in ('src','alt','width','height')}
def image_tag(p,css=''):
    h=DATA[p]['hero']
    return '<img '+('class="'+css+'" ' if css else '')+' '.join(f'{k}="{escape(v,quote=True)}"' for k,v in h.items())+' loading="lazy" decoding="async">'
def targets(p,rec):
    ordered=list(dict.fromkeys(m[2] for _,para in rec['sections'] for m in links(para) if m[2] in DATA and m[2]!=p))
    for key,r in DATA.items():
        if key!=p and r['category']==rec['category'] and key not in ordered:ordered.append(key)
    return ordered[:3]
def related(p,rec):
    cards=[]
    for target in targets(p,rec):
        r=DATA[target]
        cards.append(f'<a href="{target}" class="related-card wf-journal-related-card">{image_tag(target,"related-card-img")}<div class="related-card-content"><span class="related-card-cat">{escape(r["category"])} · {r["minutes"]} min read</span><h3 class="related-card-title">{escape(r["title"])}</h3><p>{escape(r["dek"])}</p><span class="wf-journal-read">Read article <span aria-hidden="true">→</span></span></div></a>')
    return '<div class="related-articles-section wf-journal-related"><h2 class="related-articles-heading">Keep exploring</h2><div class="related-grid">' + ''.join(cards) + '</div></div>'
def rewrite_related(s,p,rec):
    m=find_div(s,'related-articles-section')
    block=related(p,rec)
    if m:return s[:m.start()]+block+s[div_block(s,m):]
    m,end=body_bounds(s)
    return s[:end]+block+s[end:]
def card_target(m):
    p=attr(m[1],'href')
    return p if p in DATA else None
def update_card(m,listing=False):
    p=card_target(m)
    if not p:return m[0]
    tag,inner=m[1],m[2];r=DATA[p]
    if listing:
        if 'blog-post-card' not in attr(tag,'class').split():return m[0]
    elif not {'subcat-blog-card','related-card'} & set(attr(tag,'class').split()):return m[0]
    # Preserve card containers and navigation. Use actual article cover and image description.
    inner=re.sub(r'<img\b[^>]*>',lambda q:image_tag(p,attr(q[0],'class')),inner,count=1,flags=re.I)
    if listing:
        inner=re.sub(r'<h[23]\b[^>]*>[\s\S]*?</h[23]>',lambda q:'<h3 class="wf-journal-card-title">'+escape(r['title'])+'</h3>',inner,count=1,flags=re.I)
        inner=re.sub(r'<p\b[^>]*>[\s\S]*?</p>',lambda q:'<p>'+escape(r['dek'])+'</p><div class="wf-journal-card-meta"><span>'+escape(r['kind'])+' · '+str(r['minutes'])+' min read</span><span class="wf-journal-read" aria-hidden="true">Read →</span></div>',inner,count=1,flags=re.I)
        # Existing source may already contain the meta block on a repeated run.
        seen=False
        def dedupe(q):
            nonlocal seen
            if seen:return ''
            seen=True;return q[0]
        inner=re.sub(r'<div class="wf-journal-card-meta">[\s\S]*?</div>',dedupe,inner)
    else:
        inner=re.sub(r'(<h[234]\b[^>]*>)[\s\S]*?(</h[234]>)',lambda q:q[1]+escape(r['title'])+q[2],inner,count=1,flags=re.I)
        inner=re.sub(r'(<p\b[^>]*>)[\s\S]*?(</p>)',lambda q:q[1]+escape(r['dek'])+q[2],inner,count=1,flags=re.I)
    return tag+inner+m[3]
CARD_PATTERN=r'(<a\b[^>]*href="blog-[\w-]+\.html"[^>]*>)([\s\S]*?)(</a>)'
CATEGORIES={'Wallpapers':'Wallpaper ideas & advice','Wall Panels':'Wall panel design & materials','Flooring':'Flooring ideas & comparisons','Curtains':'Curtain styles & smart homes','Blinds':'Blinds & light control','Ceiling':'Ceilings & lighting','Wall Moulding':'Wall moulding & finishing details','Turnkey Interior':'Interior design & renovation'}
def index_page(s):
    r={'title':'Interior Design Ideas, Expert Advice & Inspiration','dek':'Explore practical room ideas, material comparisons and renovation advice for homes and offices in Islamabad, Rawalpindi and across Pakistan.'}
    s=patch_meta(title_block(s,r),r['title'],r['dek'])
    s=re.sub(r'(<div class="blog-header-box"[^>]*>[\s\S]*?<p\b[^>]*>)[\s\S]*?(</p>)',lambda m:m[1]+escape(r['dek'])+m[2],s,count=1,flags=re.I)
    s=re.sub(r'(<div class="blog-header-box"[^>]*>)\s*(?:<span class="wf-journal-eyebrow">[^<]*</span>)?',lambda q:q[1]+'<span class="wf-journal-eyebrow">The Wall &amp; Floor Journal</span>',s,count=1,flags=re.I)
    s=re.sub(r'<!-- journal-feature-start -->[\s\S]*?<!-- journal-feature-end -->\s*','',s)
    lead='blog-interior-trends.html';other=['blog-customized-3d-wallpapers-living-room-bedroom.html','blog-apartment-renovation-dha-bahria-islamabad.html']
    r1=DATA[lead]
    feature='<section class="wf-journal-feature" aria-label="Featured articles"><a class="wf-journal-lead" href="'+lead+'">'+image_tag(lead)+'<div><span class="wf-journal-eyebrow">Editor’s selection · '+str(r1['minutes'])+' min read</span><h2>'+escape(r1['title'])+'</h2><p>'+escape(r1['dek'])+'</p><span class="wf-journal-read">Explore the story →</span></div></a><div class="wf-journal-feature-side">'
    for p in other:
        r2=DATA[p]
        feature+=f'<a href="{p}">{image_tag(p)}<div><span class="wf-journal-eyebrow">{escape(r2["kind"])}</span><h2>{escape(r2["title"])}</h2><span class="wf-journal-read">{r2["minutes"]} min read →</span></div></a>'
    feature+='</div></section>'
    s=s.replace('<!-- COMPACT HERO MENU CONTAINER -->','<!-- journal-feature-start -->'+feature+'<!-- journal-feature-end -->\n<!-- COMPACT HERO MENU CONTAINER -->',1)
    s=re.sub(CARD_PATTERN,lambda m:update_card(m,True),s,flags=re.I)
    s=re.sub(r'(<div class="blog-category-section"[^>]*data-section-category="([^"]+)"[^>]*>\s*<h2\b[^>]*>)[\s\S]*?(</h2>)',lambda m:m[1]+escape(CATEGORIES.get(m[2],m[2]))+m[3],s,flags=re.I)
    s=re.sub(r'<body\b[^>]*>',lambda m:cls(m[0],'wf-journal-index'),s,count=1,flags=re.I)
    return add_css(schema(s,'blog.html',r))
CALCS={
'wallpaper-calculator.html':['blog-wallpapers-buying-guide-islamabad.html','blog-kids-suede-vinyl.html','blog-customized-3d-wallpapers-living-room-bedroom.html'],
'wall-panel-calculator.html':['blog-pvc-wpc-ps-fluted-wall-panel-cost-guide.html','blog-tv-fluted-pu-panels.html','blog-waterproof-pvc-wpc-marble.html'],
'flooring-calculator.html':['blog-spc-vs-laminate-vs-vinyl-flooring.html','blog-flooring-guide.html','blog-spc-herringbone-carpet.html'],
'ceiling-calculator.html':['blog-modern-false-ceiling-led-cove-lighting.html','blog-gypsum-false-pvc.html','blog-3d-moulding-led.html'],
'curtains-calculator.html':['blog-curtain-styles-sheer.html','blog-hotel-bedroom-curtains.html','blog-smart-motorized-curtains-home-automation.html'],
'blinds-calculator.html':['blog-motorized-vertical-zebra.html','blog-zebra-roller-motorized-office-blinds.html','blog-office-outdoor-wooden.html'],
'moulding-calculator.html':['blog-pu-moulding-classic-wall-frames-wainscoting.html','blog-border-skirting-interior.html','blog-trims-classic-modern.html'],
'interior-cost-calculator.html':['blog-apartment-renovation-dha-bahria-islamabad.html','blog-office-complete-commercial.html','blog-best-interior-designer-islamabad-rawalpindi.html']}
def calculator(s,p):
    s=re.sub(r'<!-- journal-calc-start -->[\s\S]*?<!-- journal-calc-end -->\s*','',s)
    cards=''.join(f'<a href="{a}"><span class="wf-journal-eyebrow">{escape(DATA[a]["kind"])}</span><h3>{escape(DATA[a]["title"])}</h3><span class="wf-journal-read">Read article →</span></a>' for a in CALCS[p])
    section='<section class="calc-card wf-journal-calc"><header class="wf-section-head"><span class="wf-kicker">Plan before purchasing</span><h2 class="wf-section-title">Expert advice for your estimate</h2><p>Explore material choices and practical planning advice alongside your calculation.</p></header><div class="wf-journal-calc-grid">'+cards+'</div></section>'
    m=re.search(r'<section class="calc-card calc-faq">',s)
    if not m:raise ValueError(p+': calculator FAQ section missing')
    return add_css(s[:m.start()]+'<!-- journal-calc-start -->'+section+'<!-- journal-calc-end -->\n'+s[m.start():])
def main():
    all_pages=sorted(ROOT.glob('blog-*.html'))
    if len(DATA)!=34 or {p.name for p in all_pages}!=set(DATA):raise ValueError('Article manifest does not cover all 34 pages')
    old_index=(ROOT/'blog.html').read_text(encoding='utf-8')
    for m in re.finditer(CARD_PATTERN,old_index,re.I):
        p=card_target(m)
        if p and 'blog-post-card' in attr(m[1],'class').split():
            DATA[p]['category']=attr(m[1],'data-category')
    for p,rec in DATA.items():
        if not rec.get('category'):raise ValueError(p+': category missing')
        rec['hero']=hero((ROOT/p).read_text(encoding='utf-8'))
    staged={}
    for path in all_pages:
        rec=DATA[path.name]
        staged[path]=update_article(path.read_text(encoding='utf-8'),path.name,rec)
    for path in all_pages:
        staged[path]=rewrite_related(staged[path],path.name,DATA[path.name])
    staged[ROOT/'blog.html']=index_page(old_index)
    for p in CALCS:
        f=ROOT/p
        staged[f]=calculator(f.read_text(encoding='utf-8'),p)
    updated_products=0
    for f in ROOT.glob('*.html'):
        if f in staged:continue
        old=f.read_text(encoding='utf-8')
        new=re.sub(CARD_PATTERN,lambda m:update_card(m,False),old,flags=re.I)
        if new!=old:staged[f]=new;updated_products+=1
    sitemap=ROOT/'sitemap.xml';raw=sitemap.read_text(encoding='utf-8')
    def lastmod(m):
        block=m[0];url=re.search(r'<loc>([^<]+)</loc>',block)
        if url and (ROOT/url[1].split('/')[-1]) in staged:
            if '<lastmod>' in block:block=re.sub(r'<lastmod>[^<]+</lastmod>','<lastmod>2026-12-14</lastmod>',block)
        return block
    raw=re.sub(r'<url>[\s\S]*?</url>',lastmod,raw);ET.fromstring(raw);staged[sitemap]=raw
    # Check titles, contextual graph and valid TOC targets before writing.
    assert len({x['title'] for x in DATA.values()})==34
    report=[];incoming=Counter()
    listing=staged[ROOT/'blog.html']
    index_cards={attr(m[1],'href'):plain(re.search(r'<h3\b[^>]*>([\s\S]*?)</h3>',m[2],re.I)[1]) for m in re.finditer(CARD_PATTERN,listing,re.I) if 'blog-post-card' in attr(m[1],'class').split()}
    assert len(index_cards)==34
    for p,rec in DATA.items():
        s=staged[ROOT/p]
        assert article_h1(s)==rec['title']==index_cards[p],p
        m,end=body_bounds(s);b=s[m.start():end]
        contextual={a[1] for a in re.finditer(r'<a\b[^>]*href="(blog-[\w-]+\.html)"',b,re.I)}
        contextual.discard(p)
        assert contextual<=DATA.keys(),p
        assert len(contextual)>=2,(p,contextual)
        for a in contextual:incoming[a]+=1
        ids=set(re.findall(r'\bid="([^"]+)"',s))
        for i in range(1,len(rec['sections'])+1):assert f'editorial-insight-{i}' in ids and f'href="#editorial-insight-{i}"' in s,p
        report.append({'article':p,'title':rec['title'],'editorial_type':rec['kind'],'approx_body_words':rec['words'],'reading_minutes':rec['minutes'],'contextual_article_links':sorted(contextual),'related_articles':targets(p,rec)})
    missing=set(DATA)-set(incoming)
    assert not missing,('No contextual inbound links',sorted(missing))
    for f,s in staged.items():
        if s!=f.read_text(encoding='utf-8'):f.write_text(s,encoding='utf-8')
    result={'articles':len(DATA),'listing_titles_matched':len(index_cards),'article_link_edges':sum(incoming.values()),'articles_with_contextual_inbound_links':len(incoming),'calculator_backlinks':len(CALCS),'product_or_service_pages_updated':updated_products,'min_approx_body_words':min(r['approx_body_words'] for r in report),'max_approx_body_words':max(r['approx_body_words'] for r in report),'articles_detail':report}
    (ROOT/'batch02-editorial-report.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='articles_detail'},indent=2))
if __name__=='__main__':main()
