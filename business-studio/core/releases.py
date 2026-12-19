"""Static releases. Only current/ is public. Keep state and backups private."""
from contextlib import contextmanager
from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
import re
import shutil
from uuid import uuid4
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core import signing
from django.core.exceptions import ValidationError, PermissionDenied
from django.utils import timezone

from . import cms, native_site

SALT = 'wallnfloor.release.v1'


def require_publisher(user):
    if not (user.is_active and user.is_staff and user.is_superuser):
        raise PermissionDenied
    if not cms.can_read(user):
        raise PermissionDenied


def root():
    value = getattr(settings, 'STUDIO_RELEASE_ROOT', '')
    if not value or os.name != 'posix':
        raise ValidationError('Publishing needs a configured Linux release directory.')
    base = Path(value)
    source = Path(settings.STUDIO_SITE_ROOT).resolve()
    if not base.is_absolute() or base.resolve()!=base or source in base.parents or base in source.parents or source==base:
        raise ValidationError('Use a separate absolute release directory outside the checkout.')
    if not (base/'baseline').is_dir() or (base/'baseline').is_symlink():
        raise ValidationError('Install a clean public site copy in baseline first.')
    if not settings.DEBUG and settings.SECRET_KEY=='development-only-insecure-do-not-deploy':
        raise ValidationError('Configure a private signing key first.')
    if settings.DEBUG and not (base/'.local-test-only').is_file():
        raise ValidationError('Live publication requires production settings.')
    return base


@contextmanager
def locked(base):
    import fcntl
    with (base/'.lock').open('a+') as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValidationError('A publication is running. Try again shortly.')
        yield


def write(path, value):
    tmp = path.with_name('.'+uuid4().hex)
    tmp.write_text(signing.dumps(value, salt=SALT, compress=True), encoding='utf8')
    os.replace(tmp, path)


def read(path):
    try:
        return signing.loads(path.read_text(encoding='utf8'), salt=SALT)
    except signing.BadSignature as exc:
        raise ValidationError('Release signature mismatch. Check the backup.') from exc


def current(base):
    link = base/'current'
    if not link.is_symlink():
        raise ValidationError('Initialize current as a relative link to baseline.')
    name = os.readlink(link)
    validate_name(name)
    return name


def validate_name(name):
    if not re.fullmatch(r'baseline|release-[a-f0-9]{32}',name):
        raise ValidationError('Invalid release identifier.')


def inventory(folder):
    if folder.is_symlink() or not folder.is_dir():
        raise ValidationError('Missing release directory.')
    files = {}
    for path in sorted(folder.rglob('*')):
        if path.is_symlink() or path.name in ('.git','.env','business-studio','db.sqlite3') or path.suffix.lower() in ('.py','.sqlite3','.pem'):
            raise ValidationError('Only static public files belong in the baseline.')
        if path.is_dir():
            continue
        if not path.is_file():
            raise ValidationError('Unsupported release file.')
        digest = sha256()
        with path.open('rb') as src:
            for data in iter(lambda:src.read(1048576), b''):
                digest.update(data)
        files[path.relative_to(folder).as_posix()] = digest.hexdigest()
    if 'index.html' not in files or 'sitemap.xml' not in files:
        raise ValidationError('Missing homepage or sitemap.')
    return files


def metadata(base,name):
    validate_name(name)
    record = read(base/(name+'.signed'))
    if record['name'] != name:
        raise ValidationError('Incorrect release record.')
    return record


def verify(base,name):
    record = metadata(base,name)
    if inventory(base/name)!=record['files']:
        raise ValidationError('Release files changed. Restore an intact backup.')
    return record


def switch(base,name,expected,user,action):
    if current(base)!=expected:
        raise ValidationError('Current release changed. Refresh before publishing.')
    temp = base/('.next-'+uuid4().hex)
    temp.symlink_to(name, target_is_directory=True)
    write(base/('event-'+uuid4().hex+'.signed'),dict(action=action,actor=user.pk,
          previous=expected,target=name,time=timezone.now().isoformat()))
    os.replace(temp,base/'current')


def initialize(base):
    if not (base/'baseline.signed').exists():
        if current(base)!='baseline':
            raise ValidationError('Missing original backup record.')
        write(base/'baseline.signed',dict(name='baseline',files=inventory(base/'baseline'),
              pages={},created='Original website',actor=None))


def prepare(base,ids,user,expected,remove,config_hash):
    if current(base)!=expected:
        raise ValidationError('Release changed. Refresh the page.')
    initialize(base)
    previous=verify(base,expected)
    original=previous if expected=='baseline' else verify(base,'baseline')
    data, manifest=native_site.build_bundle(revision_ids=ids,published=True)
    if manifest['configuration_sha256']!=config_hash:
        raise ValidationError('Navigation changed during publication. Refresh and review again.')
    selected={p['path']:p['revision'] for p in manifest['pages'] if 'revision' in p}
    if any(path.endswith('-calculator.html') or path in ('index.html','blog.html') for path in selected):
        raise ValidationError('Protected runtime pages cannot be replaced.')
    if set(previous['pages'])-set(selected)!=set(remove):
        raise ValidationError('Confirm each published page being removed or restored to its original.')
    sitemap=ET.parse(base/'baseline'/'sitemap.xml')
    ns='{http://www.sitemaps.org/schemas/sitemap/0.9}'
    urls={node.text for node in sitemap.iter(ns+'loc')}
    indexed={url[len(cms.SITE):] or 'index.html' for url in urls if url and url.startswith(cms.SITE)}
    sources={p['path'] for p in manifest['pages'] if p['source_sha256']}
    if indexed!=sources or len(indexed)!=len(urls):
        raise ValidationError('Imported pages must match the full baseline sitemap.')
    for item in manifest['pages']:
        path=item['path']
        if item['source_sha256']!=original['files'].get(path):
            raise ValidationError('Baseline differs from reviewed source: '+path)
        if not item['source_sha256']:
            ET.SubElement(ET.SubElement(sitemap.getroot(),ns+'url'),ns+'loc').text=cms.SITE+path
    name='release-'+uuid4().hex
    folder=base/name
    try:
        shutil.copytree(base/'baseline',folder)
        with ZipFile(BytesIO(data)) as archive:
            for path in archive.namelist():
                if path=='CMS-NATIVE-STAGING.json':
                    continue
                if not re.fullmatch(r'[a-zA-Z0-9_-]+\.html|cms-assets/[a-zA-Z0-9_-]+\.[a-zA-Z0-9]+',path):
                    raise ValidationError('Unexpected output path.')
                target=folder/path
                target.parent.mkdir(exist_ok=True)
                target.write_bytes(archive.read(path))
        if any(not p['source_sha256'] for p in manifest['pages']):
            sitemap.write(folder/'sitemap.xml',encoding='utf-8',xml_declaration=True)
        files=inventory(folder)
        for path,digest in original['files'].items():
            if path not in sources and path!='sitemap.xml' and files.get(path)!=digest:
                raise ValidationError('Baseline asset changed while copying: '+path)
        record=dict(name=name,actor=user.pk,created=timezone.localtime().isoformat(timespec='seconds'),
                    files=files,pages=selected,previous=expected,
                    review=cms.digest_snapshot(manifest),ids=ids)
        write(base/(name+'.signed'),record)
        return record
    except Exception:
        shutil.rmtree(folder,ignore_errors=True)
        raise


def run_due():
    base=root()
    with locked(base):
        path=base/'pending.signed'
        if not path.exists():
            return False
        job=read(path)
        if job['due']>timezone.now().timestamp():
            return False
        record=verify(base,job['name'])
        user=get_user_model().objects.filter(pk=record['actor']).first()
        if not user:
            raise ValidationError('Scheduled publisher no longer exists.')
        require_publisher(user)
        verify(base,record['previous'])
        _,manifest=native_site.build_bundle(revision_ids=record['ids'],published=True)
        if cms.digest_snapshot(manifest)!=record['review']:
            raise ValidationError('Scheduled content changed. Cancel and review again.')
        switch(base,record['name'],record['previous'],user,'scheduled')
        path.unlink()
        return True
