import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import skipUnless
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.conf import settings
from django.core.exceptions import ValidationError,PermissionDenied
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta

from . import cms, releases
from .models import Page, PageRevision, SiteImport


@skipUnless(os.name=='posix','Linux release host')
class PublicationTests(TestCase):
    def setUp(self):
        directory=TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        base=self.base=Path(directory.name).resolve()
        override=self.settings(STUDIO_RELEASE_ROOT=str(base),SECRET_KEY='isolated-release-test-key')
        override.enable()
        self.addCleanup(override.disable)
        original=base/'baseline'
        original.mkdir()
        (base/'.local-test-only').touch()
        (base/'current').symlink_to('baseline',target_is_directory=True)
        (original/'index.html').write_bytes((Path(settings.STUDIO_SITE_ROOT)/'index.html').read_bytes())
        (original/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://www.wallnfloor.com/</loc></url></urlset>')
        (original/'keep.css').write_text('body{}')
        SiteImport.objects.get_or_create(pk='navigation-v1')
        Page.objects.create(slug='index',title='Home',kind='home',source_path='index.html')
        self.page=Page.objects.create(slug='fresh-page',title='New page',body='Approved copy',
            seo_title='New page',seo_description='Test page',status='approved')
        snapshot=cms.make_snapshot(self.page,strict=True)
        self.rev=PageRevision.objects.create(page=self.page,content=snapshot,digest=cms.digest_snapshot(snapshot))
        self.user=get_user_model().objects.create_superuser(username='publisher',password=None)
        self.client.force_login(self.user)
        self.url=reverse('studio:publish_site')
        self.data=dict(current='baseline',config=cms.digest_snapshot(releases.native_site.load_config()[0]),
                       confirm='yes',revision=str(self.rev.pk),action='publish')

    def schedule(self):
        due=timezone.localtime()+timedelta(minutes=5)
        self.client.post(self.url,{**self.data,'action':'schedule','due':due.strftime('%Y-%m-%dT%H:%M')})
        self.assertTrue((self.base/'pending.signed').exists())
        return due+timedelta(minutes=1)

    def test_publish_remove_restore(self):
        self.assertContains(self.client.get(self.url),'Publish now')
        self.client.post(self.url,self.data)
        name=releases.current(self.base)
        published=self.base/'current'
        html=(published/'fresh-page.html').read_text()
        self.assertIn('Approved copy',html)
        self.assertNotIn('noindex',html)
        self.assertNotIn('Staging preview',html)
        self.assertIn('fresh-page.html',(published/'sitemap.xml').read_text())
        self.assertEqual((published/'keep.css').read_text(),'body{}')
        data={**self.data,'current':name}
        del data['revision']
        self.client.post(self.url,data)
        self.assertEqual(releases.current(self.base),name)
        self.client.post(self.url,{**data,'remove':'fresh-page.html'})
        self.assertFalse((published/'fresh-page.html').exists())
        self.assertNotIn('fresh-page.html',(published/'sitemap.xml').read_text())
        self.client.post(self.url,dict(action='restore',current=releases.current(self.base),backup=name))
        self.assertEqual(releases.current(self.base),name)
        self.client.post(self.url,dict(action='restore',current=name,backup='baseline'))
        self.assertEqual(releases.current(self.base),'baseline')

    def test_due_once(self):
        due=self.schedule()
        self.assertFalse(releases.run_due())
        with patch('django.utils.timezone.now',return_value=due):
            self.assertTrue(releases.run_due())
            self.assertFalse(releases.run_due())

    def test_schedule_drift_and_cancel(self):
        due=self.schedule()
        self.page.body='Edited'
        self.page.save()
        with patch('django.utils.timezone.now',return_value=due),self.assertRaises(ValidationError):
            releases.run_due()
        self.assertEqual(releases.current(self.base),'baseline')
        path=self.base/'pending.signed'
        self.client.post(self.url,dict(action='cancel',current='baseline',job=releases.read(path)['name']))
        self.assertFalse(path.exists())

    def test_schedule_blocks_pricing_drift(self):
        from .models import CalculatorRate
        due=self.schedule()
        CalculatorRate.objects.create(category='flooring',tier='standard',unit='sq.ft',
            minimum=100,maximum=200,installation_pct=10,wastage_pct=5,verified=True)
        with patch('django.utils.timezone.now',return_value=due),self.assertRaises(ValidationError):
            releases.run_due()
        self.assertEqual(releases.current(self.base),'baseline')

    def test_permissions(self):
        self.user.is_superuser=False
        self.user.save()
        self.assertEqual(self.client.post(self.url,self.data).status_code,403)

    def test_tampered_release(self):
        due=self.schedule()
        name=releases.read(self.base/'pending.signed')['name']
        (self.base/name/'index.html').write_text('changed')
        with patch('django.utils.timezone.now',return_value=due),self.assertRaises(ValidationError):
            releases.run_due()
        self.assertEqual(releases.current(self.base),'baseline')

    def test_incomplete_baseline(self):
        (self.base/'baseline'/'index.html').write_text('Changed')
        self.client.post(self.url,self.data)
        self.assertEqual(releases.current(self.base),'baseline')
