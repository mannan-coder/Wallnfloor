"""Fill missing static page content and initialize site menus once."""
import hashlib
from pathlib import Path
from urllib.parse import urlsplit
from bs4 import BeautifulSoup, NavigableString, Tag
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from core.models import Page, ContentBlock, MenuLink, SiteImport
from core.editor_design import sanitize_inline, plain_from_inline
from .import_editorial import clean_text, import_image, import_article


def parse(raw):
    soup = BeautifulSoup(raw, 'html.parser')
    for tag in soup.select('script,style,noscript,helmet,svg,iframe,template,audio,[hidden],[aria-hidden=true]'):
        tag.decompose()
    return soup


def seed_navigation(root, pages):
    if SiteImport.objects.filter(key='navigation-v1').exists():
        return 0
    soup = parse((root/'index.html').read_bytes())
    selectors = {'header':'header .header-nav-desktop a, header .wf-header-actions a',
                 'drawer':'.wf-mobile-drawer a', 'footer':'footer a'}
    count = 0
    for location, selector in selectors.items():
        anchors = soup.select(selector)
        if not anchors:
            raise CommandError(f'No {location} links found in index.html')
        for i, a in enumerate(anchors, 1):
            href = a.get('href','').strip()
            label = clean_text(a) or a.get('aria-label','')
            target = pages.get(href.removeprefix('./'))
            if not target and not href.startswith('https://'):
                raise CommandError(f'Unresolved menu destination: {href}')
            if not label:
                raise CommandError(f'Unlabelled link: {href}')
            link = MenuLink(location=location, label=label, position=i*10,
                            page=target, external_url='' if target else href,
                            appearance='primary' if 'wf-btn--primary' in a.get('class',[]) else 'link',
                            new_tab=a.get('target')=='_blank')
            link.full_clean()
            if not MenuLink.objects.filter(location=location,page=target,external_url=link.external_url).exists():
                link.save()
                count += 1
    SiteImport.objects.create(key='navigation-v1')
    return count


def seed_hero(root,pages):
    if SiteImport.objects.filter(key='native-hero-v1').exists():
        return 0
    from core.native_site import HERO_TARGETS
    soup=parse((root/'index.html').read_bytes())
    anchors=soup.select('#top .wf-hero-grid > a')
    if not anchors:
        raise CommandError('Home category bar not found.')
    count=0
    for i,a in enumerate(anchors,1):
        target=pages.get(HERO_TARGETS.get(a.get('href'),''))
        if not target:
            raise CommandError('Unresolved home category: '+str(a.get('href')))
        link=MenuLink(location='hero',page=target,label=clean_text(a),position=i*10)
        link.full_clean()
        if not MenuLink.objects.filter(location='hero',page=target).exists():
            link.save()
            count+=1
    SiteImport.objects.create(key='native-hero-v1')
    return count


def import_static(page, root, pages):
    if (page.imported_at or page.status!='draft' or page.body or page.excerpt or
            page.hero_id or page.blocks.exists() or page.revisions.exists()):
        return 'preserved'
    path = (root / page.source_path).resolve()
    if path.parent!=root or path.name!=page.slug+'.html' or not path.is_file():
        return 'missing'
    if page.kind=='blog' and page.slug!='blog':
        return 'imported' if import_article(page,root) else 'missing'
    raw = path.read_bytes()
    soup = parse(raw)
    for node in soup.select('header:has(.wf-split-header),footer,.wf-mobile-drawer,nav,.wf-ad-slot,form,button:not(:has(img)),input,select,textarea,dialog'):
        node.decompose()
    main = soup.find('main')
    sections = [main] if main else [s for s in soup.find_all('section') if not s.find_parent('section')]
    if not sections:
        sections = [soup.body] if soup.body else []
    hero = soup.select_one('.wf-collection-hero-image,.wf-brand-hero img')
    page.hero = import_image(hero,root)
    intro = soup.select_one('.wf-collection-hero p,.wf-brand-hero p')
    page.excerpt = clean_text(intro)
    blocks = []

    def add(kind='text',heading='',text='',image=None,target=None,rich=''):
        if not (heading or text or image) or text.strip() in ('✓','→','↓','+'): return
        if len(heading)>220:
            text = heading+'\n'+text
            heading = ''
            kind = 'text'
        blocks.append(ContentBlock(page=page,position=len(blocks)*10,kind=kind,
            heading=heading,text=text,image=image,target=target,rich_text=rich))

    def walk(node):
        if node is hero or node is intro: return
        if type(node) is NavigableString:
            add(text=' '.join(str(node).split()))
            return
        if not isinstance(node,Tag): return
        name=node.name
        if name=='h1':
            if clean_text(node).casefold()!=page.title.casefold():
                add(heading=clean_text(node))
        elif name in ('h2','h3','h4','h5','h6'):
            add('heading',clean_text(node))
        elif name=='img':
            asset=import_image(node,root)
            if asset: add('image',image=asset)
        elif name=='details' and node.find('summary'):
            summary=node.find('summary').extract()
            add('faq',clean_text(summary),clean_text(node))
        elif name=='table':
            add('table',text='\n'.join(' | '.join(clean_text(c) for c in row.select('th,td')) for row in node.select('tr')))
        elif name in ('ul','ol') and not node.find('img'):
            add(text='\n'.join('• '+clean_text(li) for li in node.find_all('li',recursive=False)))
        elif name=='a' and node.get('href','').removeprefix('./') in pages and clean_text(node):
            target=pages[node['href'].removeprefix('./')]
            image=import_image(node.find('img'),root)
            heading=clean_text(node.select_one('h2,h3,h4')) or clean_text(node)
            add('card' if image else 'link',heading[:220],clean_text(node.find('p')) if heading!=clean_text(node) else clean_text(node)[220:],image,target)
        elif name in ('p','blockquote','a','figcaption') and not node.find('img'):
            rich=sanitize_inline(str(node) if name=='a' else node.decode_contents()).strip()
            if clean_text(node): add(text=plain_from_inline(rich),rich=rich)
        elif not node.find(True,recursive=False):
            add(text=clean_text(node))
        else:
            for child in list(node.children): walk(child)
    for section in sections: walk(section)
    if not blocks or len(blocks)>450: return 'missing'
    page.imported_at=timezone.now()
    page.source_digest=hashlib.sha256(raw).hexdigest()
    page.save(update_fields=['hero','excerpt','imported_at','source_digest','updated_at'])
    ContentBlock.objects.bulk_create(blocks)
    return 'imported'


class Command(BaseCommand):
    help='Import missing website content and initialize editable navigation once.'
    def add_arguments(self,parser):
        parser.add_argument('--source',default=str(settings.STUDIO_SITE_ROOT))
    @transaction.atomic
    def handle(self,*args,**opts):
        root=Path(opts['source']).resolve()
        pages={p.source_path:p for p in Page.objects.select_for_update().exclude(source_path='')}
        if not pages: raise CommandError('Run bootstrap_studio first.')
        count=seed_navigation(root,pages)+seed_hero(root,pages)
        totals={'imported':0,'preserved':0,'missing':0}
        for page in pages.values():
            result=import_static(page,root,pages)
            totals[result]+=1
            if result=='missing': self.stderr.write('Review source: '+page.source_path)
        self.stdout.write(f'{totals} | Added {count} menu links. Website files unchanged.')
