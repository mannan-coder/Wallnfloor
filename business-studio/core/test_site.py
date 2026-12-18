from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.core.management import call_command
from .models import Page, ContentBlock, MenuLink, Category
from .cms import navigation_snapshot

class SiteTests(TestCase):
    def setUp(self):
        self.client.force_login(get_user_model().objects.create_superuser('editor',password='test-only'))
        self.page=Page.objects.create(title='Original',slug='original',body='Original draft',appearance={'theme':'light'})
        self.block=ContentBlock.objects.create(page=self.page,text='Original paragraph')
    def test_clone(self):
        r=self.client.post(reverse('studio:cms_visual_new'),{'layout':'copy','source':self.page.pk,'title':'Copy','kind':'standard'})
        self.assertEqual(r.status_code,302)
        copy=Page.objects.get(slug='copy')
        self.assertEqual(copy.appearance,self.page.appearance)
        self.assertEqual(copy.body,self.page.body)
        copy.blocks.update(text='Changed')
        self.block.refresh_from_db()
        self.assertEqual(self.block.text,'Original paragraph')
    def test_preset(self):
        self.client.post(reverse('studio:cms_visual_new'),{'layout':'detail','title':'Panels','kind':'product'})
        self.assertTrue(Page.objects.get(slug='panels').blocks.filter(kind='table').exists())
    def test_actions(self):
        category=Category.objects.create(name='Rooms',slug='rooms')
        link=MenuLink.objects.create(page=self.page,label='Page')
        for obj in (category,link,self.page):
            base='studio:core_'+obj._meta.model_name
            listing=self.client.get(reverse(base+'_changelist'))
            self.assertContains(listing,reverse(base+'_delete',args=[obj.pk]))
            self.assertContains(listing,reverse(base+'_change',args=[obj.pk]))
            self.assertEqual(self.client.get(reverse(base+'_delete',args=[obj.pk])).status_code,200)
            self.assertTrue(type(obj).objects.filter(pk=obj.pk).exists())
    def test_seed(self):
        call_command('bootstrap_studio')
        from .management.commands.sync_site import seed_navigation
        from django.conf import settings
        pages={p.source_path:p for p in Page.objects.all()}
        self.assertEqual(seed_navigation(settings.STUDIO_SITE_ROOT,pages),29)
        MenuLink.objects.filter(location='header').delete()
        self.assertEqual(seed_navigation(settings.STUDIO_SITE_ROOT,pages),0)
        self.assertEqual(navigation_snapshot(self.page)['header'],[])
