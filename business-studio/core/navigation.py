from django import forms
from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_http_methods
import json
from . import cms
from .models import SiteLayout, MenuLink, Page, MediaAsset

AREAS = tuple(dict(MenuLink._meta.get_field('location').choices))
DEFAULTS = dict(header_position='center',footer_position='left',header_width=182,
                footer_width=150,header_mobile=148,footer_mobile=132,
                footer_style='line',footer_text='',drawer_label='Menu',
                header_visible=True,footer_visible=True,sound_visible=True)


class Options(forms.Form):
    footer_style=forms.ChoiceField(choices=[(x,x) for x in ('line','stack','columns')])
    footer_text=forms.CharField(max_length=240,required=False)
    drawer_label=forms.CharField(max_length=30)
    sound_visible=forms.BooleanField(required=False)
    for area in ('header','footer'):
        locals()[area+'_position']=forms.ChoiceField(choices=[(x,x) for x in ('left','center','right')])
        locals()[area+'_visible']=forms.BooleanField(required=False)
        locals()[area+'_width']=forms.IntegerField(min_value=60,max_value=320)
        locals()[area+'_mobile']=forms.IntegerField(min_value=60,max_value=220)
        locals()[area+'_logo']=forms.ModelChoiceField(queryset=MediaAsset.objects.filter(source_url=''),required=False)


def current():
    return SiteLayout.objects.select_related('header_logo','footer_logo').filter(pk=1).first() or SiteLayout(pk=1)


def decorate(nav, layout, strict=False):
    nav['style']={**DEFAULTS,**layout.options}
    for area in ('header','footer'):
        key=area+'_logo'
        nav[key]=cms.media_snapshot(getattr(layout,key),strict) if nav['style'][area+'_visible'] else None
        links=nav[area]
        cut=(len(links)+1)//2 if nav['style'][area+'_position']=='center' and nav['style'][area+'_visible'] else len(links)
        nav[area+'_start']=links[:cut]
        nav[area+'_end']=links[cut:]
    return nav


def state(layout, rows):
    return {'options':{**DEFAULTS,**layout.options,'header_logo':layout.header_logo_id,
                       'footer_logo':layout.footer_logo_id},
            'links':[dict(id=r.pk,label=r.label,location=r.location,page=r.page_id,
                          external_url=r.external_url,active=r.active,appearance=r.appearance,placement=r.placement,
                          button_size=r.button_size,new_tab=r.new_tab,action=r.action,
                          contact_value=r.contact_value,contact_message=r.contact_message) for r in rows]}


@require_http_methods(['GET','POST'])
@transaction.atomic
def builder(request,site):
    cms.require_read(request)
    if request.method=='POST':
        SiteLayout.objects.get_or_create(pk=1)
        layout=SiteLayout.objects.select_for_update().get(pk=1)
    else:
        layout=current()
    qs=MenuLink.objects.order_by('location','position','pk')
    rows=list(qs.select_for_update() if request.method=='POST' else qs)
    original=state(layout,rows)
    token=cms.digest_snapshot(original)
    if request.method=='GET':
        data={'state':original,'token':token,
              'pages':list(Page.objects.order_by('title').values('id','title','slug')),
              'media':[dict(id=m.pk,title=m.title,alt=m.alt_text,url=reverse('studio:cms_image',args=[m.pk]))
                       for m in MediaAsset.objects.filter(source_url='').order_by('title')],
              'area':request.GET.get('location__exact','header'),
              'nativePreview':'http://127.0.0.1:8091/',
              'canUpload':request.user.has_perms(['core.change_page','core.add_mediaasset']),
              'canAdd':request.user.has_perm('core.add_menulink'),
              'canDelete':request.user.has_perm('core.delete_menulink')}
        return render(request,'studio/navigation.html',{**site.each_context(request),
                      'title':'Navigation & logos','data':data})
    if not request.user.has_perm('core.change_menulink'):
        return JsonResponse({'error':'Menu editing permission required.'},status=403)
    try:
        body=json.loads(request.body)
        if body['token']!=token:
            return JsonResponse({'error':'Another editor saved changes. Reload before editing again.'},status=409)
        form=Options({'sound_visible':True,**body['options']})
        if not form.is_valid():
            raise ValidationError('; '.join(f'{k}: {v[0]}' for k,v in form.errors.items()))
        options=form.cleaned_data
        layout.header_logo=options.pop('header_logo')
        layout.footer_logo=options.pop('footer_logo')
        layout.options=options
        links=body['links']
        if not isinstance(links,list) or len(links)>500:
            raise ValidationError('Use at most 500 links.')
        pending={r.pk:r for r in rows}
        positions=dict.fromkeys(AREAS,0)
        changes=[]
        for item in links:
            key=item.get('id')
            if key is None and not request.user.has_perm('core.add_menulink'):
                return JsonResponse({'error':'Cannot add links.'},status=403)
            row=pending.pop(key) if key is not None else MenuLink()
            row.location=item['location']
            positions[row.location]+=10
            row.position=positions[row.location]
            row.label=item['label'].strip()
            row.active=item['active']
            row.page_id=item['page'] or None
            row.external_url=item['external_url'].strip()
            row.placement=item.get('placement','auto')
            row.appearance=item.get('appearance','link')
            row.button_size=item.get('button_size','compact')
            row.new_tab=item.get('new_tab',False)
            row.action=item.get('action','link')
            row.contact_value=item.get('contact_value','').strip()
            row.contact_message=item.get('contact_message','').strip()
            row.full_clean()
            changes.append(row)
        if pending and not request.user.has_perm('core.delete_menulink'):
            return JsonResponse({'error':'Cannot remove links.'},status=403)
    except (ValueError,TypeError,KeyError,AttributeError,ValidationError,OverflowError) as exc:
        return JsonResponse({'error':' '.join(exc.messages) if isinstance(exc,ValidationError) else 'Invalid menu. Check destinations and refresh.'},status=400)
    layout.save()
    MenuLink.objects.filter(pk__in=pending).delete()
    for row in changes: row.save()
    from django.contrib.admin.models import LogEntry, CHANGE
    LogEntry.objects.log_actions(user_id=request.user.pk,queryset=SiteLayout.objects.filter(pk=1),
        action_flag=CHANGE,change_message=f'Updated global navigation and branding. {len(changes)} links, {len(pending)} removed.')
    saved=state(layout,list(qs.all()))
    return JsonResponse({'state':saved,'token':cms.digest_snapshot(saved)})
