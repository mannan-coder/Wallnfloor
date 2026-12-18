"""Import editable article sections from trusted local static HTML; never replace edits."""
import hashlib
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit, unquote
from bs4 import BeautifulSoup
from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from core.models import Page, Category, ContentBlock, MediaAsset

def clean_text(node):
    return ' '.join(node.get_text(' ',strip=True).split()) if node else ''

def import_image(tag, root):
    if not tag: return None
    path=unquote(urlsplit(tag.get('src','')).path)
    parts=PurePosixPath(path).parts
    if not parts or parts[0]!='assets' or '..' in parts or '\\' in path:
        return None
    p=(root/path).resolve()
    if not p.is_relative_to((root/'assets').resolve()) or not p.is_file() or p.suffix.lower() not in ('.jpg','.jpeg','.png','.webp'):
        return None
    asset=MediaAsset.objects.filter(local_path=path).order_by('pk').first()
    if not asset:
        asset=MediaAsset.objects.create(title=p.stem[:180],local_path=path,alt_text=tag.get('alt','')[:250],
            license_note='Existing Wall & Floor website image; confirm usage rights before staging export.')
    return asset

def import_article(page,root):
    p=(root/page.source_path).resolve()
    if p.parent!=root or p.suffix!='.html' or not p.is_file(): return False
    # Existing content, prior imports, or review states must never be overwritten.
    if page.imported_at or page.body.strip() or page.excerpt.strip() or page.hero_id or page.blocks.exists() or page.status!='draft':
        return False
    raw=p.read_bytes()
    soup=BeautifulSoup(raw,'html.parser')
    article=soup.select_one('.blog-body')
    if article is None:
        return False
    for tag in article.select('script,style,noscript,iframe,svg,button,form,nav,[aria-hidden="true"]'):
        tag.decompose()
    excerpt=soup.select_one('.blog-intro-text')
    hero=soup.select_one('.wf-collection-hero-image')
    texts=[]
    def add(kind='text',heading='',text='',image=None,target=None):
        if heading or text or image:
            texts.append(ContentBlock(page=page, position=len(texts)*10,kind=kind,heading=heading[:220],text=text,image=image,target=target))
    def traverse(node):
        for child in node.find_all(recursive=False):
            name=child.name
            if name in ('h2','h3','h4'):
                add(heading=clean_text(child))
            elif name in ('p','blockquote'):
                add(text=clean_text(child))
                for a in child.find_all('a',href=True):
                    href=urlsplit(a['href'])
                    if href.scheme or href.netloc or href.query or href.fragment: continue
                    path=PurePosixPath(href.path)
                    if len(path.parts)!=1 or path.suffix!='.html': continue
                    target=Page.objects.filter(source_path=path.name).first()
                    if target: add('link',clean_text(a),target=target)
            elif name=='figure':
                media=import_image(child.find('img'),root)
                if media: add('image',text=clean_text(child.find('figcaption')),image=media)
                elif clean_text(child.find('figcaption')): add(text=clean_text(child.find('figcaption')))
            elif name=='img':
                media=import_image(child,root)
                if media: add('image',image=media)
            elif name=='details':
                summary=child.find('summary')
                question=clean_text(summary)
                if summary: summary.decompose()
                if question and clean_text(child): add('faq',question,clean_text(child))
            elif name=='table':
                rows=[' | '.join(clean_text(cell) for cell in row.find_all(['th','td'])) for row in child.find_all('tr')]
                if rows: add('table',text='\n'.join(rows))
            elif name in ('ul','ol'):
                add(text='\n'.join('• '+clean_text(li) for li in child.find_all('li',recursive=False)))
            elif child.find(recursive=False):
                traverse(child)
            elif clean_text(child):
                add(text=clean_text(child))
    traverse(article)
    if not texts: return False
    # Preserve operator edits to title and SEO metadata; only populate new editorial fields.
    page.excerpt=clean_text(excerpt)
    page.hero=import_image(hero,root)
    page.imported_at=timezone.now()
    page.source_digest=hashlib.sha256(raw).hexdigest()
    page.save(update_fields=['excerpt','hero','imported_at','source_digest','updated_at'])
    ContentBlock.objects.bulk_create(texts)
    return True

class Command(BaseCommand):
    help='Import structured drafts from existing article HTML, without activating ads or publishing.'
    def add_arguments(self,parser):
        parser.add_argument('--source',default=str(settings.STUDIO_SITE_ROOT))
    @transaction.atomic
    def handle(self,*args,**options):
        root=Path(options['source']).resolve()
        imported=0; skipped=0
        for page in Page.objects.select_for_update().filter(kind='blog').exclude(slug='blog').exclude(source_path=''):
            if import_article(page,root): imported+=1
            else: skipped+=1
        self.stdout.write(self.style.SUCCESS(f'Imported {imported} article drafts; skipped {skipped} (edited/already imported/unsupported). No website files changed.'))
        # Seed top-level catalog organization, without silently assigning pages.
        for slug in ('wallpapers','wall-panels','wall-blinds','ceiling','moulding','flooring','motorized-curtains','turnkey-interior-works'):
            if Page.objects.filter(slug=slug,kind='category').exists():
                Category.objects.get_or_create(slug=slug,defaults={'name':slug.replace('-',' ').title()})
