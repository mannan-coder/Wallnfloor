from django.core.exceptions import PermissionDenied,ValidationError
from django.http import HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_http_methods
from . import cms
from .models import Page
from .native_site import build_bundle,load_config

@require_http_methods(['GET','POST'])
def staging(request,site):
    cms.require_read(request)
    can_export=request.user.has_perms(['core.change_menulink','core.approve_page_revision'])
    error=''
    warnings=[]
    try:
        if request.method=='POST':
            if not can_export:raise PermissionDenied
            data,_=build_bundle()
            response=HttpResponse(data,content_type='application/zip')
            response['Content-Disposition']='attachment; filename="wallnfloor-native-navigation-staging.zip"'
            return response
        _,_,warnings=load_config()
    except (ValidationError,OSError,UnicodeError) as exc:
        error='; '.join(exc.messages) if isinstance(exc,ValidationError) else 'Missing or unreadable original source. Check the website checkout.'
    return render(request,'studio/native_site.html',{**site.each_context(request),
        'title':'Original website preview & staging','error':error,'warnings':warnings,
        'pages':Page.objects.exclude(source_path='').order_by('title'),'can_export':can_export},
        status=422 if error else 200)
