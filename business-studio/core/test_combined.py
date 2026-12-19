from io import BytesIO
from zipfile import ZipFile

from django.core.exceptions import ValidationError
from django.test import TestCase

from . import cms, native_site
from .models import MenuLink, Page, PageRevision, SiteImport


class CombinedTests(TestCase):
    def setUp(self):
        SiteImport.objects.get_or_create(pk='navigation-v1')
        Page.objects.create(title='Home', slug='index', source_path='index.html', kind='home')
        self.page=Page.objects.create(title='Sample', slug='sample-reviewed', body='Approved text',
                                      seo_title='Sample page', seo_description='Sample description',status='approved')
        MenuLink.objects.create(label='Sample',location='header',page=self.page)
        self.snapshot=cms.make_snapshot(self.page,strict=True)
        self.key=self.approve()

    def approve(self):
        return str(PageRevision.objects.create(page=self.page,content=self.snapshot,
                                               digest=cms.digest_snapshot(self.snapshot)).pk)

    def test_combined(self):
        with self.assertRaises(ValidationError):
            native_site.build_bundle()
        data,manifest=native_site.build_bundle(revision_ids=[self.key])
        self.assertFalse(manifest['live_published'])
        self.assertEqual(manifest['page_count'],2)
        with ZipFile(BytesIO(data)) as archive:
            self.assertIn(b'sample-reviewed.html',archive.read('index.html'))
            self.assertIn(b'Approved text',archive.read('sample-reviewed.html'))
            self.assertEqual(len(archive.namelist()),len(set(archive.namelist())))

    def test_reject_stale_or_changed(self):
        newer=self.approve()
        with self.assertRaises(ValidationError):
            native_site.build_bundle(revision_ids=[self.key])
        self.page.body='Unreviewed edit'
        self.page.save()
        with self.assertRaises(ValidationError):
            native_site.build_bundle(revision_ids=[newer])

    def test_replace_once_and_detect_source_change(self):
        import hashlib
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from django.conf import settings
        with TemporaryDirectory() as folder:
            root=Path(folder)
            (root/'index.html').write_bytes((Path(settings.STUDIO_SITE_ROOT)/'index.html').read_bytes())
            original=root/'sample-reviewed.html'
            original.write_bytes(b'<p>Original</p>')
            self.page.source_path=original.name
            self.page.source_digest=hashlib.sha256(original.read_bytes()).hexdigest()
            self.page.save()
            with self.settings(STUDIO_SITE_ROOT=root):
                self.snapshot=cms.make_snapshot(self.page,strict=True)
                key=self.approve()
                data,_=native_site.build_bundle(revision_ids=[key])
                with ZipFile(BytesIO(data)) as archive:
                    self.assertEqual(archive.namelist().count(original.name),1)
                    self.assertIn(b'Approved text',archive.read(original.name))
                original.write_bytes(b'Changed')
                with self.assertRaises(ValidationError):
                    native_site.build_bundle(revision_ids=[key])

    def test_download_permissions(self):
        from django.test import RequestFactory
        from django.contrib.auth.models import AnonymousUser
        from django.core.exceptions import PermissionDenied
        from django.contrib.auth import get_user_model
        from .native_admin import staging
        request=RequestFactory().post('/',{'mode':'combined','revision':self.key})
        request.user=AnonymousUser()
        with self.assertRaises(PermissionDenied):
            staging(request,None)
        request.user=get_user_model().objects.create_superuser(username='reviewer',password='test-only')
        response=staging(request,None)
        self.assertEqual(response.status_code,200)
        self.assertIn('reviewed-staging.zip',response['Content-Disposition'])
