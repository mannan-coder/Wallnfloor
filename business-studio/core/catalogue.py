"""Media selection and reviewed storefront output."""
from pathlib import Path
from collections import defaultdict
import json
from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.http import JsonResponse,HttpResponse
from django.template.loader import render_to_string
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from .models import Product,MediaAsset
from .cms_assets import asset_bytes,local_asset_path
from . import cms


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


def package(item):
    return dict(unit=item.unit,size=item.pack_size,packPrice=float(item.bundle_price),
                only=item.bundles_only,coverage=float(item.coverage or 1))


def snapshot(assets,strict=True):
    groups=defaultdict(list)
    for p in Product.objects.filter(storefront=True,active=True).select_related('image','category','calculator_rate').order_by('name','pk'):
        if p.category and not p.category.active:
            continue
        p.full_clean()
        image=None
        if p.image:
            ref=cms.media_snapshot(p.image,strict=strict)
            if ref.get('unavailable'):
                raise ValidationError('Unavailable image for '+p.sku)
            raw,_,_,digest=asset_bytes(p.image)
            if ref['sha256']!=digest:
                raise ValidationError('Store image changed. Refresh and review.')
            assets[ref['name']]=raw
            image=dict(name=ref['name'],alt=ref['alt'])
        key=p.family or p.slug
        if len(key)>180 or not key.isascii() or not all(c.isalnum() or c in '-_' for c in key):
            raise ValidationError('Invalid shop URL key.')
        groups[key].append(dict(name=p.name,sku=p.sku,variant=p.variant,colour=p.colour,
            spec=p.specification,category=p.category.name if p.category else 'Materials',
            price=float(p.price),stock=p.stock,available=p.available,image=image,
            description=p.description,**package(p)))
    return dict(groups)


def pages(config,published=False):
    groups=config.get('shop',{})
    if not groups:
        return {}
    basket=[{k:v[k] for k in ('name','variant','sku','price','unit','size','packPrice','stock','only')}
            for rows in groups.values() for v in rows]
    cards=[]
    result={}
    for key,variants in groups.items():
        variants=sorted(variants,key=lambda v:(not v['available'],v['packPrice'] if v['only'] else v['price'],v['sku']))
        path='product-'+key+'.html'
        first=variants[0]
        cards.append(dict(path=path,first=first,count=len(variants),search=" ".join(v["name"]+" "+v["variant"]+" "+v["sku"] for v in variants)))
        schema={'@context':'https://schema.org','@type':'ProductGroup','productGroupID':key,
                'name':first['name'],'variesBy':['https://schema.org/color','https://schema.org/size'],'hasVariant':[]}
        for i,v in enumerate(variants):
            url=cms.SITE+path+'?option='+str(i)
            offer=dict(price=v['packPrice'] if v['only'] else v['price'],priceCurrency='PKR',url=url,
                       availability='https://schema.org/'+('InStock' if v['available'] else 'OutOfStock'))
            offer['@type']='Offer'
            entry={'@type':'Product','name':v['name']+' · '+v['variant'],'sku':v['sku'],'url':url,
                   'color':v['colour'],'size':v['spec'],'offers':offer}
            if v['image']: entry['image']=cms.SITE+v['image']['name']
            schema['hasVariant'].append(entry)
        result[path]=render_to_string('studio/store.html',dict(first=first,variants=variants,catalogue=basket,
            schema=json.dumps(schema).replace('<',r'\u003c'),canonical=cms.SITE+path,published=published))
    result['shop.html']=render_to_string('studio/store.html',dict(cards=cards,catalogue=basket,published=published,canonical=cms.SITE+'shop.html'))
    return result
