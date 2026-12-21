"""Visual document editor. Existing Page/ContentBlock records remain authoritative."""
import json
from pathlib import Path
from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.http import JsonResponse, HttpResponse, Http404
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST
from django.db.models import Q
from . import cms, product_editor, catalogue
from .models import Page, ContentBlock, Category, MediaAsset, Product
from .editor_design import page_design, block_design, BLOCK_DEFAULTS, sanitize_inline, plain_from_inline

FONT_ROOT='_ds/wall-floor-design-system-f3f6a496-d4b9-4248-9532-ce0106af83b1/fonts'
FONT_NAMES=('jost-latin-wght-normal.woff2','jost-latin-ext-wght-normal.woff2','jost-cyrillic-wght-normal.woff2','jost-OFL.txt')

def font_path(name):
    if name not in FONT_NAMES: raise Http404
    root=(Path(settings.STUDIO_SITE_ROOT)/FONT_ROOT).resolve()
    path=(root/name).resolve()
    if path.parent!=root or not path.is_file(): raise Http404
    return path

def font_view(request,name):
    cms.require_read(request)
    if not name.endswith('.woff2'): raise Http404
    response=HttpResponse(font_path(name).read_bytes(),content_type='font/woff2')
    response['X-Content-Type-Options']='nosniff'
    return response

def media_item(asset):
    return {'id':asset.pk,'title':asset.title,'alt':asset.alt_text,'rights':asset.rights_confirmed,
        'edit_url':reverse('studio:core_mediaasset_change',args=[asset.pk]),'url':reverse('studio:cms_image',args=[asset.pk]) if asset.upload or asset.local_path else ''}

def document(page):
    blocks=[]
    for b in page.blocks.select_related('image','target'):
        blocks.append({'id':b.pk,'kind':b.kind,'heading':b.heading,'text':b.text,'rich':sanitize_inline(b.rich_text),'image':b.image_id,'target':b.target_id,'design':block_design(b.appearance)})
    data={'title':page.title,'slug':page.slug,'kind':page.kind,'category':page.category_id,'excerpt':page.excerpt,'hero':page.hero_id,'body':page.body,
        'seo_title':page.seo_title,'seo_description':page.seo_description,'design':page_design(page.appearance),'blocks':blocks}
    if page.shop_product_id: data['product']=product_editor.document(page)
    return data

def token(page):
    return cms.digest_snapshot({'page':document(page),'updated':page.updated_at.isoformat(),'status':page.status})

def may_edit(user):
    return cms.can_read(user) and user.has_perm('core.change_page')

def visual(site,request,pk):
    cms.require_read(request)
    page=get_object_or_404(Page,pk=pk)
    if page.shop_product_id: catalogue.require_product(request)
    doc=document(page)
    ids={b['image'] for b in doc['blocks'] if b['image']}
    if page.hero_id: ids.add(page.hero_id)
    if page.shop_product_id:
        for variant in doc['product']['variants']:
            if variant['image']: ids.add(variant['image'])
            ids.update(variant['gallery'])
    media=[media_item(a) for a in MediaAsset.objects.filter(pk__in=ids)]
    state={'document':doc,'blockDefaults':BLOCK_DEFAULTS,'token':token(page),'status':page.status,'media':media,'editable':may_edit(request.user),
           'categories':list(Category.objects.filter(Q(active=True)|Q(pk=page.category_id)).order_by('name').values('id','name')),
           'targets':list(Page.objects.order_by('title').values('id','title','slug')),
           'source':bool(page.source_path),'nav':cms.preview_context({'hero':None,'blocks':[],'nav':cms.navigation_snapshot(page)})['nav'],'canApprove':request.user.has_perm('core.approve_page_revision'),'canUpload':request.user.has_perm('core.add_mediaasset'),
           'saveUrl':reverse('studio:cms_visual_save',args=[pk]),'mediaUrl':reverse('studio:cms_visual_media'),
           'canEditProduct':may_edit(request.user) and request.user.has_perm('core.change_product'),'uploadUrl':reverse('studio:cms_visual_upload'),'previewUrl':reverse('studio:cms_preview',args=[pk])}
    return render(request,'studio/visual_editor.html',{'title':page.title,'page':page,'state':state,'editable':state['editable'],
        'can_approve':request.user.has_perm('core.approve_page_revision'),'approved':page.status=='approved' and page.revisions.exists(),
        'kind_choices':Page._meta.get_field('kind').choices,'font_suffix':'/','font_base':reverse('studio:cms_font',args=['jost-latin-wght-normal.woff2']).removesuffix('jost-latin-wght-normal.woff2/')})

def value(obj,key,maxlen):
    v=obj.get(key,'')
    if not isinstance(v,str) or len(v)>maxlen: raise ValidationError(f'{key.replace("_"," ").title()} is too long or invalid.')
    return v

def optional_id(data,key,valid):
    v=data.get(key)
    if v is None: return None
    if type(v) is not int or v not in valid: raise ValidationError(f'Invalid {key} selection.')
    return v

def validate_document(page,doc):
    if not isinstance(doc,dict): raise ValidationError('Invalid document.')
    title=value(doc,'title',220).strip()
    if not title: raise ValidationError('Enter a page title.')
    if page.source_path:
        if doc.get('slug')!=page.slug or doc.get('kind')!=page.kind: raise ValidationError('Imported URL and page type cannot be changed.')
    else:
        page.slug=value(doc,'slug',180)
        page.kind=value(doc,'kind',24)
        if page.shop_product_id and page.kind!='product': raise ValidationError('Linked product pages must remain product pages.')
        if page.kind not in cms.SUPPORTED: raise ValidationError('Choose an editorial page type.')
    page.title=title
    for key,limit in [('excerpt',12000),('body',100000),('seo_title',220),('seo_description',5000)]:
        setattr(page,key,value(doc,key,limit))
    valid_media=set(MediaAsset.objects.values_list('pk',flat=True))
    valid_targets=set(Page.objects.values_list('pk',flat=True))
    valid_categories=set(Category.objects.filter(Q(active=True)|Q(pk=page.category_id)).values_list('pk',flat=True))
    page.category_id=optional_id(doc,'category',valid_categories)
    page.hero_id=optional_id(doc,'hero',valid_media)
    page.appearance=page_design(doc.get('design'))
    page.status='draft'
    page.full_clean()
    cms.target_path(page)
    blocks=doc.get('blocks')
    if not isinstance(blocks,list) or len(blocks)>450: raise ValidationError('Use at most 450 content blocks.')
    existing={b.pk:b for b in page.blocks.select_for_update()}
    seen=set(); instances=[]
    kinds=dict(ContentBlock._meta.get_field('kind').choices)
    for pos,data in enumerate(blocks):
        if not isinstance(data,dict): raise ValidationError('Invalid block.')
        bid=data.get('id')
        if bid is not None:
            if type(bid) is not int or bid not in existing or bid in seen: raise ValidationError('Invalid or duplicate block identifier.')
            seen.add(bid)
            b=existing[bid]
        else: b=ContentBlock(page=page)
        b.kind=value(data,'kind',12)
        if b.kind not in kinds: raise ValidationError('Unknown block type.')
        b.position=pos*10
        b.heading=value(data,'heading',220)
        b.rich_text=sanitize_inline(value(data,'rich',80000))
        b.text=plain_from_inline(b.rich_text) if b.rich_text else value(data,'text',80000)
        b.image_id=optional_id(data,'image',valid_media)
        b.target_id=optional_id(data,'target',valid_targets)
        b.appearance=block_design(data.get('design'))
        # Draft blocks can be incomplete; strict submission validates required image/target/text.
        b.clean_fields(exclude=['page'])
        instances.append(b)
    return instances,seen

@require_POST
def save(request,pk):
    if not may_edit(request.user): raise PermissionDenied
    try:
        if len(request.body)>1_700_000: return JsonResponse({'error':'Document is too large.'},status=413)
        payload=json.loads(request.body)
        if not isinstance(payload,dict): raise ValidationError('Invalid request.')
        with transaction.atomic():
            page=get_object_or_404(Page.objects.select_for_update(),pk=pk)
            if page.shop_product_id:
                catalogue.require_product(request)
                list(Product.objects.filter(pk__in=product_editor.family_members(page.shop_key).values('pk')).select_for_update())
            if payload.get('token')!=token(page):
                return JsonResponse({'error':'This page changed in another tab. Keep your edits, copy any unsaved changes, then reload the saved page.'},status=409)
            doc=payload.get('document')
            blocks,seen=validate_document(page,doc)
            if page.shop_product_id: product_editor.save_document(page,doc.get('product'),request.user)
            page.save()
            page.blocks.exclude(pk__in=seen).delete()
            for b in blocks: b.save()
            cms.log(request,page,'Saved visual editor draft, including appearance and block order.')
            return JsonResponse({'document':document(page),'token':token(page),'status':page.status})
    except (ValidationError,ValueError,TypeError) as exc:
        return JsonResponse({'error':' '.join(exc.messages) if isinstance(exc,ValidationError) else 'Invalid editor document.'},status=400)

@require_GET
def media(request):
    cms.require_read(request)
    from django.core.paginator import Paginator
    q=request.GET.get('q','').strip()[:160]
    items=MediaAsset.objects.filter(Q(title__icontains=q)|Q(alt_text__icontains=q)|Q(local_path__icontains=q)).order_by('-pk')
    pages=Paginator(items,36)
    listing=pages.get_page(request.GET.get('p'))
    return JsonResponse({'items':[media_item(x) for x in listing],'page':listing.number,'pages':pages.num_pages})

@require_POST
def upload(request):
    if not may_edit(request.user) or not request.user.has_perm('core.add_mediaasset'): raise PermissionDenied
    image=request.FILES.get('image')
    if not image: return JsonResponse({'error':'Select an image file.'},status=400)
    asset=MediaAsset(title=request.POST.get('title','').strip() or Path(image.name).stem[:180],upload=image,alt_text=request.POST.get('alt','').strip(),
        rights_confirmed=request.POST.get('rights')=='1',license_note=request.POST.get('license','').strip())
    try:
        asset.full_clean()
        asset.save()
    except ValidationError as exc: return JsonResponse({'error':' '.join(exc.messages)},status=400)
    return JsonResponse({'item':media_item(asset)},status=201)

def new_page(site,request):
    cms.require_read(request)
    if not request.user.has_perm('core.add_page'): raise PermissionDenied
    from django import forms
    from django.utils.text import slugify
    can_product=request.user.has_perm('core.view_product') or request.user.has_perm('core.change_product')
    if request.method=='GET' and request.GET.get('shop_product'):
        if not can_product: raise PermissionDenied
        item=get_object_or_404(Product,pk=request.GET['shop_product']) if request.GET['shop_product'].isascii() and request.GET['shop_product'].isdigit() and len(request.GET['shop_product'])<19 else None
        if item is None: raise Http404
        from django.shortcuts import redirect
        return redirect('studio:product_preview',pk=item.pk)
    candidates=Page.objects.filter(Q(blocks__isnull=False)|~Q(body='')|Q(hero__isnull=False)|~Q(excerpt='')).distinct().order_by('title')
    class NewPageForm(forms.Form):
        layout=forms.ChoiceField(required=False,choices=[('blank','Blank'),('journal','Journal article'),('collection','Collection'),('shop','Shop product page'),('detail','Editorial product guide'),('copy','Use an existing page')],widget=forms.RadioSelect)
        product=forms.ModelChoiceField(queryset=Product.objects.order_by('name','sku') if can_product else Product.objects.none(),required=False,empty_label='Select an existing product',label='Link product')
        source=forms.ModelChoiceField(required=False,queryset=candidates,empty_label='Choose a page to copy')
        def clean(self):
            data=super().clean()
            if data.get('layout')=='shop':
                item=data.get('product')
                if not can_product: raise PermissionDenied
                if not item: self.add_error('product','Select the product supplying this page.')
                else:
                    data['title']=data.get('title') or item.name
                    data['kind']='product'
                    data['category']=data.get('category') or item.category
            elif not data.get('title'):
                self.add_error('title','Enter a title.')
            if data.get('layout')=='copy' and not data.get('source'):
                self.add_error('source','Choose a source page.')
            return data
        title=forms.CharField(max_length=220,required=False)
        kind=forms.ChoiceField(choices=[('blog','Blog post'),('standard','Standard page'),('category','Category page'),('product','Product information page')])
        slug=forms.SlugField(max_length=180,required=False,help_text='Optional. Leave blank to generate it from the title.')
        category=forms.ModelChoiceField(queryset=Category.objects.filter(active=True).order_by('name'),required=False)
    initial={'layout':'blank','kind':'standard'}
    pid=request.GET.get('product','')
    if request.method=='GET' and can_product and pid.isascii() and pid.isdigit() and len(pid)<19:
        item=get_object_or_404(Product,pk=pid)
        existing=Page.objects.filter(shop_key=item.family or item.slug).first()
        if existing:
            from django.shortcuts import redirect
            return redirect('studio:cms_visual',pk=existing.pk)
        initial.update(layout='shop',product=item.pk,title=item.name,kind='product',category=item.category_id,
                       slug=('product-'+slugify(item.family or item.slug))[:180])
    source_id=request.GET.get('copy','')
    if request.method=='GET' and source_id.isascii() and source_id.isdigit() and len(source_id)<19:
        source=get_object_or_404(candidates,pk=int(source_id))
        initial.update(layout='copy',source=source.pk,title=('Copy of '+source.title)[:220],
                       kind=source.kind if source.kind in cms.SUPPORTED else 'standard')
    form=NewPageForm(request.POST or None,initial=initial)
    if request.method=='POST' and form.is_valid():
        data=form.cleaned_data
        linked=data.get('product') if data['layout']=='shop' else None
        key=(linked.family or linked.slug) if linked else None
        if linked:
            existing=Page.objects.filter(shop_key=key).first()
            if existing:
                from django.shortcuts import redirect
                return redirect('studio:cms_visual',pk=existing.pk)
        slug=data['slug'] or (('product-'+slugify(key))[:180] if linked else slugify(data['title'])[:174])
        if data['kind']=='blog' and not data['slug'] and not slug.startswith('blog-'): slug='blog-'+slug
        page=Page(title=data['title'],slug=slug,kind=data['kind'],category=data['category'],seo_title=data['title'])
        if linked:
            page.shop_product=linked;page.shop_key=key
            page.seo_title=linked.seo_title or data['title']
            page.seo_description=linked.seo_description or linked.description[:160]
            page.appearance={'theme':'light','width':1100}
            page.shop_design=product_editor.DESIGN_DEFAULTS.copy()
        try:
            with transaction.atomic():
                layout=data['layout']
                source=data['source'] if layout=='copy' else None
                if source:
                    page.appearance=source.appearance
                    page.hero=source.hero
                    page.excerpt=source.excerpt
                    page.body=source.body
                    page.category=page.category or source.category
                page.full_clean();cms.target_path(page);page.save()
                if source:
                    copies=[]
                    for block in source.blocks.all():
                        block.pk=None
                        block.page=page
                        if block.target_id==source.pk: block.target=page
                        copies.append(block)
                    ContentBlock.objects.bulk_create(copies)
                else:
                    presets={
                        'journal':[('heading','Introduction'),('text',''),('image',''),('heading','Key considerations'),('text',''),('separator',''),('faq','Frequently asked question')],
                        'collection':[('heading','Explore the collection'),('card','First design'),('card','Second design'),('separator',''),('heading','Planning your installation'),('text',''),('faq','Frequently asked question')],
                        'shop':[],
                        'detail':[('heading','Overview'),('text',''),('image',''),('heading','Features and benefits'),('text',''),('heading','Specifications'),('table',''),('separator',''),('faq','Frequently asked question')]}
                    ContentBlock.objects.bulk_create([ContentBlock(page=page,position=i*10,kind=k,heading=h) for i,(k,h) in enumerate(presets.get(layout,[]))])
                from django.contrib.admin.models import ADDITION,LogEntry
                LogEntry.objects.log_actions(user_id=request.user.pk,queryset=Page.objects.filter(pk=page.pk),action_flag=ADDITION,change_message='Created a new visual editor draft.')
            from django.shortcuts import redirect
            return redirect('studio:cms_visual',pk=page.pk)
        except ValidationError as exc: form.add_error(None,' '.join(exc.messages))
    return render(request,'studio/new_visual_page.html',{**site.each_context(request),'title':'Create page','form':form,'can_product':can_product,'shop_products':Product.objects.order_by('name','sku') if can_product else Product.objects.none(),
        'product_options':[{ 'id':p.pk,'name':p.name,'sku':p.sku,'variant':p.variant,'category':p.category_id,'slug':('product-'+slugify(p.family or p.slug))[:180]} for p in Product.objects.order_by('name','sku')] if can_product else []})
