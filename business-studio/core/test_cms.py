import hashlib
import io
import json
import tempfile
import zipfile
from pathlib import Path
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, Client, override_settings
from django.urls import reverse
from PIL import Image
from .models import Category, ContentBlock, MediaAsset, MenuLink, Page, PageRevision

class CMSTests(TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.override=override_settings(STUDIO_SITE_ROOT=self.root,MEDIA_ROOT=self.root/'uploads')
        self.override.enable(); self.addCleanup(self.override.disable)
        self.user=get_user_model().objects.create_superuser('cms-owner','cms@example.test','local-password')
        self.client.force_login(self.user)
        self.page=Page.objects.create(title='A fresh guide',slug='fresh-guide',kind='blog',body='Original <script>alert(1)</script>',seo_title='Fresh guide',seo_description='A guide to interiors')
    def url(self,route):
        return reverse('studio:cms_'+route,args=[self.page.pk])
    def approve(self):
        self.assertEqual(self.client.post(self.url('workflow'),{'action':'review'}).status_code,302)
        self.page.refresh_from_db(); self.assertEqual(self.page.status,'review')
        self.assertEqual(self.client.post(self.url('workflow'),{'action':'approve'}).status_code,302)
        self.page.refresh_from_db(); self.assertEqual(self.page.status,'approved')
    def png(self):
        stream=io.BytesIO();Image.new('RGB',(12,9),'#aa9988').save(stream,'PNG');return stream.getvalue()
    def asset(self, rights=True):
        (self.root/'assets').mkdir(exist_ok=True)
        (self.root/'assets'/'photo.png').write_bytes(self.png())
        return MediaAsset.objects.create(title='Photo',local_path='assets/photo.png',alt_text='Sample room',license_note='Own photo',rights_confirmed=rights)
    def test_preview_private_and_escaped(self):
        r=self.client.get(self.url('preview'))
        self.assertContains(r,'&lt;script&gt;alert(1)&lt;/script&gt;')
        self.assertNotContains(r,'<script>alert(1)</script>')
        self.assertEqual(r['X-Robots-Tag'],'noindex, nofollow')
        self.client.logout()
        self.assertEqual(self.client.get(self.url('preview')).status_code,302)
    def test_approved_zip_and_stale_snapshot(self):
        media=self.asset()
        ContentBlock.objects.create(page=self.page,kind='image',image=media,position=1,text='Caption')
        ContentBlock.objects.create(page=self.page,kind='faq',heading='How?',text='Like this.',position=2)
        MenuLink.objects.create(label='New guide',page=self.page,location='header')
        self.assertEqual(self.client.get(self.url('export')).status_code,409)
        self.approve()
        rev=PageRevision.objects.get(page=self.page)
        response=self.client.get(self.url('export'))
        self.assertEqual(response.status_code,200)
        archive=zipfile.ZipFile(io.BytesIO(response.content))
        self.assertIn('fresh-guide.html',archive.namelist())
        self.assertEqual(len([p for p in archive.namelist() if p.startswith('cms-assets/')]),1)
        self.assertFalse(json.loads(archive.read('CMS-STAGING.json'))['live_published'])
        self.assertIn(b'New guide',archive.read('fresh-guide.html'))
        self.assertIn(b'Caption',archive.read('fresh-guide.html'))
        self.assertIn(b'noindex,nofollow',archive.read('fresh-guide.html'))
        self.assertFalse((self.root/'fresh-guide.html').exists())
        self.page.body='Edited';self.page.save()
        self.assertEqual(self.client.get(self.url('export')).status_code,409)
        rev.refresh_from_db();self.assertIn('Original',rev.content['body'])
    def test_unreviewed_media_and_protected_pages(self):
        self.page.hero=self.asset(False);self.page.save()
        self.client.post(self.url('workflow'),{'action':'review'})
        self.page.refresh_from_db();self.assertEqual(self.page.status,'draft')
        self.page.hero=None;self.page.kind='calculator';self.page.save()
        self.client.post(self.url('workflow'),{'action':'review'})
        self.page.refresh_from_db();self.assertEqual(self.page.status,'draft')
    def test_source_collision(self):
        (self.root/'fresh-guide.html').write_text('Existing')
        self.client.post(self.url('workflow'),{'action':'review'})
        self.page.refresh_from_db();self.assertEqual(self.page.status,'draft')
    def test_permissions_and_csrf(self):
        limited=get_user_model().objects.create_user('editor',password='local-password',is_staff=True)
        limited.user_permissions.add(*Permission.objects.filter(content_type__app_label='core',codename__in=['view_page','view_mediaasset','view_menulink','view_category','change_page']))
        self.client.force_login(limited)
        self.assertEqual(self.client.get(self.url('preview')).status_code,200)
        self.client.post(self.url('workflow'),{'action':'review'})
        self.assertEqual(self.client.post(self.url('workflow'),{'action':'approve'}).status_code,403)
        self.assertEqual(self.client.get(self.url('export')).status_code,403)
        secure=Client(enforce_csrf_checks=True);secure.force_login(self.user)
        self.assertEqual(secure.post(self.url('workflow'),{'action':'approve'}).status_code,403)
        self.assertEqual(self.client.get(self.url('workflow')).status_code,405)
    def test_validate_upload_and_image_traversal(self):
        invalid=MediaAsset(title='Bad',local_path='assets/../secret.png')
        with self.assertRaises(ValidationError): invalid.full_clean()
        invalid=MediaAsset(title='Bad',upload=SimpleUploadedFile('fake.png',b'<svg/>'))
        with self.assertRaises(ValidationError): invalid.full_clean()
        good=MediaAsset(title='Good',upload=SimpleUploadedFile('good.png',self.png()),alt_text='A room',license_note='Own image',rights_confirmed=True)
        good.full_clean();good.save()
        r=self.client.get(reverse('studio:cms_image',args=[good.pk]))
        self.assertEqual(r.status_code,200);self.assertEqual(r['Content-Type'],'image/png')
        self.assertEqual(r.content,self.png())
    def test_import_existing_article_idempotently(self):
        media=self.asset()
        self.page.source_path='fresh-guide.html';self.page.body='';self.page.save()
        raw=b'<h1 id="article-title">Real title</h1><p class="blog-intro-text">Intro</p><div class="blog-body"><h2>Section</h2><p>Original paragraph</p><script>alert(1)</script><figure><img src="assets/photo.png" alt="Photo"><figcaption>Caption</figcaption></figure><details><summary>Question</summary><div>Answer</div></details></div>'
        (self.root/'fresh-guide.html').write_bytes(raw)
        call_command('import_editorial',stdout=io.StringIO())
        self.page.refresh_from_db();self.assertEqual(self.page.source_digest,hashlib.sha256(raw).hexdigest())
        self.assertEqual(self.page.blocks.count(),4)
        self.assertFalse(self.page.blocks.filter(text__icontains='alert').exists())
        self.page.blocks.filter(kind='text').update(text='Edited')
        call_command('import_editorial',stdout=io.StringIO())
        self.assertEqual(self.page.blocks.count(),4)
        self.assertEqual(self.page.blocks.filter(text='Edited').count(),2)
        self.approve()
        (self.root/'fresh-guide.html').write_text('new source')
        self.assertEqual(self.client.get(self.url('export')).status_code,409)
    def test_external_navigation_and_image_change_invalidate(self):
        self.page.hero=self.asset();self.page.save()
        self.approve()
        MenuLink.objects.create(label='New link',external_url='https://example.test',location='footer')
        self.assertEqual(self.client.get(self.url('export')).status_code,409)
        MenuLink.objects.all().delete()
        (self.root/'assets'/'photo.png').write_bytes(b'no longer image')
        self.assertEqual(self.client.get(self.url('export')).status_code,409)

    def test_logo_staging_and_reapproval(self):
        from .models import SiteLayout
        asset=self.asset()
        layout=SiteLayout.objects.create(pk=1,header_logo=asset,footer_logo=asset)
        self.assertContains(self.client.get(self.url('preview')),reverse('studio:cms_image',args=[asset.pk]),count=2)
        self.approve()
        response=self.client.get(self.url('export'))
        with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
            images=[n for n in archive.namelist() if n.endswith('.png')]
            self.assertEqual(len(images),1)
            self.assertEqual(archive.read('fresh-guide.html').count(images[0].encode()),2)
        layout.options={'footer_style':'stack'}
        layout.save()
        self.assertEqual(self.client.get(self.url('export')).status_code,409)
