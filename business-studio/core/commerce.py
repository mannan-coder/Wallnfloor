"""Build calculator snapshots from verified rates and linked, available SKUs."""
from hashlib import sha256
from html import escape
import json
import re
from django.core.exceptions import ValidationError

from . import cms, catalogue
from .cms_assets import asset_bytes
from .models import CalculatorRate, Product, UNITS


def snapshot(root, assets,strict=True):
    rates=[]
    for rate in CalculatorRate.objects.filter(verified=True).order_by('category','tier'):
        rate.full_clean()
        rates.append(dict(category=rate.category,tier=rate.tier,min=float(rate.minimum),
                          max=float(rate.maximum),installPct=float(rate.installation_pct/100),
                          wastage=float(rate.wastage_pct)))
    if not rates:
        return None
    products=[]
    records=Product.objects.filter(active=True,stock__gt=0,calculator_rate__verified=True).select_related(
        'calculator_rate','category','image').order_by('name','pk')
    for item in records:
        if item.category and not item.category.active:
            continue
        if not item.available: continue
        item.full_clean()
        rate=item.calculator_rate
        image=None
        if item.image:
            ref=cms.media_snapshot(item.image,strict=strict)
            if ref.get('unavailable'):
                raise ValidationError('Unavailable image for '+item.sku)
            data,_,_,digest=asset_bytes(item.image)
            if ref['sha256']!=digest:
                raise ValidationError('Product image changed during export.')
            assets[ref['name']]=data
            image=dict(name=ref['name'],alt=ref['alt'])
        products.append(dict(category=rate.category,tier=rate.tier,key=f'sku-{item.pk}',
                             price=float(item.price),name=item.name+(' · '+item.variant if item.colour or item.specification else ''),sku=item.sku,**catalogue.package(item),
                             description=item.description,stock=item.stock,image=image))
    scripts={}
    for script in ('cost-calculator','calculator-report'):
        data=(root/'assets'/'js'/(script+'.js')).read_bytes()
        name='cms-assets/'+script+'-'+sha256(data).hexdigest()+'.js'
        assets[name]=data
        scripts[script]=name
    return dict(rates=rates,products=products,scripts=scripts)


def money(value):
    return f'{value:,.2f}'.rstrip('0').rstrip('.')


def render(path,html,config):
    data=config.get('commerce')
    if not data or not path.endswith('-calculator.html'):
        return html
    category=path.removesuffix('-calculator.html')
    room=category=='interior-cost'
    categories={'wallpaper','flooring','ceiling','moulding'} if room else {category}
    rates=[r for r in data['rates'] if r['category'] in categories]
    if not rates:
        return html
    products=[p for p in data['products'] if p['category']==category]
    payload=json.dumps(dict(rates=rates,products=products),ensure_ascii=True,separators=(',',':')).replace('<',r'\u003c')
    for script,name in data['scripts'].items():
        if room and script=='calculator-report':
            continue
        pattern=r'<script src="assets/js/'+script+r'\.js[^"]*"[^>]*></script>'
        tag=f'<script src="{name}"'+(' defer' if script=='calculator-report' else '')+'></script>'
        if script=='cost-calculator':
            tag='<script id="wf-pricing" type="application/json">'+payload+'</script>'+tag
        html,count=re.subn(pattern,lambda _:tag,html)
        if count!=1:
            raise ValidationError('Calculator script missing or duplicated: '+path)
    if room:
        return (html.replace('10% allowance','Tier-specific allowance')
                .replace('a fixed Tier-specific','a tier-specific')
                .replace("'10% cutting allowance'","fmt(r.wastage)+'% cutting allowance'")
                .replace('r.area*waste/100','r.area*r.wastage/100')
                .replace('WFCalc.RATES[r.category].installPct*100','r.installPct*100')
                .replace("tier, applicable cutting allowance '+waste+'%. ","tier. "))
    options=''
    for item in products:
        label=escape(item['name']+' · '+item['sku'])
        if item['only']:
            options+=f'<option value="{item["key"]}">{label} — PKR {money(item["packPrice"])} / bundle of {item["size"]}</option>'
            continue
        options+=f'<option value="{item["key"]}">{label} — PKR {money(item["price"])} / {escape(item["unit"])}</option>'
    if options:
        options='<optgroup label="Available products">'+options+'</optgroup>'
    html,count=re.subn(r'(<select id="c-tier">.*?)(</select>)',lambda m:m[1]+options+m[2]+
        '<p id="wf-product-info" aria-live="polite" style="white-space:normal;overflow-wrap:anywhere"></p>',html,flags=re.S)
    if count!=1:
        raise ValidationError('Missing tier selector: '+path)
    for rate in rates:
        price='PKR '+money(rate['min'])+' – '+money(rate['max'])
        pattern='(<span class="wf-rate-tier">'+rate['tier']+'</span><h3>[^<]*</h3><span class="wf-rate-number">)[^<]*'
        html,count=re.subn(pattern,lambda m:m[1]+price,html)
        if count!=1:
            raise ValidationError('Check price cards for '+path)
    html=re.sub(r'Installation is priced at [\d.]+% of material cost','Installation follows the selected tier',html)
    html=re.sub(r'Standard installation allowance: [\d.]+% of material cost','See the selected tier for installation',html)
    return (html.replace('an indicative 15% installation allowance','the selected installation allowance')
            .replace(' Prices last reviewed September 2026.','')
            .replace('10% cutting allowance','Tier-specific cutting allowance')
            .replace('A fixed 10% allowance','A tier-specific allowance')
            .replace('Full drops, 10% allowance','Full drops, the selected allowance')
            .replace('this estimator returns 12 rolls','this example requires 12 rolls'))
