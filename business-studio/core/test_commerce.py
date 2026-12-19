import json
from io import BytesIO
from zipfile import ZipFile
from bs4 import BeautifulSoup
from django.core.management import call_command
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from . import cms,native_site
from .models import Product,CalculatorRate,Page,SiteImport,StockMovement


class CommerceTests(TestCase):
    def setUp(self):
        self.user=get_user_model().objects.create_superuser(username='manager',password=None)
        self.client.force_login(self.user)
        self.rate=CalculatorRate.objects.create(category='flooring',tier='standard',minimum=100,
                    maximum=200,unit='sq.ft',installation_pct=12,wastage_pct=20,verified=True)
        SiteImport.objects.get_or_create(pk='navigation-v1')
        Page.objects.create(title='Flooring',slug='flooring-calculator',kind='calculator',
                            source_path='flooring-calculator.html')

    def product(self):
        return Product.objects.create(name='Oak </script> sample',slug='oak',sku='QA-1',
            price=125,unit='sq.ft',calculator_rate=self.rate,stock=150,active=True)

    def test_staging_preview_and_price_cards(self):
        self.product()
        config,_,_=native_site.load_config()
        name='flooring-calculator.html'
        html=native_site.render_file(name,config)
        doc=BeautifulSoup(html,'html.parser')
        prices=json.loads(doc.select_one('#wf-pricing').string)
        self.assertEqual(prices['products'][0]['sku'],'QA-1')
        self.assertEqual(prices['rates'][0]['installPct'],.12)
        self.assertIn('PKR 100 – 200',doc.select('#rates .wf-rate-number')[1].text)
        data,manifest=native_site.build_bundle()
        with ZipFile(BytesIO(data)) as archive:
            self.assertEqual(archive.read(name).decode(),html)
            for script in config['commerce']['scripts'].values():
                self.assertIn(script,archive.namelist())
        self.assertEqual(manifest['configuration_sha256'],cms.digest_snapshot(config))
        Product.objects.update(stock=0)
        updated,_,_=native_site.load_config()
        self.assertNotEqual(cms.digest_snapshot(updated),manifest['configuration_sha256'])
        self.assertNotIn('QA-1',native_site.render_file(name,updated))

    def test_unverified_and_inactive(self):
        item=self.product()
        item.active=False
        item.save()
        self.assertFalse(native_site.load_config()[0]['commerce']['products'])
        self.rate.verified=False
        self.rate.save()
        self.assertNotIn('commerce',native_site.load_config()[0])

    def test_invalid_units_and_ranges(self):
        item=self.product()
        item.unit='roll'
        with self.assertRaises(ValidationError): item.full_clean()
        self.rate.maximum=50
        with self.assertRaises(ValidationError): self.rate.full_clean()
        self.rate.maximum=200
        self.rate.category='blinds'
        with self.assertRaises(ValidationError): self.rate.full_clean()

    def test_adjustment_and_replay(self):
        item=self.product()
        url=reverse('studio:core_product_change',args=[item.pk])
        self.assertContains(self.client.get(url),'stock_version')
        data=dict(name=item.name,sku=item.sku,slug=item.slug,price='125',unit=item.unit,
                  calculator_rate=self.rate.pk,active='on',reorder_level='10',adjustment='-20',
                  reason='Sale 37',stock_version='0',_save='Save')
        data.update({'movements-TOTAL_FORMS':'0','movements-INITIAL_FORMS':'0'})
        response=self.client.post(url,data)
        self.assertEqual(response.status_code,302)
        item.refresh_from_db()
        self.assertEqual(item.stock,130)
        movement=StockMovement.objects.get()
        self.assertEqual((movement.actor,movement.balance,movement.change),(self.user,130,-20))
        self.assertContains(self.client.post(url,data),'Stock changed')
        data.update(stock_version=movement.pk,adjustment='-131')
        self.assertContains(self.client.post(url,data),'resulting stock')
        item.refresh_from_db()
        self.assertEqual(item.stock,130)
        self.assertContains(self.client.get(reverse('studio:commerce')),'Sale 37')

    def test_all_calculators(self):
        call_command('bootstrap_studio',verbosity=0)
        CalculatorRate.objects.update(verified=True)
        config,_,_=native_site.load_config()
        self.assertEqual(len(config['commerce']['rates']),21)
        pages=Page.objects.filter(kind='calculator')
        self.assertEqual(pages.count(),8)
        for page in pages:
            with self.subTest(path=page.source_path):
                html=native_site.render_file(page.source_path,config)
                dom=BeautifulSoup(html,'html.parser')
                data=json.loads(dom.select_one('#wf-pricing').string)
                room=page.slug=='interior-cost-calculator'
                self.assertEqual(len(data['rates']),12 if room else 3)
                if room:
                    self.assertIn('r.installPct*100',html)
                    self.assertNotIn('r.area*waste/100',html)
                else:
                    self.assertEqual(len(dom.select('#rates .wf-rate-number')),3)

    def test_restricted(self):
        self.user.is_superuser=False
        self.user.save()
        self.assertEqual(self.client.get(reverse('studio:commerce')).status_code,403)
