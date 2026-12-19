from pathlib import Path
from io import BytesIO
import json,zipfile
from bs4 import BeautifulSoup
from django.conf import settings
from django.test import TestCase,override_settings
from django.core.management import call_command
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from django.urls import reverse
from . import native_site
from .models import MenuLink,Page,SiteLayout
from .management.commands.sync_site import seed_hero,seed_navigation

class NativeSiteTests(TestCase):
    def setUp(self):
        call_command('bootstrap_studio')
        self.root=Path(settings.STUDIO_SITE_ROOT)
        pages={p.source_path:p for p in Page.objects.all()}
        seed_navigation(self.root,pages)
        self.assertEqual(seed_hero(self.root,pages),8)
        self.assertEqual(seed_hero(self.root,pages),0)
        self.assertEqual(MenuLink.objects.count(),37)

    def test_original_content_and_scripts(self):
        config,_,_=native_site.load_config()
        for name in ('index.html','wallpapers.html','zebra-blinds.html','blog.html','blog-wallpapers-buying-guide-islamabad.html','about-us.html','contact-us.html','blinds-calculator.html'):
            with self.subTest(name=name):
                source=(self.root/name).read_bytes().decode('utf-8')
                result=native_site.render_file(name,config)
                before=BeautifulSoup(source,'html.parser')
                after=BeautifulSoup(result,'html.parser')
                self.assertEqual([str(t) for t in before.find_all('script')],[str(t) for t in after.find_all('script')])
                self.assertEqual([str(t) for t in before.select('form,video,audio')],[str(t) for t in after.select('form,video,audio')])
                self.assertEqual([str(t) for t in before.select('.wf-split-header button')],[str(t) for t in after.select('.wf-split-header button')])
                self.assertEqual(len(after.select('.wf-header-actions a.wf-btn--primary')),1)
                self.assertEqual(len(after.select('.wf-split-header .wf-logo')),1)
                self.assertEqual(len(after.select('.wf-footer-container')),1)
                if name=='index.html':self.assertEqual(len(after.select('#top .wf-hero-grid > a')),8)

    def test_native_customization_preserves_runtime(self):
        MenuLink.objects.create(label='Call us',location='header',placement='actions',appearance='outline',
            action='phone',contact_value='+923001234567',position=99)
        MenuLink.objects.filter(location='header',label='Home').update(placement='right')
        MenuLink.objects.filter(location='hero').first().delete()
        SiteLayout.objects.create(pk=1,options={'footer_text':'Test copyright','sound_visible':False,'header_width':210})
        config,_,_=native_site.load_config()
        result=native_site.render_file('index.html',config)
        doc=BeautifulSoup(result,'html.parser')
        self.assertEqual(doc.select_one('.wf-header-actions a[href="tel:+923001234567"]').get_text(strip=True),'Call us')
        self.assertIsNotNone(doc.select_one('.wf-nav-right a[href="index.html"]'))
        self.assertEqual(len(doc.select('#top .wf-hero-grid > a')),7)
        self.assertIn('Test copyright',doc.select_one('.wf-footer-right').get_text())
        self.assertIn('wf-header-sound',doc.select_one('#wf-native-cms-layout').get_text())

    @override_settings(ROOT_URLCONF='studio.native_preview_urls')
    def test_isolated_preview(self):
        r=self.client.get('/')
        self.assertEqual(r.status_code,200)
        self.assertIn('noindex',r['X-Robots-Tag'])
        self.assertIn("form-action 'none'",r['Content-Security-Policy'])
        self.assertContains(r,'wf-split-header')
        self.assertEqual(self.client.get('/business-studio/db.sqlite3').status_code,404)
        self.assertEqual(self.client.get('/admin/').status_code,404)
        self.assertEqual(self.client.get('/%2e%2e/business-studio/db.sqlite3').status_code,404)
        self.assertEqual(self.client.post('/').status_code,405)
        self.assertEqual(self.client.get('/',REMOTE_ADDR='10.0.0.2').status_code,403)

    def test_staging_permission(self):
        self.client.force_login(get_user_model().objects.create_superuser('native',password='test-only'))
        url=reverse('studio:native_site')
        self.assertContains(self.client.get(url),'Original website preview')
        self.assertContains(self.client.get(url),'Visual editor body drafts are not included')
        # A CMS-only draft cannot silently become a dangling production link.
        draft=Page.objects.create(title='Draft',slug='native-only-draft')
        MenuLink.objects.create(label='Draft',location='header',page=draft)
        with self.assertRaises(ValidationError):native_site.load_config(strict=True)

    def test_staging_archive(self):
        # CI additionally builds the bundle for every source page. Here exercise
        # a subset so this unit test can also be run with a minimal HTML fixture.
        Page.objects.exclude(source_path__in=['index.html','blinds-calculator.html']).update(source_path='')
        # Unlink destinations before exporting the two-page fixture.
        MenuLink.objects.filter(page__source_path='').delete()
        data,manifest=native_site.build_bundle()
        self.assertEqual(manifest['page_count'],2)
        self.assertFalse(manifest['live_published'])
        with zipfile.ZipFile(BytesIO(data)) as archive:
            self.assertEqual(set(archive.namelist()),{'index.html','blinds-calculator.html','CMS-NATIVE-STAGING.json'})
            self.assertEqual(json.loads(archive.read('CMS-NATIVE-STAGING.json')),manifest)

    def test_every_original_in_navigation_release(self):
        data,manifest=native_site.build_bundle()
        expected=set(Page.objects.values_list('source_path',flat=True))
        self.assertEqual(len(expected),148)
        self.assertEqual({entry['path'] for entry in manifest['pages']},expected)
        with zipfile.ZipFile(BytesIO(data)) as archive:
            for name in sorted(expected):
                with self.subTest(page=name):
                    before=BeautifulSoup((self.root/name).read_text(encoding='utf8'),'html.parser')
                    after=BeautifulSoup(archive.read(name).decode('utf8'),'html.parser')
                    for selector in ('script','form,video,audio','title,h1,link[rel=canonical]',
                                     '.wf-split-header button','img:not(header img):not(footer img)'):
                        self.assertEqual(list(map(str,before.select(selector))),
                                         list(map(str,after.select(selector))),selector)
                    for selector in ('.wf-split-header .wf-logo','.wf-footer-container',
                                     '.wf-header-actions a.wf-btn--primary'):
                        self.assertEqual(len(after.select(selector)),1,selector)


class PreviewStartupTests(TestCase):
    def test_preview_settings_pass_django_checks(self):
        """Use a fresh process so this checks the actual preview app registry."""
        import subprocess
        import sys
        result = subprocess.run(
            [sys.executable, 'manage.py', 'check', '--settings=studio.native_preview_settings'],
            cwd=Path(__file__).resolve().parent.parent,
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
