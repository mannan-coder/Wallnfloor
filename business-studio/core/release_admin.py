from datetime import datetime
from django import forms
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from . import releases as service
from .models import Page


def history(base):
    return {service.read(path)['previous'] for path in base.glob('event-*.signed')}


def action(request,base):
    post=request.POST
    mode=post.get('action')
    expected=post.get('current','')
    pending=base/'pending.signed'
    with service.locked(base):
        if expected!=service.current(base):
            raise ValidationError('Refresh the current release first.')
        if mode=='cancel':
            if not pending.exists() or service.read(pending)['name']!=post.get('job'):
                raise ValidationError('Schedule changed. Refresh first.')
            pending.unlink()
            return 'Scheduled release cancelled.'
        if pending.exists():
            raise ValidationError('Cancel the pending release first.')
        if mode=='restore':
            name=post.get('backup')
            if name not in history(base) or name==expected:
                raise ValidationError('Select a previous published backup.')
            service.verify(base,name)
            service.switch(base,name,expected,request.user,'restore')
            return 'Website restored from the selected backup.'
        if mode not in ('publish','schedule') or post.get('confirm')!='yes':
            raise ValidationError('Confirm the release before continuing.')
        if mode=='schedule':
            due=forms.DateTimeField().clean(post.get('due'))
            if due<=timezone.now():
                raise ValidationError('Choose a future date and time.')
        config,_,_=service.native_site.load_config()
        if service.cms.digest_snapshot(config)!=post.get('config'):
            raise ValidationError('Navigation, products or pricing changed. Preview and refresh first.')
        record=service.prepare(base,post.getlist('revision'),request.user,expected,post.getlist('remove'),post.get('config'))
        if mode=='schedule':
            service.write(pending,dict(name=record['name'],due=due.timestamp()))
            return 'Scheduled. The publication worker must be running.'
        service.switch(base,record['name'],expected,request.user,'publish')
        return 'Release activated. The previous version is available under Backups.'


@require_http_methods(['GET','POST'])
def panel(request,site):
    service.require_publisher(request.user)
    context={**site.each_context(request),'title':'Publish website'}
    try:
        base=service.root()
        if request.method=='POST':
            messages.success(request,action(request,base))
            return redirect('studio:publish_site')
        name=service.current(base)
        active={} if name=='baseline' else service.metadata(base,name)['pages']
        backups=[service.metadata(base,n) for n in history(base) if n!=name]
        if (base/'pending.signed').exists():
            job=service.read(base/'pending.signed')
            context.update(job=job['name'],due=datetime.fromtimestamp(job['due'],timezone.get_current_timezone()))
        rows=[]
        for page in Page.objects.filter(status='approved').prefetch_related('revisions').order_by('-updated_at'):
            latest=next(iter(page.revisions.all()),None)
            if latest:
                path=page.slug+'.html'
                rows.append(dict(title=page.title,path=path,key=latest.pk,checked=active.get(path)==latest.pk,
                                 replaces=bool(page.source_path)))
        config,_,warnings=service.native_site.load_config()
        context.update(shop=config.get('shop'),pricing=config.get("commerce"),current=name,active=active,rows=rows,warnings=warnings,
                       config=service.cms.digest_snapshot(config),sandbox=(base/'.local-test-only').exists(),
                       backups=sorted(backups,key=lambda x:x['created'],reverse=True))
    except (ValidationError,OSError) as exc:
        error=' '.join(exc.messages) if isinstance(exc,ValidationError) else 'Release storage unavailable. Check disk space and permissions.'
        if request.method=='POST':
            messages.error(request,error)
            return redirect('studio:publish_site')
        context['error']=error
    return render(request,'studio/publish.html',context)
