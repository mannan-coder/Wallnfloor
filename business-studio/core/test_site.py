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
            listing=self.client.get(reverse(base+'_changelist'),{'_list':1} if obj==link else {})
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

    def test_numbered_paging(self):
        url=reverse('studio:cms_home')
        Page.objects.bulk_create([Page(title=f'A & B {i}',slug=f'item-{i}') for i in range(49)])
        response=self.client.get(url,{'q':'A & B','kind':'standard','status':'draft','sort':'az','size':'10','p':5})
        self.assertEqual(response.context['listing'].number,5)
        self.assertContains(response,'aria-label="Page 1"',count=2)
        self.assertContains(response,'q=A+%26+B&amp;kind=standard&amp;status=draft&amp;sort=az&amp;size=10&amp;p=1')
        self.assertNotContains(response,'original.html')
        self.assertEqual(self.client.get(url,{'size':'999'}).context['size'],30)

    def test_recent_edits(self):
        url=reverse('studio:cms_home')
        last=Page.objects.create(title='Z',slug='last')
        self.assertEqual(self.client.get(url).context['listing'][0],last)
        self.page.save()
        self.assertEqual(self.client.get(url).context['listing'][0],self.page)
        self.assertEqual(self.client.get(url,{'sort':'new'}).context['listing'][0],last)
        self.assertEqual(self.client.get(reverse('studio:core_page_changelist')).context['cl'].result_list[0],self.page)

    def test_duplicate_shortcut_and_checks(self):
        response=self.client.get(reverse('studio:cms_visual_new'),{'copy':self.page.pk})
        self.assertContains(response,'Copy of Original')
        self.assertEqual(Page.objects.count(),1)
        url=reverse('studio:cms_checks',args=[self.page.pk])
        self.assertContains(self.client.get(url),'Add an SEO description')
        self.page.seo_title='Original'
        self.page.seo_description='Description'
        self.page.save()
        response=self.client.get(url)
        self.assertContains(response,'passed staging checks')
        self.assertNotContains(response,'Download staging ZIP')

    def test_shared_bars(self):
        url=reverse('studio:core_menulink_changelist')
        link=MenuLink.objects.create(location='header',label='My link',page=self.page)
        data=self.client.get(url).context['data']
        body=dict(data['state'],token=data['token'])
        body['options'].update(footer_text='Custom footer',header_position='right',footer_style='columns')
        body['links'].append(dict(label='Visit',location='footer',external_url='https://example.com',active=True,page=None))
        result=self.client.post(url,body,content_type='application/json')
        self.assertEqual(result.status_code,200,result.content)
        self.assertEqual(self.client.post(url,body,content_type='application/json').status_code,409)
        second=Page.objects.create(title='Another',slug='another')
        for page in [second,self.page]:
            for name in ('cms_preview','cms_visual'):
                view=self.client.get(reverse('studio:'+name,args=[page.pk]))
                self.assertContains(view,'Custom footer')
                self.assertContains(view,'data-pos="right"')
                self.assertContains(view,'data-style="columns"')
                self.assertContains(view,'Visit')

    def test_invalid_design_rollback(self):
        link=MenuLink.objects.create(page=self.page,label='Keep this')
        url=reverse('studio:core_menulink_changelist')
        data=self.client.get(url).context['data']
        body=dict(data['state'],token=data['token'])
        body['options']['header_width']=5000
        body['links']=[]
        self.assertEqual(self.client.post(url,body,content_type='application/json').status_code,400)
        self.assertTrue(MenuLink.objects.filter(pk=link.pk).exists())

    def test_optional_menus(self):
        url=reverse('studio:cms_preview',args=[self.page.pk])
        self.assertNotContains(self.client.get(url),'aria-label="Footer extra"')
        MenuLink.objects.create(location='top',label='Estimate',page=self.page)
        MenuLink.objects.create(location='bottom',label='Contact team',page=self.page)
        html=self.client.get(url).content.decode()
        self.assertLess(html.index('>Estimate</a>'),html.index('<header class="nb-bar'))
        self.assertGreater(html.index('>Contact team</a>'),html.index('</footer>'))
