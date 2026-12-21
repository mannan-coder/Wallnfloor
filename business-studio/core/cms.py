"""Editorial workflow, immutable approved snapshots and offline static staging packages."""
import hashlib, io, json, re, zipfile
from pathlib import Path
from urllib.parse import urlsplit
from django.conf import settings
from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.urls import reverse
from .models import Page, PageRevision, MenuLink, MediaAsset
from .cms_assets import asset_bytes
from .editor_design import page_design,block_design,page_css,block_css,sanitize_inline

SITE = 'https://www.wallnfloor.com/'
SUPPORTED = {'blog','category','standard','product'}
SAFE_SLUG = re.compile(r'^[a-z0-9][a-z0-9_-]{0,179}$')

def target_path(page):
    if not SAFE_SLUG.fullmatch(page.slug):
        raise ValidationError('Use a lowercase URL slug with letters, numbers, hyphens or underscores.')
    expected = page.slug + '.html'
    if page.source_path and page.source_path != expected:
        raise ValidationError('Imported source URL and slug must match.')
    if not page.source_path and (Path(settings.STUDIO_SITE_ROOT)/expected).exists():
        raise ValidationError('This URL already belongs to an existing website page.')
    return expected

def link_url(page, current):
    # Only existing site URLs or self-links. New pages may be linked after deployment.
    path = target_path(page)
    if page.pk == current.pk:
        return path
    if page.source_path and (Path(settings.STUDIO_SITE_ROOT)/path).is_file():
        return SITE + path
    raise ValidationError(f'Linked page "{page.title}" is not an imported website URL yet.')

def media_snapshot(asset, strict=False):
    if not asset:
        return None
    try:
        if strict and (not asset.rights_confirmed or not asset.license_note.strip() or not asset.alt_text.strip()):
            raise ValidationError(f'Confirm image rights, license note and alt text: {asset.title}')
        data, ext, mime, digest = asset_bytes(asset)
        return {'id':asset.pk,'alt':asset.alt_text,'name':f'cms-assets/{digest}.{ext}','sha256':digest}
    except ValidationError:
        if strict: raise
        return {'id':asset.pk,'alt':asset.alt_text,'unavailable':True}

def navigation_snapshot(page,strict=False):
    nav = {loc:[] for loc,_ in MenuLink._meta.get_field('location').choices}
    for m in MenuLink.objects.filter(active=True).select_related('page').order_by('position','pk'):
        try:
            m.full_clean()
            if m.action != 'link':
                url=m.contact_url()
            elif m.page:
                url = link_url(m.page,page) if m.page.source_path else target_path(m.page)
            else:
                parts=urlsplit(m.external_url)
                if parts.scheme!='https' or not parts.hostname or parts.username or parts.password:
                    raise ValidationError('Invalid navigation URL.')
                url=m.external_url
            nav[m.location].append({'label':m.label,'url':url,'appearance':m.appearance,'placement':m.placement,'button_size':m.button_size,'new_tab':m.new_tab,'page_id':m.page_id})
        except ValidationError:
            if strict: raise
    from .navigation import decorate,current
    return decorate(nav,current(),strict)

def make_snapshot(page, strict=False):
    path = target_path(page)
    if strict:
        if page.kind not in SUPPORTED or page.slug in ('blog','index'):
            raise ValidationError('Home, blog index and calculator runtime pages are protected from template replacement.')
        if page.source_path:
            if not page.source_digest:
                raise ValidationError('Existing metadata-only pages cannot be replaced by the CMS template. Import an article first.')
            try:
                original=(Path(settings.STUDIO_SITE_ROOT)/path).read_bytes()
            except OSError as exc:
                raise ValidationError('Original source unavailable.') from exc
            if hashlib.sha256(original).hexdigest()!=page.source_digest:
                raise ValidationError('Original website source changed after import; resolve differences before approval.')
        if not page.title.strip() or not page.seo_title.strip() or not page.seo_description.strip():
            raise ValidationError('Title, SEO title and SEO description are required.')
        if not page.shop_product_id and not page.body.strip() and not page.blocks.exists():
            raise ValidationError('Add opening content or content blocks.')
        if page.category_id and not page.category.active:
            raise ValidationError('The assigned category is inactive.')
    nav = navigation_snapshot(page,strict)
    blocks=[]
    for b in page.blocks.select_related('image','target').all():
        if strict: b.full_clean()
        url=''
        if b.target:
            try: url=link_url(b.target,page)
            except ValidationError:
                if strict: raise
        blocks.append({'kind':b.kind,'heading':b.heading,'text':b.text,'rich':sanitize_inline(b.rich_text),'design':block_design(b.appearance),'css':block_css(b.appearance),'image':media_snapshot(b.image,strict),'url':url})
    result={'template_version':2,'design':page_design(page.appearance),'css':page_css(page.appearance),'path':path,'source_path':page.source_path,'source_digest':page.source_digest,'kind':page.kind,'title':page.title,'seo_title':page.seo_title,'seo_description':page.seo_description,'excerpt':page.excerpt,'body':page.body,'category':page.category.name if page.category_id else '', 'hero':media_snapshot(page.hero,strict),'blocks':blocks,'nav':nav,'canonical':SITE+path}
    if page.shop_product_id:
        from .product_editor import family_members,snapshot_design
        page.clean()
        if strict and not family_members(page.shop_key).filter(active=True,storefront=True).exclude(category__active=False).exists():
            raise ValidationError('Activate at least one storefront SKU in the linked family.')
        result.update(shop_key=page.shop_key,shop_product=page.shop_product_id,shop_design=snapshot_design(page.shop_design))
    return result

def digest_snapshot(content):
    return hashlib.sha256(json.dumps(content,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def image_refs(content):
    yield content['hero']
    for key in ('header_logo','footer_logo'):
        yield content['nav'].get(key)
    for block in content['blocks']:
        yield block['image']

def preview_context(content):
    # Explicitly local, staff-authenticated image endpoints. No remote media.
    import copy
    result=copy.deepcopy(content)
    for item in image_refs(result):
        if item and not item.get('unavailable'):
            item['name']=reverse('studio:cms_image',args=[item['id']])
    # Internal navigation opens the corresponding staff-only draft preview.
    # Release snapshots still contain the real website destinations.
    for key,links in result['nav'].items():
        if isinstance(links,list):
            for link in links:
                if link.get('page_id'):
                    link['url']=reverse('studio:cms_preview',args=[link['page_id']])
    return result

def can_read(user):
    return user.has_perms(['core.view_page','core.view_mediaasset','core.view_menulink','core.view_category'])

def require_read(request):
    if not can_read(request.user): raise PermissionDenied

def log(request,page,message):
    from django.contrib.admin.models import LogEntry, CHANGE
    LogEntry.objects.log_actions(user_id=request.user.pk,queryset=Page.objects.filter(pk=page.pk),action_flag=CHANGE,change_message=message)

def cms_home(site,request):
    require_read(request)
    from django.core.paginator import Paginator
    query=request.GET.get('q','').strip()[:180]
    from django.db.models import Q, Exists, OuterRef
    from .models import Category, ContentBlock
    pages=Page.objects.select_related('category').annotate(
        has_blocks=Exists(ContentBlock.objects.filter(page_id=OuterRef('pk'))))
    if query:
        pages=pages.filter(Q(title__icontains=query)|Q(slug__icontains=query))
    statuses=Page._meta.get_field('status').choices
    kinds=Page._meta.get_field('kind').choices
    for key,choices in [('kind',kinds),('status',statuses)]:
        if request.GET.get(key) in dict(choices):
            pages=pages.filter(**{key:request.GET[key]})
    category=request.GET.get('category','')
    if category.isascii() and category.isdigit() and len(category)<19:
        pages=pages.filter(category_id=int(category))
    orders={'recent':('-updated_at','-pk'),'new':('-pk',),'old':('updated_at','pk'),
            'az':('title','pk'),'za':('-title','-pk')}
    sort=request.GET.get('sort','recent')
    size=request.GET.get('size','30')
    size=int(size) if size in ('10','30','50','100') else 30
    pager=Paginator(pages.order_by(*orders.get(sort,orders['recent'])),size)
    listing=pager.get_page(request.GET.get('p'))
    return render(request,'studio/cms_home.html',{
        **site.each_context(request),'title':'Content Studio','listing':listing,'q':query,
        'numbers':list(pager.get_elided_page_range(listing.number,on_each_side=2,on_ends=1)),
        'sizes':[10,30,50,100],'size':size,'statuses':statuses,'kinds':kinds,
        'categories':Category.objects.order_by('name'),
        'orders':[('recent','Recently updated'),('new','Newest added'),('old','Oldest update'),('az','Title A–Z'),('za','Title Z–A')],
        'drafts':Page.objects.filter(status='draft').count(),
        'review':Page.objects.filter(status='review').count(),
        'approved':Page.objects.filter(status='approved',revisions__isnull=False).distinct().count()})


def checks(site,request,pk):
    require_read(request)
    page=get_object_or_404(Page,pk=pk)
    issues=[]
    if page.kind not in SUPPORTED or page.slug in ("blog","index"):
        issues.append("Protected page. Home, journal index and calculators require their original runtime.")
    if not page.seo_title.strip(): issues.append('Add an SEO title.')
    if not page.seo_description.strip(): issues.append('Add an SEO description.')
    if not page.shop_product_id and not page.body.strip() and not page.blocks.exists(): issues.append('Add page content.')
    if page.category_id and not page.category.active: issues.append('Choose an active category.')
    for asset in MediaAsset.objects.filter(pk__in=page.blocks.values('image_id')) | MediaAsset.objects.filter(pk=page.hero_id):
        if not (asset.rights_confirmed and asset.license_note.strip() and asset.alt_text.strip()):
            issues.append(f'{asset.title} — check image rights, license note and alt text.')
    try:
        data=make_snapshot(page,strict=True)
        if page.status=='approved':
            revision=page.revisions.first()
            if not revision or digest_snapshot(data)!=revision.digest or digest_snapshot(revision.content)!=revision.digest:
                issues.append('Approval is outdated. Reopen the draft and submit again.')
    except ValidationError as exc:
        if not issues: issues.extend(exc.messages)
    return render(request,'studio/checks.html',{**site.each_context(request),
        'title':'Publishing checks','page':page,'issues':issues})


def preview(site,request,pk):
    require_read(request)
    page=get_object_or_404(Page,pk=pk)
    context={}
    nonce=None
    try:
        content=preview_context(make_snapshot(page))
        if page.shop_product_id:
            import secrets
            from . import catalogue
            catalogue.require_product(request)
            nonce=secrets.token_urlsafe(24)
            context=catalogue.linked_context(page,{page.shop_key:catalogue.draft_variants(page.shop_key)},draft=True,nonce=nonce)
    except ValidationError as exc: return HttpResponse('; '.join(exc.messages),status=400,content_type='text/plain')
    response=render(request,'studio/cms_page.html',dict(context,content=content,preview=True,edit_url=reverse('studio:cms_visual',args=[pk]),font_base=reverse('studio:cms_font',args=['jost-latin-wght-normal.woff2']).removesuffix('jost-latin-wght-normal.woff2/'),font_suffix='/'))
    response['X-Robots-Tag']='noindex, nofollow'
    response['Cache-Control']='no-store'
    response['Content-Security-Policy']="default-src 'none'; img-src 'self'; font-src 'self'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"+(f"; script-src 'nonce-{nonce}'" if nonce else '')
    return response

def image_view(site,request,pk):
    if not request.user.has_perm('core.view_mediaasset'): raise PermissionDenied
    asset=get_object_or_404(MediaAsset,pk=pk)
    try: data,ext,mime,digest=asset_bytes(asset)
    except ValidationError: raise Http404
    response=HttpResponse(data,content_type=mime)
    response['Content-Security-Policy']="default-src 'none'; sandbox"
    return response

@transaction.atomic
def workflow(site,request,pk):
    require_read(request)
    if request.method!='POST': return HttpResponse('POST required',status=405)
    if not request.user.has_perm('core.change_page'): raise PermissionDenied
    page=get_object_or_404(Page.objects.select_for_update(),pk=pk)
    if page.shop_product_id:
        from .catalogue import require_product
        require_product(request)
    action=request.POST.get('action')
    url=reverse('studio:core_page_change',args=[pk])
    try:
        if action=='review':
            make_snapshot(page,strict=True)
            page.status='review'
            page.save(update_fields=['status','updated_at'])
            log(request,page,'Submitted for CMS review.')
        elif action=='approve':
            if not request.user.has_perm('core.approve_page_revision'): raise PermissionDenied
            if page.status!='review': raise ValidationError('Submit the saved page for review first.')
            data=make_snapshot(page,strict=True)
            PageRevision.objects.create(page=page,content=data,digest=digest_snapshot(data),approved_by=request.user)
            page.status='approved'
            page.save(update_fields=['status','updated_at'])
            log(request,page,'Approved immutable CMS staging revision.')
        elif action=='reopen':
            page.status='draft'
            page.save(update_fields=['status','updated_at'])
            log(request,page,'Reopened CMS draft.')
        else: return HttpResponse('Unknown action',status=400)
        messages.success(request,'Workflow updated. Live website unchanged.')
    except ValidationError as exc:
        messages.error(request,' '.join(exc.messages))
    return redirect(url)

def export(site,request,pk):
    require_read(request)
    if not request.user.has_perm('core.approve_page_revision'): raise PermissionDenied
    page=get_object_or_404(Page,pk=pk)
    if page.shop_product_id:
        from .catalogue import require_product
        require_product(request)
    try:
        payload,revision=approved_archive(page)
        response=HttpResponse(payload,content_type='application/zip')
        response['Content-Disposition']=f'attachment; filename="{page.slug}-r{revision.pk}-staging.zip"'
        return response
    except (ValidationError,OSError,MediaAsset.DoesNotExist) as exc:
        return HttpResponse(str(exc),status=409,content_type='text/plain')


def approved_archive(page, *, published=False, shop_groups=None):
    """Validate the latest approval for both single and multi-page downloads."""
    revision=page.revisions.first()
    if page.status!='approved' or not revision:
        raise ValidationError('Approve an editorial revision before export.')
    data=make_snapshot(page,strict=True)
    if digest_snapshot(data)!=revision.digest or digest_snapshot(revision.content)!=revision.digest:
        raise ValidationError('Content, navigation or media changed since approval. Reopen and review again.')
    if data['source_path']:
        current=(Path(settings.STUDIO_SITE_ROOT)/data['path']).read_bytes()
        if not data['source_digest'] or hashlib.sha256(current).hexdigest()!=data['source_digest']:
            raise ValidationError('Original source changed or has not been imported. Re-import/review before exporting.')
    context={}
    product_media={}
    if page.shop_product_id:
        from . import catalogue
        if shop_groups is None:
            shop_groups=catalogue.snapshot(product_media,strict=True)
            wanted={photo['name'] for v in shop_groups.get(page.shop_key,[]) for photo in v['gallery']}
            product_media={name:raw for name,raw in product_media.items() if name in wanted}
        context=catalogue.linked_context(page,shop_groups)
    buffer=io.BytesIO()
    with zipfile.ZipFile(buffer,'w',zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(data['path'],render_to_string('studio/cms_page.html',dict(context,content=revision.content,preview=False,published=published,font_base='cms-assets/',font_suffix='')))
        from .visual_editor import FONT_NAMES,font_path
        for name in FONT_NAMES:
            try: archive.writestr('cms-assets/'+name,font_path(name).read_bytes())
            except Http404: pass
        written=set()
        total=0
        for ref in image_refs(data):
            if not ref or ref['name'] in written: continue
            asset=MediaAsset.objects.get(pk=ref['id'])
            raw,ext,mime,sha=asset_bytes(asset)
            if sha!=ref['sha256']: raise ValidationError('Image changed during export.')
            total+=len(raw)
            if total>64*1024*1024: raise ValidationError('Export media exceeds 64 MB.')
            archive.writestr(ref['name'],raw)
            written.add(ref['name'])
        for name,raw in product_media.items():
            if name not in written: archive.writestr(name,raw)
        archive.writestr('CMS-STAGING.json',json.dumps({'revision':revision.pk,'sha256':revision.digest,'target':data['path'],'replace_existing':bool(data['source_path']),'source_sha256':data['source_digest'],'live_published':False,'instruction':'Staging preview only. Review design, links, SEO, functionality and source differences before any deployment. Navigation applies only to this generated page.'},indent=2))
    return buffer.getvalue(),revision
