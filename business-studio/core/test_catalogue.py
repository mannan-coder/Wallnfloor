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

    def test_units_and_product_page_from_record(self):
        from bs4 import BeautifulSoup
        response=self.client.get(reverse('studio:core_product_add'))
        html=BeautifulSoup(response.content,'html.parser')
        self.assertEqual(html.select_one('#id_unit').name,'select')
        values={option['value'] for option in html.select('#id_unit option')}
        self.assertTrue({'piece','panel','roll','sq.ft','sq.m','ft','box','meter','tile','bundle'} <= values)
        self.assertTrue(response.context['adminform'].form.initial['storefront'])
        item=Product.objects.create(name='Saved wallpaper',sku='NEW',slug='wallpaper-new',
            description='Text from product',price=1200,stock=3,unit='roll',brand='Sample brand',material='Vinyl',seo_title='Roll SEO',
            cost_price=123.45,active=False,storefront=True)
        original_pages=Page.objects.count()
        new=reverse('studio:cms_visual_new')
        self.assertContains(self.client.get(new),'Saved wallpaper')
        self.assertRedirects(self.client.get(new,{'shop_product':item.pk}),reverse('studio:product_preview',args=[item.pk]))
        response=self.client.get(reverse('studio:product_preview',args=[item.pk]))
        self.assertContains(response,'Text from product')
        self.assertContains(response,'Sample brand')
        self.assertContains(response,'Roll SEO')
        self.assertContains(response,'Not a live offer')
        self.assertNotContains(response,'123.45')
        self.assertNotContains(response,'id="basket-add"')
        self.assertNotContains(response,'application/ld+json')
        self.assertEqual(response['X-Robots-Tag'],'noindex, nofollow')
        self.assertIn("script-src 'nonce-",response['Content-Security-Policy'])
        self.assertEqual(Page.objects.count(),original_pages)
        self.assertNotIn('shop',load_config()[0])
        item.active=True;item.save(update_fields=['active'])
        self.assertIn('product-wallpaper-new.html',pages(load_config()[0]))
        self.client.logout()
        self.assertEqual(self.client.get(reverse('studio:product_preview',args=[item.pk])).status_code,302)

    def test_sales_dates_and_shared_calculator_prices(self):
        from datetime import timedelta
        from decimal import Decimal
        from django.utils import timezone
        from unittest.mock import patch
        import json
        from bs4 import BeautifulSoup
        now=timezone.now()
        p=self.item('sale',calculator_rate=self.rate,pack_size=12,pack_price=1100,
            sale_price=Decimal('80.00'),sale_pack_price=Decimal('900.00'),
            sale_starts=now,sale_ends=now+timedelta(days=1),cost_price=Decimal('57.83'))
        for at,prices,status in [(now-timedelta(seconds=1),(100,1100),'Scheduled'),
             (now,(80,900),'On sale'),(now+timedelta(days=1),(100,1100),'Ended')]:
            self.assertEqual(p.sale_window(at),status)
            self.assertEqual(p.effective_prices(at),prices)
            with patch('django.utils.timezone.now',return_value=at):
                config,_,_=load_config()
            entry=config['shop']['wood'][0]
            calculator=config['commerce']['products'][0]
            self.assertEqual((entry['price'],entry['packPrice']),prices)
            self.assertEqual((calculator['price'],calculator['packPrice']),prices)
            output=pages(config,published=True)
            self.assertNotIn('57.83',json.dumps(config))
            markup=BeautifulSoup(output['product-wood.html'],'html.parser')
            schema=json.loads(markup.select_one('script[type="application/ld+json"]').string)
            self.assertEqual(schema['offers']['price'],prices[0])
            basket=json.loads(markup.select_one('#basket-data').string)[0]
            self.assertEqual((basket['price'],basket['packPrice']),prices)
            self.assertEqual(bool(markup.select_one('#price del')),status=='On sale')
        p.sale_price=Decimal('100.00')
        with self.assertRaises(ValidationError): p.full_clean()
        p.sale_price=Decimal('80.00');p.sale_ends=p.sale_starts
        with self.assertRaises(ValidationError): p.full_clean()
        p.sale_ends=None;p.bundles_only=True
        with self.assertRaises(ValidationError): p.full_clean()
        p.sale_price=None;p.full_clean()
        self.assertEqual(p.effective_prices(now),(100,900))

    def test_sale_form_and_gallery(self):
        from django.core.files.base import ContentFile
        from django.contrib.auth.models import Permission
        from django.test import override_settings
        from django.utils import timezone
        from bs4 import BeautifulSoup
        from datetime import timedelta
        import json
        with TemporaryDirectory() as folder,override_settings(MEDIA_ROOT=folder):
            images=[]
            for colour in ('red','black'):
                out=BytesIO();Image.new('RGB',(10,10),colour).save(out,'PNG')
                images.append(MediaAsset.objects.create(title=colour,alt_text=colour,rights_confirmed=True,license_note='Owned',
                    upload=ContentFile(out.getvalue(),name=colour+'.png')))
            data={'name':'Gallery panel','sku':'WITH-GALLERY','slug':'gallery-panel','unit':'panel','price':'1000',
                  'sale_price':'800','pack_size':12,'pack_price':'11400','sale_pack_price':'9200','adjustment':24,'reason':'Stock received',
                  'storefront':'on','active':'on','image':images[0].pk,'gallery':[images[0].pk,images[1].pk],
                  'reorder_level':5,'movements-TOTAL_FORMS':'0','movements-INITIAL_FORMS':'0','_save':'Save'}
            response=self.client.post(reverse('studio:core_product_add'),data)
            self.assertEqual(response.status_code,302)
            p=Product.objects.get(sku='WITH-GALLERY')
            self.assertEqual(p.gallery.count(),2)
            self.assertEqual(p.effective_prices(),(800,9200))
            config,assets,_=load_config(strict=True)
            entry=config['shop']['gallery-panel'][0]
            self.assertEqual(len(entry['gallery']),2)
            self.assertTrue(all(photo['name'] in assets for photo in entry['gallery']))
            self.assertContains(self.client.get(reverse('studio:core_product_changelist')+'?promotion=now'),'WITH-GALLERY')
            self.assertContains(self.client.get(reverse('studio:commerce')),'On sale')
            preview=reverse('studio:product_preview',args=[p.pk])
            choice=json.loads(BeautifulSoup(self.client.get(preview).content,'html.parser').select_one('#choices').string)[0]
            self.assertTrue(all(self.client.get(photo['name']).status_code==200 for photo in choice['gallery']))
            unrelated=MediaAsset.objects.create(title='Unrelated')
            url=reverse('studio:product_image',args=[p.pk,unrelated.pk])
            self.assertEqual(self.client.get(url).status_code,404)
            viewer=get_user_model().objects.create_user(username='limited',is_staff=True)
            self.client.force_login(viewer)
            self.assertEqual(self.client.get(preview).status_code,403)
            viewer.user_permissions.add(Permission.objects.get(codename='view_product'))
            self.assertEqual(self.client.get(preview).status_code,200)
            data['sku']='INVALID';data['slug']='invalid';data['sale_price']='2000'
            self.client.force_login(get_user_model().objects.get(username='owner'))
            self.assertContains(self.client.post(reverse('studio:core_product_add'),data),'Sale price must be below')
            self.assertFalse(Product.objects.filter(sku='INVALID').exists())
