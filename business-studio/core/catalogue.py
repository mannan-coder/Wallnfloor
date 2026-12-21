"""Media selection and reviewed storefront output."""
from pathlib import Path
from collections import defaultdict
import json
from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.http import JsonResponse,HttpResponse,Http404
from django.template.loader import render_to_string
from django.urls import reverse
from django.views.decorators.http import require_http_methods,require_GET
from django.shortcuts import get_object_or_404
from django.db.models import Q
from django.utils import timezone
from urllib.parse import urlencode
import secrets
from .models import Product,MediaAsset
from .cms_assets import asset_bytes,local_asset_path
from . import cms, product_editor


@require_http_methods(['GET','POST'])
def images(request):
    if not request.user.has_perm('core.view_mediaasset'):
        raise PermissionDenied
    try:
        if request.method=='POST':
            if not request.user.has_perm('core.add_mediaasset'):
                raise PermissionDenied
            name=request.POST.get('path','')
            path=local_asset_path(name)
            if len(name)>240 or path.suffix.lower() not in {'.jpg','.jpeg','.png','.webp'}:
                raise ValidationError('Select a supported site image.')
            title=path.stem.replace('-',' ')[:180]
            asset=MediaAsset.objects.filter(local_path=name).first()
            if not asset:
                asset=MediaAsset(title=title,alt_text=title,local_path=name)
                asset.full_clean()
                asset.save()
            return JsonResponse(dict(id=asset.pk,title=asset.title,rights=asset.rights_confirmed))
        if 'file' in request.GET:
            name=request.GET['file']
            if not name.startswith('assets/'):
                raise PermissionDenied
            raw,_,mime,_=asset_bytes(MediaAsset(local_path=name))
            return HttpResponse(raw,content_type=mime)
        q=request.GET.get('q','').lower()[:120]
        if request.GET.get('source')=='library':
            from .visual_editor import media_item
            from django.db.models import Q
            records=MediaAsset.objects.filter(Q(title__icontains=q)|Q(local_path__icontains=q)).exclude(local_path='',upload='').order_by('-pk')
            page=Paginator(records,24).get_page(request.GET.get('page'))
            items=[media_item(x) for x in page]
        else:
            root=Path(settings.STUDIO_SITE_ROOT)
            names=sorted(p.relative_to(root).as_posix() for p in (root/'assets').rglob('*')
                if p.suffix.lower() in {'.jpg','.jpeg','.png','.webp'} and not p.is_symlink()
                and p.is_file() and q in str(p.relative_to(root)).lower())
            page=Paginator(names,24).get_page(request.GET.get('page'))
            items=[dict(path=n,title=Path(n).name) for n in page]
        return JsonResponse(dict(items=items,page=page.number,pages=page.paginator.num_pages))
    except (ValidationError,OSError,ValueError):
        return JsonResponse({'error':'Image unavailable. Choose a valid JPG, PNG or WebP.'},status=400)


def package(item,at=None):
    unit,pack=item.effective_prices(at)
    unit_sale=not item.bundles_only and unit<item.price
    pack_sale=item.pack_size>1 and pack<item.bundle_price
    return dict(unit=item.unit,size=item.pack_size,price=float(unit),packPrice=float(pack),
                regularPrice=float(item.price),regularPackPrice=float(item.bundle_price),
                unitSale=unit_sale,packSale=pack_sale,onSale=unit_sale or pack_sale,
                only=item.bundles_only,coverage=float(item.coverage or 1))


def product_assets(item,assets,strict):
    photos=[]
    records=([item.image] if item.image else [])+list(item.gallery.all())
    seen=set()
    for media in records:
        if media.pk in seen: continue
        seen.add(media.pk)
        ref=cms.media_snapshot(media,strict=strict)
        if ref.get('unavailable'):
            raise ValidationError('Unavailable image for '+item.sku)
        raw,_,_,digest=asset_bytes(media)
        if ref['sha256']!=digest:
            raise ValidationError('Store image changed. Refresh and review.')
        assets[ref['name']]=raw
        photos.append(dict(name=ref['name'],alt=ref['alt'] or media.title))
    return photos


def product_data(item,photos,at):
    return dict(name=item.name,sku=item.sku,variant=item.variant,colour=item.colour,
        spec=item.specification,category=item.category.name if item.category else 'Materials',
        stock=item.stock,available=item.available,image=photos[0] if photos else None,
        gallery=photos,description=item.description,brand=item.brand,material=item.material,
        care=item.care,seoTitle=item.seo_title,seoDescription=item.seo_description,**package(item,at))


def snapshot(assets,strict=True,at=None):
    at=at or timezone.now()
    groups=defaultdict(list)
    for p in Product.objects.filter(storefront=True,active=True).select_related('image','category','calculator_rate').prefetch_related('gallery').order_by('name','pk'):
        if p.category and not p.category.active:
            continue
        p.full_clean()
        key=p.family or p.slug
        if len(key)>180 or not key.isascii() or not all(c.isalnum() or c in '-_' for c in key):
            raise ValidationError('Invalid shop URL key.')
        groups[key].append(product_data(p,product_assets(p,assets,strict),at))
    return dict(groups)


def product_order(v):
    return (not v['available'],v['packPrice'] if v['only'] else v['price'],v['sku'])


def product_schema(key,variants,first,path):
    schema={'@context':'https://schema.org','@type':'ProductGroup','productGroupID':key,
            'name':first['name'],'description':first['description'],'hasVariant':[]}
    varying=[]
    if any(v['colour'] for v in variants): varying.append('https://schema.org/color')
    if any(v['spec'] for v in variants): varying.append('https://schema.org/size')
    if varying: schema['variesBy']=varying
    for v in variants:
        url=cms.SITE+path+'?'+urlencode({'sku':v['sku']})
        offer={'@type':'Offer','price':v['packPrice'] if v['only'] else v['price'],'priceCurrency':'PKR','url':url,
               'availability':'https://schema.org/'+('InStock' if v['available'] else 'OutOfStock')}
        entry={'@type':'Product','name':v['name']+' · '+v['variant'],'sku':v['sku'],'url':url,
               'description':v['description'],'offers':offer}
        if v['colour']: entry['color']=v['colour']
        if v['spec']: entry['size']=v['spec']
        if v['brand']: entry['brand']={'@type':'Brand','name':v['brand']}
        if v['material']: entry['material']=v['material']
        if v['gallery']: entry['image']=[cms.SITE+photo['name'] for photo in v['gallery']]
        schema['hasVariant'].append(entry)
    if len(variants)==1:
        return {'@context':'https://schema.org',**schema['hasVariant'][0]}
    return schema


def basket_data(groups):
    return [{k:v[k] for k in ('name','variant','sku','price','unit','size','packPrice','stock','only','regularPrice','regularPackPrice')}
            for rows in groups.values() for v in rows]

def linked_context(page,groups,*,draft=False,nonce=None):
    variants=sorted(groups.get(page.shop_key,[]),key=product_order)
    if not variants:
        raise ValidationError('Activate at least one storefront SKU in this product family before publication.')
    first=next((v for v in variants if v['sku']==page.shop_product.sku),variants[0])
    return dict(first=first,variants=variants,catalogue=basket_data(groups),
                offer_design=product_editor.design(page.shop_design),linked=True,draft=draft,nonce=nonce,
                schema='' if draft else json.dumps(product_schema(page.shop_key,variants,first,cms.target_path(page))).replace('<',r'\u003c'))

def pages(config,published=False):
    groups=config.get('shop',{})
    if not groups:
        return {}
    basket=basket_data(groups)
    cards=[]
    result={}
    for key,variants in groups.items():
        variants=sorted(variants,key=product_order)
        custom=config.get('shop_pages',{}).get(key)
        path=custom or 'product-'+key+'.html'
        first=variants[0]
        cards.append(dict(path=path,first=first,count=len(variants),
            sale=any(v['onSale'] for v in variants),search=" ".join(" ".join((v['name'],v['variant'],v['sku'],v['brand'],v['material'])) for v in variants)))
        if custom: continue
        schema=product_schema(key,variants,first,path)
        result[path]=render_to_string('studio/store.html',dict(first=first,variants=variants,catalogue=basket,
            schema=json.dumps(schema).replace('<',r'\u003c'),canonical=cms.SITE+path,published=published,offer_design=product_editor.DESIGN_DEFAULTS))
    result['shop.html']=render_to_string('studio/store.html',dict(cards=cards,catalogue=basket,published=published,canonical=cms.SITE+'shop.html'))
    return result


def require_product(request):
    if not (request.user.has_perm('core.view_product') or request.user.has_perm('core.change_product')):
        raise PermissionDenied


def draft_variants(key):
    records=product_editor.family_members(key)
    variants=[]
    at=timezone.now()
    for p in records:
        photos=[]
        seen=set()
        for media in ([p.image] if p.image else [])+list(p.gallery.all()):
            if media.pk in seen: continue
            seen.add(media.pk)
            try: asset_bytes(media)
            except ValidationError: continue
            photos.append(dict(name=reverse('studio:product_image',args=[p.pk,media.pk]),alt=media.alt_text or media.title))
        variants.append(product_data(p,photos,at))
    return variants

@require_GET
def product_preview(request,pk):
    """Authenticated preview of saved products, even before storefront activation."""
    require_product(request)
    item=get_object_or_404(Product,pk=pk)
    key=item.family or item.slug
    variants=draft_variants(key)
    first=next(v for v in variants if v['sku']==item.sku)
    nonce=secrets.token_urlsafe(24)
    response=HttpResponse(render_to_string('studio/store.html',dict(first=first,variants=sorted(variants,key=product_order),
        draft=True,published=False,nonce=nonce,offer_design=product_editor.DESIGN_DEFAULTS,edit_url=reverse('studio:core_product_change',args=[pk]))))
    response['X-Robots-Tag']='noindex, nofollow'
    response['Cache-Control']='no-store'
    response['Content-Security-Policy']=f"default-src 'none'; script-src 'nonce-{nonce}'; style-src 'unsafe-inline'; img-src 'self'; base-uri 'none'; object-src 'none'; form-action 'none'; frame-ancestors 'none'"
    return response


@require_GET
def product_image(request,pk,asset_id):
    require_product(request)
    item=get_object_or_404(Product,pk=pk)
    asset=get_object_or_404(MediaAsset,pk=asset_id)
    if item.image_id!=asset_id and not item.gallery.filter(pk=asset_id).exists():
        raise Http404
    try: raw,_,mime,_=asset_bytes(asset)
    except ValidationError: raise Http404
    response=HttpResponse(raw,content_type=mime)
    response['Content-Security-Policy']="default-src 'none'; sandbox"
    response['X-Content-Type-Options']='nosniff'
    response['Cache-Control']='no-store'
    return response
