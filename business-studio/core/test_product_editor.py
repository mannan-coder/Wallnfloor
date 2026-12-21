import json
from io import BytesIO
from zipfile import ZipFile
from bs4 import BeautifulSoup
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from . import cms,native_site,visual_editor
from .models import Page,Product,StockMovement,SiteImport,PageRevision,CalculatorRate


class LinkedProductTests(TestCase):
    def setUp(self):
        self.user=get_user_model().objects.create_superuser(username='editor',password=None)
        self.client.force_login(self.user)
        SiteImport.objects.create(pk='navigation-v1')
        Page.objects.create(title='Home',slug='index',source_path='index.html',kind='home')
        self.rate=CalculatorRate.objects.create(category='wall-panel',tier='standard',unit='sq.ft',minimum=100,
             maximum=300,installation_pct=10,wastage_pct=10,verified=True)
        self.base=Product.objects.create(name='Oak panel',sku='OAK',slug='oak',family='oak-family',colour='Oak',
            specification='8ft',price=600,pack_size=10,pack_price=5500,stock=100,unit='piece',description='Original description',
            active=True,storefront=True,coverage=4,calculator_rate=self.rate,cost_price=321.19)
        self.black=Product.objects.create(name='Oak panel',sku='BLACK',slug='oak-black',family='oak-family',colour='Black',
            price=700,stock=20,unit='piece',active=True,storefront=True)

    def create_page(self):
        response=self.client.post(reverse('studio:cms_visual_new'),{'layout':'shop','product':self.base.pk,
                    'title':'Designed panels','kind':'product','slug':'designed-panels'})
        self.assertEqual(response.status_code,302,response.content[:1000])
        return Page.objects.get(shop_product=self.base)

    def test_create_link_and_save(self):
        page=self.create_page()
        self.assertEqual(page.shop_key,'oak-family')
        self.assertEqual(page.shop_design['layout'],'split')
        self.assertEqual(page.seo_description,'Original description')
        self.assertRedirects(self.client.post(reverse('studio:cms_visual_new'),{'layout':'shop','product':self.black.pk,
            'title':'Another','kind':'product'}),reverse('studio:cms_visual',args=[page.pk]))
        doc=visual_editor.document(page);token=visual_editor.token(page)
        self.assertEqual(len(doc['product']['variants']),2)
        self.assertNotIn('321.19',json.dumps(doc))
        v=doc['product']['variants'][0];v.update(description='Changed in theme editor',price='650',sale_price='500',pack_price='6000',
            selling_mode='both',sale_pack_price='4800')
        doc['product']['design']['layout']='reverse';doc['design']['theme']='dark'
        url=reverse('studio:cms_visual_save',args=[page.pk])
        res=self.client.post(url,json.dumps({'token':token,'document':doc}),content_type='application/json')
        self.assertEqual(res.status_code,200,res.content)
        self.base.refresh_from_db();page.refresh_from_db()
        self.assertEqual(self.base.description,'Changed in theme editor')
        self.assertEqual(self.base.effective_prices(),(500,4800))
        self.assertEqual(self.base.stock,100)
        self.assertEqual(page.shop_design['layout'],'reverse')
        self.assertEqual(page.appearance['theme'],'dark')
        self.assertEqual(self.client.post(url,json.dumps({'token':token,'document':doc}),content_type='application/json').status_code,409)
        preview=self.client.get(reverse('studio:cms_preview',args=[page.pk]))
        self.assertContains(preview,'Changed in theme editor')
        self.assertContains(preview,'data-layout="reverse"')
        self.assertNotContains(preview,'id="basket-add"')
        self.assertIn("script-src 'nonce-",preview['Content-Security-Policy'])
        self.base.family='other-family'
        with self.assertRaises(ValidationError): self.base.full_clean()

    def test_publication_uses_linked_layout_and_current_catalogue(self):
        page=self.create_page()
        page.status='approved';page.save()
        snap=cms.make_snapshot(page,strict=True)
        rev=PageRevision.objects.create(page=page,content=snap,digest=cms.digest_snapshot(snap))
        Product.objects.filter(pk=self.base.pk).update(sale_price=500,sale_pack_price=4700)
        data,manifest=native_site.build_bundle(revision_ids=[str(rev.pk)],published=True)
        self.assertEqual(manifest['configuration_sha256'],cms.digest_snapshot(native_site.load_config()[0]))
        with ZipFile(BytesIO(data)) as archive:
            self.assertNotIn('product-oak-family.html',archive.namelist())
            self.assertIn(b'href="designed-panels.html"',archive.read('shop.html'))
            html=BeautifulSoup(archive.read('designed-panels.html'),'html.parser')
            self.assertTrue(html.select_one('#purchase-mode'))
            variants=json.loads(html.select_one('#choices').string)
            item=next(v for v in variants if v['sku']=='OAK')
            self.assertEqual((item['price'],item['packPrice']),(500,4700))
            self.assertTrue(html.select_one('#basket-add'))
            self.assertNotIn('321.19',str(html))
            schema=json.loads(html.select_one('script[type="application/ld+json"]').string)
            self.assertIn('designed-panels.html',schema['hasVariant'][0]['url'])
        # Single-page staging, as well as a combined release, is a usable product page.
        single,_=cms.approved_archive(page)
        with ZipFile(BytesIO(single)) as archive: self.assertIn(b'id="purchase-mode"',archive.read('designed-panels.html'))
        Product.objects.filter(family='oak-family').update(active=False)
        with self.assertRaises(ValidationError): native_site.build_bundle(revision_ids=[str(rev.pk)])

    def test_permissions_and_stale_product_edit(self):
        page=self.create_page();doc=visual_editor.document(page);token=visual_editor.token(page)
        Product.objects.filter(pk=self.base.pk).update(price=650)
        url=reverse('studio:cms_visual_save',args=[page.pk])
        self.assertEqual(self.client.post(url,json.dumps({'token':token,'document':doc}),content_type='application/json').status_code,409)
        viewer=get_user_model().objects.create_user(username='page-only',is_staff=True)
        viewer.user_permissions.add(*Permission.objects.filter(codename__in=['view_page','change_page','view_mediaasset','view_menulink','view_category','view_product']))
        self.client.force_login(viewer)
        doc=visual_editor.document(page);token=visual_editor.token(page);doc['product']['variants'][0]['price']='850'
        self.assertEqual(self.client.post(url,json.dumps({'token':token,'document':doc}),content_type='application/json').status_code,403)
        self.base.refresh_from_db();self.assertEqual(self.base.price,650)
        doc=visual_editor.document(page);doc['title']='Editor title'
        self.assertEqual(self.client.post(url,json.dumps({'token':token,'document':doc}),content_type='application/json').status_code,200)

    def test_create_many_colours_and_modes(self):
        data={'name':'Floor panel','sku':'FLOOR','slug':'floor-panel','colour':'Oak','unit':'piece','price':'600',
            'selling_mode':'bundles','pack_size':'10','pack_price':'5500','sale_price':'600','sale_pack_price':'5300',
            'adjustment':'20','reason':'Opening stock','storefront':'on','active':'on','reorder_level':'0',
            'extra_colours':json.dumps([{'colour':'Walnut','sku':'WAL','price':'800','pack_price':'7500','stock':'30'},
                                       {'colour':'White','sku':'WHITE','stock':'15'}]),
            'movements-TOTAL_FORMS':'0','movements-INITIAL_FORMS':'0','_save':'Save'}
        response=self.client.post(reverse('studio:core_product_add'),data)
        self.assertEqual(response.status_code,302,response.content[:1000])
        base=Product.objects.get(sku='FLOOR');wal=Product.objects.get(sku='WAL');white=Product.objects.get(sku='WHITE')
        self.assertEqual(base.selling_mode,'bundles');self.assertIsNone(base.sale_price)
        self.assertEqual(base.effective_bundle_price,5300)
        self.assertEqual((wal.stock,wal.price,wal.pack_price,wal.family),(30,800,7500,'floor-panel'))
        self.assertEqual((white.stock,white.price,white.family),(15,600,'floor-panel'))
        self.assertEqual(StockMovement.objects.filter(product__in=[base,wal,white]).count(),3)
        data.update(sku='DUP',slug='duplicate-product',extra_colours=json.dumps([{'colour':'Oak'}]))
        self.assertContains(self.client.post(reverse('studio:core_product_add'),data),'already exists')
        self.assertFalse(Product.objects.filter(sku='DUP').exists())

    def test_premium_controls_and_legacy_snapshot(self):
        from .product_editor import snapshot_design,design
        page=self.create_page()
        legacy={'layout':'split','placement':'before','gallery':True,'specs':True,'care':True}
        page.shop_design=legacy;page.save()
        self.assertEqual(cms.make_snapshot(page,strict=True)['shop_design'],legacy)
        self.assertEqual(snapshot_design(design(legacy)),legacy)
        doc=visual_editor.document(page)
        self.assertEqual(doc['product']['design']['actions'],'both')
        doc['product']['design'].update(actions='quote',image_fit='contain',title_color='#112233',price_color='#C4141B')
        url=reverse('studio:cms_visual_save',args=[page.pk])
        res=self.client.post(url,json.dumps({'token':visual_editor.token(page),'document':doc}),content_type='application/json')
        self.assertEqual(res.status_code,200,res.content)
        page.refresh_from_db()
        self.assertEqual(page.shop_design['title_color'],'#112233')
        self.assertEqual(page.shop_design['image_fit'],'contain')
        markup=self.client.get(reverse('studio:cms_preview',args=[page.pk]))
        self.assertContains(markup,'data-actions="quote"')
        self.assertContains(markup,'data-fit="contain"')
        self.assertContains(markup,'--offer-custom-title:#112233;')
        self.assertContains(markup,'aria-label="Next image"')
        self.assertContains(markup,'id="preview-quote"')
        self.assertNotContains(markup,'id="basket-add"')
        self.assertContains(markup,'No quote will be sent.')
        doc=visual_editor.document(page);doc['product']['design']['price_color']='red;display:none'
        self.assertEqual(self.client.post(url,json.dumps({'token':visual_editor.token(page),'document':doc}),content_type='application/json').status_code,400)
        page.refresh_from_db();self.assertEqual(page.shop_design['price_color'],'#C4141B')
        page.status='approved';page.save()
        snap=cms.make_snapshot(page,strict=True)
        PageRevision.objects.create(page=page,content=snap,digest=cms.digest_snapshot(snap))
        data,_=native_site.build_bundle(revision_ids=[str(page.revisions.first().pk)],published=True)
        with ZipFile(BytesIO(data)) as archive:
            markup=BeautifulSoup(archive.read('designed-panels.html'),'html.parser')
            self.assertEqual(markup.select_one('.wf-offer')['data-actions'],'quote')
            self.assertTrue(markup.select_one('#quote'))
            self.assertTrue(markup.select_one('#basket-add'))
