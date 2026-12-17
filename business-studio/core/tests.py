from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.urls import reverse
from .models import AdSettings, AdNetwork, Page, CalculatorRate, Product, AgentProfile, MenuLink, Category
from io import StringIO

class StudioTests(TestCase):
    def test_admin_requires_login(self):
        self.assertEqual(self.client.get("/admin/").status_code,302)
        self.assertIn("/admin/login/",self.client.get("/admin/")["Location"])
    def test_staff_dashboard(self):
        user=get_user_model().objects.create_superuser("owner","owner@example.test","test-password-not-production")
        self.client.force_login(user)
        self.assertContains(self.client.get("/admin/"),"Business Studio")
        self.assertEqual(self.client.get(reverse("studio:core_page_changelist")).status_code,200)
    def test_missing_ad_settings_fail_closed(self):
        r=self.client.get("/api/v1/ad-config/?page=blog&device=mobile")
        self.assertEqual(r.json()["eligible_networks"],[])
        self.assertFalse(r.json()["integration_active"])
        self.assertIn("no-store",r["Cache-Control"])
    def test_pending_network_does_not_activate(self):
        AdSettings.objects.create(enabled=True,strict_family_safe=False)
        n=AdNetwork(provider="infolinks",publisher_id="3450765",enabled=True)
        with self.assertRaises(ValidationError): n.full_clean()
        n.save()
        self.assertEqual(self.client.get("/api/v1/ad-config/?page=blog&device=mobile").json()["eligible_networks"],[])
    def test_approved_config_still_does_not_load_ads(self):
        a=AdSettings.objects.create(enabled=True,strict_family_safe=True)
        AdNetwork.objects.create(provider="adsense",publisher_id="ca-pub-test",enabled=True,approval="approved",provider_safety_reviewed=True)
        url="/api/v1/ad-config/?page=blog&device=desktop"
        self.assertEqual(self.client.get(url).json()["eligible_networks"],[])
        a.strict_family_safe=False;a.save()
        r=self.client.get(url).json()
        self.assertEqual(r["eligible_networks"],[{"provider":"adsense"}])
        self.assertFalse(r["integration_active"])
        self.assertNotIn("publisher_id",str(r))
        self.assertEqual(self.client.get("/api/v1/ad-config/?page=home&device=desktop").json()["eligible_networks"],[])
    def test_rate_validation(self):
        r=CalculatorRate(category="wallpaper",tier="standard",unit="roll",minimum=500,maximum=100,installation_pct=15)
        with self.assertRaises(ValidationError): r.full_clean()
    def test_stock_and_menu(self):
        self.assertFalse(Product(name="Sample",sku="X",price=10,stock=0).in_stock)
        with self.assertRaises(ValidationError): MenuLink(label="Bad",external_url="http://example.com").full_clean()
    def test_category_cycle(self):
        a=Category.objects.create(name="A",slug="a")
        b=Category.objects.create(name="B",slug="b",parent=a)
        a.parent=b
        with self.assertRaises(ValidationError): a.full_clean()
    def test_bootstrap_idempotent(self):
        out=StringIO()
        call_command("bootstrap_studio",stdout=out)
        count=Page.objects.count()
        self.assertEqual(count,148)
        self.assertEqual(CalculatorRate.objects.count(),21)
        self.assertEqual(AgentProfile.objects.count(),8)
        p=Page.objects.get(slug="index");p.title="My draft title";p.save()
        call_command("bootstrap_studio",stdout=out)
        self.assertEqual(Page.objects.count(),count)
        self.assertEqual(Page.objects.get(slug="index").title,"My draft title")
        self.assertFalse(AdNetwork.objects.filter(enabled=True).exists())

    def test_dashboard_actual_counts_and_links(self):
        call_command("bootstrap_studio",stdout=StringIO())
        user=get_user_model().objects.create_superuser("metric-owner","metric@example.test","local-testing-password")
        self.client.force_login(user)
        r=self.client.get("/admin/")
        values={m["label"]:m["value"] for m in r.context["studio_metrics"]}
        self.assertEqual(values["Website pages"],148)
        self.assertEqual(values["Blog records"],34)
        self.assertEqual(values["Calculator pages"],8)
        self.assertEqual(values["Networks enabled"],0)
        for group in r.context["studio_nav"]:
            for link in group["links"]:
                self.assertEqual(self.client.get(link["url"]).status_code,200)
        self.assertContains(r,"Live publishing, ad delivery and external AI execution are not connected.")
    def test_limited_staff_navigation_and_metrics(self):
        from django.contrib.auth.models import Permission
        staff=get_user_model().objects.create_user("limited",password="local-testing-password",is_staff=True)
        staff.user_permissions.add(Permission.objects.get(content_type__app_label="core",codename="view_page"))
        self.client.force_login(staff)
        r=self.client.get("/admin/")
        self.assertEqual(r.status_code,200)
        self.assertEqual([m["label"] for m in r.context["studio_metrics"]],["Website pages","Blog records","Calculator pages"])
        self.assertEqual([item["name"] for group in r.context["studio_nav"] for item in group["links"]],["Content pages"])
        self.assertEqual(self.client.get(reverse("studio:core_adnetwork_changelist")).status_code,403)
        self.assertNotContains(r,"Add Content pages")

    def test_campaign_preview_schedule_priority_and_limits(self):
        from datetime import timedelta
        from django.utils import timezone
        from .models import DirectCampaign
        from .ad_manager import evaluate_plan
        now=timezone.now()
        settings=AdSettings.objects.create(enabled=True,max_slots=1,strict_family_safe=True)
        base=dict(advertiser="Supplier",description="Home products",destination="https://example.test",category="furniture",status="approved",family_safe_reviewed=True,rights_confirmed=True,review_note="Creative reviewed",enabled=True,starts_at=now-timedelta(days=1),ends_at=now+timedelta(days=1))
        low=DirectCampaign.objects.create(headline="Low",priority=1,**base)
        high=DirectCampaign.objects.create(headline="High",priority=9,**base)
        DirectCampaign.objects.create(headline="Expired",priority=99,**{**base,"starts_at":now-timedelta(days=2),"ends_at":now})
        DirectCampaign.objects.create(headline="Unreviewed",priority=100,**{**base,"family_safe_reviewed":False})
        DirectCampaign.objects.create(headline="Unsafe URL",priority=99,**{**base,"destination":"http://example.test"})
        self.assertEqual([c.pk for c in evaluate_plan("blog","mobile",now)["campaigns"]],[high.pk])
        self.assertEqual(evaluate_plan("home","mobile",now)["campaigns"],[])
        high.mobile=False;high.save()
        self.assertEqual([c.pk for c in evaluate_plan("blog","mobile",now)["campaigns"]],[low.pk])
        settings.enabled=False;settings.save()
        self.assertEqual(evaluate_plan("blog","mobile",now)["campaigns"],[])
    def test_ad_manager_emergency_stop_and_csrf(self):
        from django.test import Client
        from django.contrib.admin.models import LogEntry
        user=get_user_model().objects.create_superuser("ad-owner","owner@example.test","test-password")
        self.client.force_login(user)
        AdSettings.objects.create(enabled=True)
        url=reverse("studio:monetization")
        self.assertContains(self.client.get(url),"Advertisement Manager")
        secure_client=Client(enforce_csrf_checks=True)
        secure_client.force_login(user)
        self.assertEqual(secure_client.post(url,{"action":"stop"}).status_code,403)
        self.assertEqual(self.client.post(url,{"action":"stop"}).status_code,302)
        self.assertFalse(AdSettings.objects.get(name="default").enabled)
        self.assertTrue(LogEntry.objects.filter(change_message__contains="Emergency stop").exists())
    def test_ad_manager_permissions(self):
        from django.contrib.auth.models import Permission
        u=get_user_model().objects.create_user("readonly-ads",password="test-password",is_staff=True)
        self.client.force_login(u)
        url=reverse("studio:monetization")
        self.assertEqual(self.client.get(url).status_code,403)
        u.user_permissions.add(*Permission.objects.filter(content_type__app_label="core",codename__in=["view_adsettings","view_adnetwork","view_directcampaign"]))
        self.assertEqual(self.client.get(url).status_code,200)
        self.assertEqual(self.client.post(url,{"action":"stop"}).status_code,403)
    def test_provider_snippet_is_escaped(self):
        from .ad_manager import provider_snippet
        n=AdNetwork(provider="infolinks",publisher_id="3450765",site_id="0")
        self.assertIn("resources.infolinks.com",provider_snippet(n))
        n.publisher_id="</script><script>alert(1)</script>"
        self.assertEqual(provider_snippet(n),"")
    def test_campaign_validation(self):
        from datetime import timedelta
        from django.utils import timezone
        from .models import DirectCampaign
        now=timezone.now()
        c=DirectCampaign(advertiser="Sponsor",headline="Test",description="Test",destination="https://example.test",category="lighting",starts_at=now,ends_at=now+timedelta(days=1),enabled=True)
        with self.assertRaises(ValidationError): c.full_clean()
