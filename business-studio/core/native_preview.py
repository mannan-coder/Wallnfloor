"""Read-only original site preview on a separate origin; no admin or write APIs."""
import mimetypes
from pathlib import Path, PurePosixPath
from django.conf import settings
from django.core.exceptions import ValidationError
from django.http import FileResponse, HttpResponse, HttpResponseNotFound, HttpResponseForbidden, HttpResponseNotAllowed
from .models import Page
from .native_site import load_config,render_file

CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
       "style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; "
       "font-src 'self' data:; media-src 'self' blob:; connect-src 'self'; "
       "frame-src 'none'; object-src 'none'; form-action 'none'; frame-ancestors 'none'; base-uri 'self'")
PUBLIC_SUFFIXES={'.js','.mjs','.css','.json','.woff','.woff2','.ttf','.otf','.png','.jpg','.jpeg',
                 '.webp','.gif','.svg','.ico','.mp4','.webm','.mp3','.wav','.ogg','.avif','.pdf'}
PUBLIC_FILES={'support.js','gtm-config.js','favicon.ico','favicon-16.png','favicon-32.png','apple-touch-icon.png'}

def guarded(response):
    response['Content-Security-Policy']=CSP
    response['X-Robots-Tag']='noindex, nofollow'
    response['Cache-Control']='no-store'
    response['Cross-Origin-Opener-Policy']='same-origin'
    return response

def preview(request,filename='index.html'):
    if request.META.get('REMOTE_ADDR') not in ('127.0.0.1','::1'):
        return guarded(HttpResponseForbidden('Local preview only.'))
    if request.method not in ('GET','HEAD'):
        return guarded(HttpResponseNotAllowed(['GET','HEAD']))
    parts=PurePosixPath(filename)
    if filename.startswith('/') or '\\' in filename or any(p in ('.','..') or p.startswith('.') for p in parts.parts):
        return guarded(HttpResponseNotFound())
    root=Path(settings.STUDIO_SITE_ROOT).resolve()
    candidate=(root/filename).resolve()
    if not candidate.is_relative_to(root):
        return guarded(HttpResponseNotFound())
    if filename=='robots.txt':
        return guarded(HttpResponse('User-agent: *\nDisallow: /\n',content_type='text/plain'))
    try:
        if len(parts.parts)==1 and (filename=='shop.html' or filename.startswith('product-')):
            from .catalogue import pages
            config,_,_=load_config()
            generated=pages(config)
            if filename=='shop.html' and not generated:
                from django.template.loader import render_to_string
                return guarded(HttpResponse(render_to_string('studio/store.html',{'cards':[],'catalogue':[],'empty_store':True})))
            if filename in generated:
                return guarded(HttpResponse(generated[filename],content_type='text/html; charset=utf-8'))
        if len(parts.parts)==1 and filename.endswith('.html') and Page.objects.filter(source_path=filename).exists():
            config,_,_=load_config()
            return guarded(HttpResponse(render_file(filename,config),content_type='text/html; charset=utf-8'))
        if parts.parts and parts.parts[0]=='cms-assets':
            _,assets,_=load_config()
            if filename in assets:
                return guarded(HttpResponse(assets[filename],content_type=mimetypes.guess_type(filename)[0] or 'application/octet-stream'))
        if candidate.is_file() and (filename in PUBLIC_FILES or
              (parts.parts and parts.parts[0] in ('assets','_ds') and candidate.suffix.lower() in PUBLIC_SUFFIXES)):
            return guarded(FileResponse(candidate.open('rb'),content_type=mimetypes.guess_type(filename)[0] or 'application/octet-stream'))
    except (ValidationError,OSError,UnicodeError):
        return guarded(HttpResponse('Original preview is not available for this file. Check source files and run sync_site in Business Studio.',status=422,content_type='text/plain'))
    return guarded(HttpResponseNotFound())
