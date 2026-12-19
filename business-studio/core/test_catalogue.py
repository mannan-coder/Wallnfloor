from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from PIL import Image

from .models import CalculatorRate,Product,Page,SiteImport,MediaAsset
from .native_site import build_bundle,load_config
from .catalogue import pages


class CatalogueTests(TestCase):
    def setUp(self):
        self.client.force_login(get_user_model().objects.create_superuser(username='owner',password=None))
        SiteImport.objects.get_or_create(pk='navigation-v1')
        Page.objects.create(title='Home',slug='index',kind='home',source_path='index.html')
        self.rate=CalculatorRate.objects.create(category='wall-panel',tier='premium',unit='sq.ft',
            minimum=300,maximum=600,installation_pct=20,wastage_pct=10,verified=True)

    def item(self,sku,**values):
        return Product.objects.create(name='Panel',sku=sku,slug=sku,family='wood',price=100,
            stock=25,unit='panel',coverage=4,active=True,storefront=True,**values)

    def test_group_and_shop(self):
        self.item('oak',colour='Oak',pack_size=12,pack_price=1100)
        self.item('black',colour='Black',pack_size=15,pack_price=2150,bundles_only=True)
        Product.objects.filter(sku='black').update(stock=12)
        config,_,_=load_config()
        self.assertEqual(len(config['shop']['wood']),2)
        self.assertFalse(Product.objects.get(sku='black').available)
        data,manifest=build_bundle()
        self.assertEqual(manifest['page_count'],3)
        with ZipFile(BytesIO(data)) as archive:
            self.assertIn('shop.html',archive.namelist())
            self.assertIn(b'href="shop.html"',archive.read('index.html'))
            self.assertIn(b'Out of stock',archive.read('product-wood.html'))
            self.assertIn(b'noindex',archive.read('product-wood.html'))
        self.assertNotIn('noindex',pages(config,True)['product-wood.html'])
        Product.objects.update(storefront=False)
        self.assertFalse(pages(load_config()[0]))

    def test_bundle_receipt_and_derived_price(self):
        add=reverse('studio:core_product_add')
        data={'name':'Wood panel','sku':'OAK','slug':'oak','unit':'panel','pack_size':12,
              'pack_price':1200,'bundles_only':'on','bundles_received':3,'adjustment':1,
              'reason':'Delivery','reorder_level':10,'active':'on','storefront':'on',
              'calculator_rate':self.rate.pk,'coverage':'4','movements-TOTAL_FORMS':0,
              'movements-INITIAL_FORMS':0,'_save':'Save'}
        response=self.client.post(add,data)
        self.assertEqual(response.status_code,302)
        product=Product.objects.get(sku='OAK')
        self.assertEqual((product.stock,product.price,product.movements.get().change),(37,100,37))
        initial=self.client.get(add,{'variant_of':product.pk}).context['adminform'].form.initial
        self.assertEqual(initial['family'],'oak')
        self.assertNotIn('sku',initial)
        self.assertContains(self.client.get(reverse('studio:core_product_change',args=[product.pk])+'?inspect=1'),'Wood panel')

    def test_site_images(self):
        with TemporaryDirectory() as folder,self.settings(STUDIO_SITE_ROOT=Path(folder)):
            base=Path(folder)/'assets'
            base.mkdir()
            Image.new('RGB',(8,8)).save(base/'oak.jpg')
            url=reverse('studio:site_images')
            self.assertEqual(self.client.get(url,{'q':'oak'}).json()['items'][0]['path'],'assets/oak.jpg')
            for _ in range(2):
                result=self.client.post(url,{'path':'assets/oak.jpg'})
                self.assertEqual(result.status_code,200)
            self.assertEqual(MediaAsset.objects.count(),1)
            self.assertFalse(MediaAsset.objects.get().rights_confirmed)
            self.assertEqual(self.client.post(url,{'path':'assets/../private.jpg'}).status_code,400)

    def test_delete_and_inspect(self):
        change=reverse('studio:core_calculatorrate_change',args=[self.rate.pk])
        self.assertNotContains(self.client.get(change+'?inspect=1'),'id_minimum')
        url=reverse('studio:core_calculatorrate_delete',args=[self.rate.pk])
        self.assertEqual(self.client.post(url,{'post':'yes'}).status_code,302)
        self.assertTrue(SiteImport.objects.filter(pk='deleted:wall-panel:premium').exists())

    def test_pack_validation_and_escape(self):
        p=self.item('oak',colour='</script><script>alert(1)</script>',calculator_rate=self.rate)
        self.assertNotIn('<script>alert(1)',pages(load_config()[0])['product-wood.html'])
        p.coverage=None
        with self.assertRaises(ValidationError):p.full_clean()
