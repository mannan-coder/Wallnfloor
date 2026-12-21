"""Apply global CMS navigation to the checked-out site without replacing its runtime.

Only known navigation groups are rewritten. All unrelated source bytes (including
script blocks, forms, structured data and content) are copied verbatim.
"""
from dataclasses import dataclass
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from copy import deepcopy
import hashlib
import io
import json
import zipfile

from bs4 import BeautifulSoup
from django.conf import settings
from django.core.exceptions import ValidationError
from .models import MenuLink, Page, SiteImport
from .navigation import DEFAULTS, Options, current
from .cms_assets import asset_bytes
from . import cms, commerce, catalogue


HERO_TARGETS = {
    '#wallpapers':'wallpapers.html', '#wall-panels':'wall-panels.html',
    '#wall-blinds':'wall-blinds.html', '#ceiling':'ceiling.html',
    '#moulding':'moulding.html', '#flooring':'flooring.html',
    '#curtains':'motorized-curtains.html', '#turnkey':'turnkey-interior-works.html',
}
HERO_ANCHORS = {v:k for k,v in HERO_TARGETS.items()}
LEFT_PAGES = {'index.html','about-us.html','contact-us.html'}
CATEGORY_PAGES = set(HERO_TARGETS.values())
DEFAULT_FOOTER_TEXT = '© 2026 Wall & Floor. All rights reserved.'
VOID = set('area base br col embed hr img input link meta param source track wbr'.split())


def label(tag):
    return ' '.join(tag.stripped_strings)


def destination_key(url):
    parts=urlsplit(url)
    if parts.netloc in ('wallnfloor.com','www.wallnfloor.com') or not parts.netloc and not parts.scheme:
        if not parts.path and parts.fragment: return HERO_TARGETS.get('#'+parts.fragment,url)
        return parts.path.removeprefix('./').lstrip('/') or 'index.html'
    return url


def quote_number(url):
    p=urlsplit(url)
    return p.path if p.scheme=='https' and p.netloc=='wa.me' else ''


def equivalent_url(a,b):
    if destination_key(a)==destination_key(b): return True
    pa,pb=urlsplit(a),urlsplit(b)
    return (pa.scheme,pa.netloc,pa.path,parse_qs(pa.query))==(pb.scheme,pb.netloc,pb.path,parse_qs(pb.query))


def native_slot(item):
    loc=item['location']
    if item['placement']!='auto': return item['placement']
    href=item['url']
    key=destination_key(href)
    if loc=='header':
        if item['appearance']!='link': return 'actions'
        return 'left' if key in LEFT_PAGES else 'right'
    if loc=='drawer':
        if item['appearance']!='link': return 'actions'
        return 'categories' if key in CATEGORY_PAGES else 'main'
    if loc=='footer':
        return 'social' if urlsplit(href).hostname in {'facebook.com','www.facebook.com','instagram.com','www.instagram.com'} else 'main'
    return loc


@dataclass
class Span:
    start: int
    open_end: int
    close_start: int
    end: int


class SpanParser(HTMLParser):
    """Record exact source spans of explicitly closed HTML elements."""
    def __init__(self, source):
        super().__init__(convert_charrefs=False)
        self.source=source
        self.lines=[0]
        self.lines.extend(i+1 for i,c in enumerate(source) if c=='\n')
        self.stack=[]
        self.spans={}
        self.feed(source)

    def absolute_offset(self):
        row,col=self.getpos()
        return self.lines[row-1]+col

    def handle_starttag(self,tag,attrs):
        start=self.absolute_offset()
        end=start+len(self.get_starttag_text())
        if tag in VOID:
            self.spans[start]=Span(start,end,end,end)
        else:
            self.stack.append((tag,start,end))

    def handle_startendtag(self,tag,attrs):
        start=self.absolute_offset()
        end=start+len(self.get_starttag_text())
        self.spans[start]=Span(start,end,end,end)

    def handle_endtag(self,tag):
        for i in range(len(self.stack)-1,-1,-1):
            t,start,open_end=self.stack[i]
            if t==tag:
                close=self.absolute_offset()
                end=self.source.index('>',close)+1
                self.spans[start]=Span(start,open_end,close,end)
                del self.stack[i:]
                return

    def span(self,tag):
        if not tag or tag.sourceline is None: raise ValidationError('Native element lacks source position.')
        start=self.lines[tag.sourceline-1]+tag.sourcepos
        if start not in self.spans: raise ValidationError('Native element lacks closing tag: '+tag.name)
        return self.spans[start]


def load_config(root=None,strict=False, included=()):
    root=Path(root or settings.STUDIO_SITE_ROOT).resolve()
    if not SiteImport.objects.filter(pk='navigation-v1').exists():
        raise ValidationError('Run sync_site to initialize the navigation before native preview.')
    layout=current()
    opts=Options({**DEFAULTS,**layout.options,'header_logo':layout.header_logo_id,'footer_logo':layout.footer_logo_id})
    if not opts.is_valid(): raise ValidationError('Invalid global layout settings. Save Navigation again.')
    config={'options':{k:v for k,v in opts.cleaned_data.items() if k not in ('header_logo','footer_logo')},
            'menus':{},'logos':{},'hero_initialized':SiteImport.objects.filter(pk='native-hero-v1').exists()}
    assets={}
    warnings=[]
    for loc in dict(MenuLink._meta.get_field('location').choices):
        config['menus'][loc]=[]
    rows=MenuLink.objects.filter(active=True).select_related('page').order_by('position','pk')
    for row in rows:
        row.full_clean()
        if row.page:
            url=cms.target_path(row.page)
            if url not in included and (not row.page.source_path or not (root/url).is_file()):
                message=f'Navigation destination "{row.label}" ({url}) has no original file. Approve and select it for combined staging or remove the link.'
                if strict: raise ValidationError(message)
                warnings.append(message)
        else: url=row.contact_url()
        item=dict(label=row.label,url=url,location=row.location,placement=row.placement,
                  appearance=row.appearance,button_size=row.button_size,new_tab=row.new_tab)
        config['menus'][row.location].append(item)
    for area in ('header','footer'):
        media=opts.cleaned_data[area+'_logo']
        if media and config['options'][area+'_visible']:
            ref=cms.media_snapshot(media,strict)
            if ref.get('unavailable'): raise ValidationError('Logo unavailable: '+media.title)
            data,ext,mime,sha=asset_bytes(media)
            if sha!=ref['sha256']: raise ValidationError('Logo changed while reading.')
            assets[ref['name']]=data
            config['logos'][area]={'path':ref['name'],'alt':media.alt_text or media.title}
    from django.utils import timezone
    price_at=timezone.now()
    shop=catalogue.snapshot(assets,strict=strict,at=price_at)
    if shop:
        config['shop']=shop
    pricing=commerce.snapshot(root,assets,strict=strict,at=price_at)
    if pricing:
        config['commerce']=pricing
    return config,assets,warnings


def _default_quote_urls(root):
    soup=BeautifulSoup((root/'index.html').read_text(encoding='utf-8'),'html.parser')
    return {a.get('href') for a in soup.select('.wf-header-actions a,.wf-mobile-drawer a') if label(a).lower().startswith('get quote')}


class NativePage:
    def __init__(self,source,name,config,default_quotes=()):
        self.source=source
        self.name=name
        self.config=config
        self.soup=BeautifulSoup(source,'html.parser')
        self.parser=SpanParser(source)
        self.patches=[]
        self.default_quotes=set(default_quotes)
        self.styles=[]

    def raw(self,tag):
        span=self.parser.span(tag)
        return self.source[span.start:span.end]

    def one(self,selector,required=True):
        found=self.soup.select(selector)
        if len(found)!=1:
            if not required and not found:return None
            raise ValidationError(f'{self.name}: expected one {selector}, found {len(found)}.')
        return found[0]

    def patch(self,start,end,value):
        if self.source[start:end]!=value:self.patches.append((start,end,value))

    def replace(self,tag,value):
        span=self.parser.span(tag);self.patch(span.start,span.end,value)

    def insert_before(self,tag,value):
        span=self.parser.span(tag);self.patch(span.start,span.start,value)

    def insert_end(self,tag,value):
        span=self.parser.span(tag);self.patch(span.close_start,span.close_start,value)

    def items(self,location,slot=None):
        items=self.config['menus'].get(location,[])
        return [x for x in items if slot is None or native_slot(x)==slot]

    def same_destination(self,tag,item,kind):
        href=tag.get('href','')
        return equivalent_url(href,item['url']) or (
            kind in ('header-actions','drawer-actions') and item['url'] in self.default_quotes
            and quote_number(href) and quote_number(href)==quote_number(item['url']))

    def rendered_anchor(self,item,kind,existing=None,prototype=None):
        href=item['url']
        if kind=='hero':
            href=HERO_ANCHORS.get(href,href)
        native_appearance='primary' if existing and 'wf-btn--primary' in existing.get('class',[]) else 'link'
        if existing and self.same_destination(existing,item,kind) and label(existing)==item['label'] and (
            existing.get('target')=='_blank')==item['new_tab'] and native_appearance==item['appearance'] and item['button_size']=='compact':
            return self.raw(existing)
        native=existing or prototype
        if native:
            a=BeautifulSoup(self.raw(native),'html.parser').a
            if not existing:
                a.attrs.pop('id',None)
                a.attrs.pop('aria-current',None)
                for node in a.select('svg,i'):
                    node.decompose()
            if existing and self.same_destination(existing,item,kind):
                href=existing.get('href',href)
            a['href']=href
            # Preserve the native icon and the hero label span for known links.
            if kind=='hero':
                span=a.select_one('.wf-card-label')
                if span: span.string=item['label']
                else: a.string=item['label']
            elif existing and label(existing)==item['label']:
                pass
            else:
                a.clear();a.append(item['label'])
            if a.has_attr('aria-label'): a['aria-label']=item['label']
        else:
            a=BeautifulSoup('<a></a>','html.parser').a
            a['href']=href;a.string=item['label']
        if item['new_tab']:
            a['target']='_blank';a['rel']='noopener noreferrer'
        else:
            a.attrs.pop('target',None);a.attrs.pop('rel',None)
        if kind!='hero':
            classes=[x for x in a.get('class',[]) if x not in ('wf-btn','wf-btn--primary','wf-btn--gold','wf-get-quote-btn','wf-native-primary','wf-native-outline','wf-native-regular')]
            if item['appearance']=='primary':
                classes.extend(('wf-btn','wf-btn--primary','wf-native-primary'))
            elif item['appearance']=='outline':
                classes.extend(('wf-btn','wf-native-outline'))
            if kind=='header-actions':classes.append('wf-native-header-action')
            if item['button_size']=='regular' and item['appearance']!='link':classes.append('wf-native-regular')
            if classes:a['class']=classes
            else:a.attrs.pop('class',None)
        elif not native:
            a['class']=['wf-btn','wf-btn--gold','wf-hero-chip']
        return str(a)

    def replace_group(self,container,anchors,items,kind,before=None):
        anchors=list(anchors)
        # Never reserialize the source container or its runtime controls.
        unused=list(anchors)
        output=[]
        for item in items:
            existing=next((a for a in unused if self.same_destination(a,item,kind)),None)
            if existing is None:
                existing=next((a for a in unused if label(a)==item['label']),None)
            if existing:unused.remove(existing)
            prototype=anchors[0] if anchors else None
            # New social items must not inherit a different platform icon.
            output.append(self.rendered_anchor(item,kind,existing,prototype))
        if anchors and output==[self.raw(a) for a in anchors]:
            return
        if kind=='footer-main':
            joiner=' <span aria-hidden="true" style="color:rgba(212,163,74,0.35);font-size:0.6rem;">•</span> '
        else:joiner='\n'
        value=joiner.join(output)
        if anchors:
            first,last=(self.parser.span(anchors[0]),self.parser.span(anchors[-1]))
            # Known groups contain links and purely decorative separators only.
            gap=self.source[first.start:last.end]
            parsed=BeautifulSoup(gap,'html.parser')
            for a in parsed.select('a'):a.decompose()
            for node in parsed.select('span'):
                if label(node) in ('•','|'):node.decompose()
            if parsed.find(True) or parsed.get_text(strip=True):
                raise ValidationError(f'{self.name}: unexpected non-link content in {kind} group.')
            self.patch(first.start,last.end,value)
        elif value:
            if before:self.insert_before(before,value+'\n')
            else:self.insert_end(container,'\n'+value)
        if items and any(x['appearance']!='link' or x['button_size']=='regular' for x in items):
            self.styles.append('buttons')

    def header(self):
        header=self.one('.wf-split-header')
        left=self.one('.wf-split-header .wf-nav-left')
        right=self.one('.wf-split-header .wf-nav-right')
        actions=self.one('.wf-split-header .wf-header-actions')
        for node,slot,kind in [(left,'left','header-left'),(right,'right','header-right'),(actions,'actions','header-actions')]:
            self.replace_group(node,node.find_all('a',recursive=False),self.items('header',slot),kind,before=actions.find('button') if node==actions else None)
        # Extra top links use the original dark header; keep fixed header mechanics.
        extra=self.items('top')
        if extra:
            value=''.join(self.rendered_anchor(x,'extra') for x in extra)
            self.insert_before(header,'<nav class="wf-native-extra" aria-label="Additional header links">'+value+'</nav>')
            self.styles.append('extra')
        self.logo('header',self.one('.wf-split-header .wf-logo'))
        if self.config['options']['drawer_label']!=DEFAULTS['drawer_label']:
            button=actions.select_one('button[aria-label="Open menu"],button.header-menu-btn')
            if button:
                span=self.parser.span(button)
                original=self.source[span.start:span.open_end]
                import re
                changed=re.sub(r'aria-label="[^"]*"', 'aria-label="'+escape(self.config['options']['drawer_label'],quote=True)+'"', original, count=1)
                self.patch(span.start,span.open_end,changed)

    def drawer(self):
        drawer=self.one('.wf-mobile-drawer')
        children=drawer.find_all(recursive=False)
        main=next((n for n in children if n.find_all('a',recursive=False) and not n.select_one('a.wf-btn--primary')),None)
        action=next((n for n in children if n.select_one('a.wf-btn--primary')),None)
        categories=next((n for n in children if n.select_one('button') and n.select_one('a')),None)
        if not main or not action:raise ValidationError(f'{self.name}: drawer groups not recognized.')
        self.replace_group(main,main.find_all('a',recursive=False),self.items('drawer','main'),'drawer-main')
        self.replace_group(action,action.find_all('a'),self.items('drawer','actions'),'drawer-actions')
        # Calculator drawer templates deliberately omit the categories block.
        if categories:
            links=categories.select('a')
            parent=links[0].parent
            self.replace_group(parent,links,self.items('drawer','categories'),'drawer-categories')
        elif self.items('drawer','categories'):
            # Add an equivalent non-collapsing collection grid without replacing calculator JS.
            items=self.items('drawer','categories')
            value=''.join(self.rendered_anchor(x,'drawer-categories') for x in items)
            self.insert_before(action,'<div class="wf-native-drawer-categories"><strong>Categories</strong><nav>'+value+'</nav></div>')
            self.styles.append('drawer-grid')
        # Keep original close/toggle buttons; provide wrapped links for custom counts.
        if len(self.items('drawer','main'))!=len(main.find_all('a',recursive=False)):
            self.styles.append('drawer-wrap')
            span=self.parser.span(main)
            self.patch(span.start,span.open_end,self.source[span.start:span.open_end].replace('<div','<div data-wf-native-main',1))

    def footer(self):
        foot=self.one('.wf-footer-container')
        nav=self.one('.wf-footer-container .wf-footer-nav')
        right=self.one('.wf-footer-container .wf-footer-right')
        socials=right.find('div',recursive=False)
        if not socials:raise ValidationError(f'{self.name}: social footer group not recognized.')
        self.replace_group(nav,nav.find_all('a',recursive=False),self.items('footer','main'),'footer-main',before=nav.find('button'))
        if self.config.get('shop') and not nav.select_one('a[href="shop.html"]'):
            self.insert_end(nav,'<a href="shop.html">Shop</a>')
        self.replace_group(socials,socials.find_all('a',recursive=False),self.items('footer','social'),'footer-social')
        self.logo('footer',self.one('.wf-footer-container .wf-footer-brand'))
        opts=self.config['options']
        if opts['footer_text']:
            text=right.find('small')
            if not text:raise ValidationError(f'{self.name}: footer copyright slot not found.')
            sp=self.parser.span(text);self.patch(sp.open_end,sp.close_start,escape(opts['footer_text']))
        extra=self.items('bottom')
        if extra:
            self.insert_end(foot,'<nav class="wf-native-extra wf-native-footer-extra" aria-label="Additional footer links">'+''.join(self.rendered_anchor(x,'extra') for x in extra)+'</nav>')
            self.styles.append('extra')

    def logo(self,area,tag):
        opts=self.config['options']
        logo=self.config['logos'].get(area)
        if logo:
            span=self.parser.span(tag)
            self.patch(span.open_end,span.close_start,'<img class="wf-native-custom-logo" src="'+escape(logo['path'],quote=True)+'" alt="'+escape(logo['alt'],quote=True)+'">')
            self.styles.append(area+'-logo')
        if not opts[area+'_visible']:self.styles.append(area+'-hidden')
        elif not logo and (opts[area+'_width']!=DEFAULTS[area+'_width'] or opts[area+'_mobile']!=DEFAULTS[area+'_mobile']):
            self.styles.append(area+'-resize')

    def hero(self):
        if self.name!='index.html' or not self.config['hero_initialized']:return
        grid=self.one('#top .wf-hero-grid')
        self.replace_group(grid,grid.find_all('a',recursive=False),self.items('hero'),'hero')
        if not self.items('hero'):
            self.styles.append('hide-hero')
        elif len(self.items('hero'))!=8:self.styles.append('hero-grid')

    def css(self):
        o=self.config['options'];rules=[]
        if 'buttons' in self.styles or any(self.items(x) for x in ('top','bottom')):
            rules+=['html body .wf-native-primary,html body .wf-native-outline{display:inline-flex;align-items:center;justify-content:center;box-sizing:border-box;padding:.5rem .9rem;border:1px solid #c4141b;font-weight:600;text-align:center;color:#fff!important;line-height:1.3;text-decoration:none!important}',
                    'html body .wf-native-primary{background:#c4141b!important}',
                    'html body .wf-native-outline{background:transparent!important}',
                    'html body .wf-native-regular{padding:.7rem 1.1rem;min-height:44px}',
                    '@media(max-width:767px){html body .wf-header-actions .wf-native-header-action{display:none!important}}']
        if 'extra' in self.styles:
            rules+=['.wf-native-extra{display:flex;gap:.75rem;justify-content:center;align-items:center;flex-wrap:wrap;background:rgba(16,13,11,.86);padding:.45rem;color:var(--text-strong);font-size:.8rem}.wf-native-extra a{color:inherit;text-decoration:none}.wf-native-footer-extra{flex-basis:100%;width:100%}']
        if 'drawer-grid' in self.styles:
            rules+=['.wf-native-drawer-categories{padding:1rem;color:#fff}.wf-native-drawer-categories nav{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.5rem;margin-top:.5rem}.wf-native-drawer-categories a{padding:.7rem;text-align:center;border:1px solid var(--border);color:inherit;text-decoration:none}']
        if 'drawer-wrap' in self.styles:rules+=['.wf-mobile-drawer [data-wf-native-main]{flex-wrap:wrap}.wf-mobile-drawer [data-wf-native-main]>a{flex:1 1 6rem!important}']
        for area,selector in [('header','.wf-split-header .wf-logo'),('footer','.wf-footer-container .wf-footer-brand')]:
            width=o[area+'_width'];mobile=o[area+'_mobile']
            if area+'-hidden' in self.styles:rules.append(f'html body {selector}{{visibility:hidden!important;pointer-events:none}}')
            if area+'-logo' in self.styles:
                rules.append(f'html body {selector} .wf-native-custom-logo{{width:{width}px!important;max-width:100%;height:auto!important;max-height:90px;object-fit:contain}}')
                rules.append(f'@media(max-width:767px){{html body {selector} .wf-native-custom-logo{{width:{mobile}px!important;max-height:60px}}}}')
            if area+'-resize' in self.styles:
                # Native mark and wordmark remain in their original proportions.
                ratio=width/DEFAULTS[area+'_width'];mratio=mobile/DEFAULTS[area+'_mobile']
                rules.append(f'html body {selector}{{zoom:{ratio:.4f}}}@media(max-width:767px){{html body {selector}{{zoom:{mratio:.4f}}}}}')
        if o['header_position']!='center':
            pos=o['header_position']
            if pos=='left':rules+=['@media(min-width:768px){html body .wf-split-header{grid-template-columns:auto 1fr auto!important}.wf-split-header .wf-logo{grid-column:1;grid-row:1}.wf-split-header .wf-nav-left{grid-column:2;grid-row:1;justify-content:center}.wf-split-header .wf-header-right{grid-column:3;grid-row:1}}']
            else:rules+=['@media(min-width:768px){html body .wf-split-header{grid-template-columns:1fr 1fr auto!important}.wf-split-header .wf-logo{grid-column:3;grid-row:1}.wf-split-header .wf-nav-left{grid-column:1;grid-row:1}.wf-split-header .wf-header-right{grid-column:2;grid-row:1}}']
        if o['footer_style']!='line':
            rules+=['html body .wf-footer-container{display:flex!important;flex-direction:column!important;align-items:center!important;gap:1rem!important;white-space:normal!important}', 'html body .wf-footer-nav,html body .wf-footer-right{display:flex!important;flex-wrap:wrap!important;justify-content:center!important;white-space:normal!important}']
            if o['footer_style']=='columns':rules+=['html body .wf-footer-nav{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(min(120px,100%),1fr));width:100%;text-align:center}html body .wf-footer-nav>span{display:none}']
        if o['footer_position']!='left':
            if o['footer_style']=='line':
                if o['footer_position']=='right':rules+=['html body .wf-footer-brand{order:3!important}']
                else:rules+=['html body .wf-footer-nav{order:-1!important}']
            else:rules+=['html body .wf-footer-brand{align-self:'+('flex-end' if o['footer_position']=='right' else 'center')+'!important}']
        if not o['sound_visible']:rules+=['html body .wf-header-sound,html body #bgMusicToggle,html body .wf-header-sound-status{display:none!important}']
        if 'hide-hero' in self.styles:rules+=['html body #top .wf-editorial-overlay{display:none!important}']
        if 'hero-grid' in self.styles:rules+=['html body #top .wf-hero-grid{grid-template-columns:repeat(auto-fit,minmax(105px,1fr))!important}']
        return '\n'.join(dict.fromkeys(rules))

    def render(self):
        self.header();self.drawer();self.footer();self.hero()
        css=self.css()
        if css:
            # Add CSS just before the final body close so it follows original styles.
            body=self.one('body')
            self.insert_end(body,'\n<style id="wf-native-cms-layout">'+css+'</style>\n')
        result=self.source
        last=len(result)
        for start,end,value in sorted(self.patches,key=lambda x:(x[0],x[1]),reverse=True):
            if end>last:raise ValidationError(f'{self.name}: overlapping native patches.')
            result=result[:start]+value+result[end:]
            last=start
        return result


def render_file(path,config,root=None):
    root=Path(root or settings.STUDIO_SITE_ROOT).resolve()
    if Path(path).name!=path or not path.endswith('.html') or not (root/path).is_file():
        raise ValidationError('Original website page not found: '+path)
    source=(root/path).read_bytes().decode('utf-8')
    return commerce.render(path,NativePage(source,path,config,_default_quote_urls(root)).render(),config)


def build_bundle(root=None, revision_ids=(), *, published=False):
    root=Path(root or settings.STUDIO_SITE_ROOT).resolve()
    from .models import PageRevision, MediaAsset
    selected={}
    media={}
    to_render={}
    for key in revision_ids:
        if not isinstance(key,str) or not key.isascii() or not key.isdigit() or len(key)>18:
            raise ValidationError('Invalid revision selection.')
        revision=PageRevision.objects.select_related('page').filter(pk=key).first()
        if not revision:
            raise ValidationError('Refresh the list of approved pages.')
        page=revision.page
        target=cms.target_path(page)
        if target in to_render: raise ValidationError('Select each approved page only once.')
        to_render[target]=revision
    config,assets,warnings=load_config(root,strict=True,included=to_render)
    shop_pages={}
    for target,revision in to_render.items():
        page=revision.page
        try:
            payload,latest=cms.approved_archive(page,published=published,shop_groups=config.get('shop',{}))
        except (ValidationError,MediaAsset.DoesNotExist) as exc:
            raise ValidationError(f'{target}: {exc}') from exc
        if latest.pk!=revision.pk or target in selected:
            raise ValidationError(f'{target}: refresh and select the latest approval once.')
        if page.shop_product_id:
            if page.shop_key in shop_pages: raise ValidationError('Select only one designed page per product family.')
            shop_pages[page.shop_key]=target
        with zipfile.ZipFile(io.BytesIO(payload)) as package:
            selected[target]=(package.read(target),latest)
            for name in package.namelist():
                if name.startswith('cms-assets/'):
                    raw=package.read(name)
                    if media.setdefault(name,raw)!=raw:
                        raise ValidationError('Conflicting asset: '+name)
        if sum(map(len,media.values()))>128*1024*1024:
            raise ValidationError('Combined media exceeds 128 MB. Select fewer pages.')
    for name,raw in media.items():
        if assets.setdefault(name,raw)!=raw:
            raise ValidationError('Conflicting logo: '+name)
    paths=list(Page.objects.exclude(source_path='').order_by('source_path').values_list('source_path',flat=True))
    if not paths:raise ValidationError('No imported source pages.')
    entries=[]
    buffer=io.BytesIO()
    default_quotes=_default_quote_urls(root)
    with zipfile.ZipFile(buffer,'w',zipfile.ZIP_DEFLATED) as archive:
        for path in paths:
            if Path(path).name!=path or not path.endswith('.html'):raise ValidationError('Unsafe original path.')
            source=(root/path).read_bytes()
            if path in selected:
                if hashlib.sha256(source).hexdigest()!=selected[path][1].content['source_digest']:
                    raise ValidationError('Source changed during export: '+path)
                continue
            result=commerce.render(path,NativePage(source.decode('utf-8'),path,config,default_quotes).render(),config).encode('utf-8')
            archive.writestr(path,result)
            entries.append({'path':path,'source_sha256':hashlib.sha256(source).hexdigest(),'staged_sha256':hashlib.sha256(result).hexdigest(),'changed':source!=result})
        for path,(html,revision) in selected.items():
            archive.writestr(path,html)
            entries.append(dict(path=path,revision=revision.pk,approval_sha256=revision.digest,
                                source_sha256=revision.content['source_digest'] or None,
                                staged_sha256=hashlib.sha256(html).hexdigest(),changed=True))
        occupied={p['path'] for p in entries}
        for path,html in catalogue.pages(dict(config,shop_pages=shop_pages),published).items():
            if path in occupied or (root/path).exists():
                raise ValidationError('Shop URL already in use: '+path)
            raw=html.encode('utf8')
            archive.writestr(path,raw)
            entries.append(dict(path=path,source_sha256=None,staged_sha256=hashlib.sha256(raw).hexdigest(),changed=True,storefront=True))
        for name,data in assets.items():archive.writestr(name,data)
        manifest={'kind':'original-navigation-staging','live_published':False,'page_count':len(entries),'pages':entries,
                  'assets':[{'path':k,'sha256':hashlib.sha256(v).hexdigest()} for k,v in assets.items()],
                  'configuration_sha256':cms.digest_snapshot(config),
                  'instruction':'Overlay on a separate copy of the matching website source, including its existing assets. Staging only. CMS page body drafts are not included.'}
        if selected:
            manifest.update(kind='combined-staging',approved_count=len(selected),
                            instruction='Overlay on a separate website copy. Check CMS template replacements, links and assets before deployment.')
        archive.writestr('CMS-NATIVE-STAGING.json',json.dumps(manifest,indent=2))
    return buffer.getvalue(),manifest
