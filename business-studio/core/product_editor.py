"""Shared validation and editing for linked pages and SKU creation."""
from decimal import Decimal, InvalidOperation
import re
from django import forms
from django.core.exceptions import ValidationError, PermissionDenied
from django.db.models import Q
from django.forms import modelform_factory
from django.utils import timezone
from django.utils.text import slugify
from .models import Product, MediaAsset

MODES=(('pieces','Pieces / single units only'),('bundles','Full bundles only'),('both','Pieces and full bundles'))
DESIGN_DEFAULTS={'layout':'split','placement':'before','gallery':True,'specs':True,'care':True,
    'image_fit':'cover','actions':'both','title_color':'','description_color':'','price_color':'','button_color':'','button_text_color':''}
COLOR_KEYS=('title_color','description_color','price_color','button_color','button_text_color')
EDIT_FIELDS=('name','colour','specification','description','brand','material','care','price','pack_size','pack_price',
             'bundles_only','sale_price','sale_pack_price','sale_starts','sale_ends','image','gallery')
PRICE_FIELDS=('price','pack_price','sale_price','sale_pack_price')

def family_members(key):
    return Product.objects.filter(Q(family=key)|Q(family='',slug=key)).select_related('image','category','calculator_rate').prefetch_related('gallery').order_by('pk')

def design(raw):
    if not isinstance(raw,dict): raise ValidationError('Invalid product layout.')
    data={**DESIGN_DEFAULTS,**raw}
    if data['layout'] not in ('split','stacked','reverse') or data['placement'] not in ('before','after'):
        raise ValidationError('Choose a valid product layout and placement.')
    if any(type(data[k]) is not bool for k in ('gallery','specs','care')):
        raise ValidationError('Invalid product section settings.')
    if data['image_fit'] not in ('cover','contain') or data['actions'] not in ('both','shop','quote'):
        raise ValidationError('Choose valid gallery and customer actions.')
    for key in COLOR_KEYS:
        if not isinstance(data[key],str) or (data[key] and not re.fullmatch(r'#[0-9a-fA-F]{6}',data[key])):
            raise ValidationError('Use a valid six-digit hex colour.')
    return {k:data[k] for k in DESIGN_DEFAULTS}

def snapshot_design(raw):
    """Keep existing approved revision digests stable when new controls use defaults."""
    data=design(raw)
    return {key:value for key,value in data.items() if key in ("layout","placement","gallery","specs","care") or value!=DESIGN_DEFAULTS[key]}

def editing_data(p):
    data={k:getattr(p,k) for k in EDIT_FIELDS if k not in ('image','gallery','sale_starts','sale_ends')}
    for k in PRICE_FIELDS:
        data[k]='' if data[k] is None else str(data[k])
    for k in ('sale_starts','sale_ends'):
        d=getattr(p,k);data[k]=timezone.localtime(d).isoformat(timespec='seconds') if d else ''
    return dict(data,id=p.pk,sku=p.sku,unit=p.unit,stock=p.stock,selling_mode=p.selling_mode,
        active=p.active,storefront=p.storefront,image=p.image_id,gallery=list(p.gallery.order_by('pk').values_list('pk',flat=True)))

def document(page):
    return {'key':page.shop_key,'anchor':page.shop_product_id,'design':design(page.shop_design),'variants':[editing_data(p) for p in family_members(page.shop_key)]}

def normalize_mode(data,mode):
    if mode not in dict(MODES): raise ValidationError('Choose pieces, bundles or both.')
    data['bundles_only']=mode=='bundles'
    if mode=='pieces':
        data.update(pack_size=1,pack_price=None,sale_pack_price=None)
    else:
        try: size=int(data.get('pack_size'))
        except (ValueError,TypeError): raise ValidationError('Enter a whole bundle size of at least 2 items.')
        if size<2: raise ValidationError('Bundles require at least 2 items.')
    if mode=='bundles':
        data['sale_price']=None
    if mode=='bundles' and not data.get('price') and data.get('pack_price') and data.get('pack_size'):
        try: data['price']=str((Decimal(str(data['pack_price']))/int(data['pack_size'])).quantize(Decimal('.01')))
        except (InvalidOperation,ValueError,TypeError,ZeroDivisionError): pass
    return data

def save_document(page,raw,user):
    if not isinstance(raw,dict) or raw.get('key')!=page.shop_key or raw.get('anchor')!=page.shop_product_id:
        raise ValidationError('The linked product cannot be changed here.')
    page.shop_design=design(raw.get('design'))
    records=list(family_members(page.shop_key).select_for_update(of=('self',)))
    rows=raw.get('variants')
    if not isinstance(rows,list) or len(rows)!=len(records) or any(not isinstance(row,dict) or type(row.get('id')) is not int for row in rows):
        raise ValidationError('Product options changed. Reload the editor.')
    by_id={row['id']:row for row in rows}
    if set(by_id)!={p.pk for p in records}: raise ValidationError('Invalid product options.')
    form_class=modelform_factory(Product,fields=EDIT_FIELDS)
    for p in records:
        row=by_id[p.pk]; old=editing_data(p)
        original={k:old[k] for k in EDIT_FIELDS}
        current={k:row.get(k) for k in EDIT_FIELDS}
        if current==original and row.get('selling_mode')==old['selling_mode']: continue
        if not user.has_perm('core.change_product'): raise PermissionDenied
        mode=row.get('selling_mode')
        normalize_mode(current,mode)
        form=form_class(current,instance=p)
        if not form.is_valid():
            raise ValidationError(f'{p.sku}: '+ ' '.join(f'{form.fields[k].label if k in form.fields else k}: {", ".join(v)}' for k,v in form.errors.items()))
        form.save()
        from django.contrib.admin.models import LogEntry, CHANGE
        LogEntry.objects.log_actions(user_id=user.pk,queryset=Product.objects.filter(pk=p.pk),action_flag=CHANGE,change_message='Updated from linked visual product page.')

def new_colours(base,rows):
    """Create validated but unsaved SKU objects. All fields are validated before any stock is written."""
    if rows in (None,[]): return []
    if not isinstance(rows,list) or len(rows)>30:
        raise ValidationError('Add up to 30 colours in one save.')
    family=base.family or base.slug
    existing=family_members(family)
    identities={(p.colour.casefold().strip(),p.specification.casefold().strip()) for p in existing if p.pk!=base.pk}
    identities.add((base.colour.casefold().strip(),base.specification.casefold().strip()))
    skus={base.sku.casefold()};slugs={base.slug}
    result=[]
    for i,row in enumerate(rows,1):
        if not isinstance(row,dict): raise ValidationError(f'Colour {i}: invalid row.')
        def string(k,default='',limit=180):
            value=row.get(k,default)
            if not isinstance(value,str) or len(value)>limit: raise ValidationError(f'Colour {i}: invalid {k}.')
            return value.strip()
        colour=string('colour',limit=80)
        if not colour: raise ValidationError(f'Colour {i}: enter a colour name.')
        spec=string('specification',base.specification) or base.specification
        identity=(colour.casefold(),spec.casefold())
        if identity in identities: raise ValidationError(f'Colour {i}: this colour and specification already exists.')
        identities.add(identity)
        suffix=slugify(colour+'-'+spec)[:48]
        sku=string('sku',limit=80) or (base.sku[:49]+'-'+(slugify(colour)[:25] or str(i)).upper())[:80]
        slug=(base.slug[:130]+'-'+(suffix or str(i)))[:180]
        if sku.casefold() in skus or slug in slugs or Product.objects.filter(Q(sku__iexact=sku)|Q(slug=slug)).exists():
            raise ValidationError(f'Colour {i}: give this option a unique SKU and colour/specification.')
        skus.add(sku.casefold());slugs.add(slug)
        def amount(k,default):
            val=string(k,limit=30)
            if not val: return default
            try:
                d=Decimal(val)
                if not d.is_finite(): raise InvalidOperation()
                return d
            except (InvalidOperation,ValueError): raise ValidationError(f'Colour {i}: enter a valid {k}.')
        try: stock=int(string('stock',limit=10) or '0')
        except ValueError: raise ValidationError(f'Colour {i}: enter whole-unit stock.')
        if not 0<=stock<=2147483647: raise ValidationError(f'Colour {i}: opening stock is out of range.')
        data={f.attname:getattr(base,f.attname) for f in Product._meta.concrete_fields
              if not f.primary_key and f.name not in ('sku','slug','family','colour','specification','stock','price','pack_price','sale_price','sale_pack_price','sale_starts','sale_ends')}
        child=Product(**data,sku=sku,slug=slug,family=family,colour=colour,specification=spec,
            stock=stock,price=amount('price',base.price),pack_price=amount('pack_price',base.pack_price) if base.selling_mode!='pieces' else None,
            sale_price=None,sale_pack_price=None,sale_starts=None,sale_ends=None)
        try: child.full_clean()
        except ValidationError as exc: raise ValidationError(f'Colour {i} ({colour}): '+ ' '.join(exc.messages))
        result.append(child)
    return result
