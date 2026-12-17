from django.contrib import admin
from .models import Category, Page, MenuLink, MediaAsset, Product, CalculatorRate, AdSettings, AdNetwork, AgentProfile, AgentJob, SocialDraft, DirectCampaign

from django.urls import reverse, path
from django.core.exceptions import PermissionDenied
from .ad_manager import manager_view
from django.contrib.admin.models import LogEntry

# Only expose models the current staff member is permitted to use.
NAV_GROUPS = [
    ("Website", [("Page","Content pages","PG"),("Category","Categories","CT"),("MenuLink","Navigation","NV"),("MediaAsset","Media library","ML")]),
    ("Commerce", [("Product","Products & inventory","PR"),("CalculatorRate","Calculator rates","CL")]),
    ("Monetization", [("AdNetwork","Ad networks","AD"),("AdSettings","Brand safety & rules","BS"),("DirectCampaign","Direct sponsorships","DS")]),
    ("AI & marketing", [("AgentProfile","Agent profiles","AI"),("AgentJob","Agent jobs","JB"),("SocialDraft","Social drafts","SO")]),
    ("Administration", [("User","Users","US"),("Group","Roles & permissions","RL")]),
]
DESCRIPTIONS = {
    "Page":"Draft content, page types and SEO metadata.",
    "Category":"Organize categories and nested collections.",
    "MenuLink":"Manage planned header, footer and drawer links.",
    "MediaAsset":"Manage media references, rights and alt text.",
    "Product":"Maintain SKUs, prices, stock and product details.",
    "CalculatorRate":"Configure material rates and installation allowances.",
    "DirectCampaign":"Review and schedule direct sponsored placements.",
    "AdNetwork":"Review provider approvals and network configuration.",
    "AdSettings":"Set desired safety policy and advertising limits.",
    "AgentProfile":"Configure agent roles and planning budgets.",
    "AgentJob":"Manage briefs and review agent job records.",
    "SocialDraft":"Prepare captions and planned publishing dates.",
    "User":"Manage staff accounts and access.",
    "Group":"Configure model-level roles and permissions.",
}

class StudioAdmin(admin.AdminSite):
    site_header = "Wall & Floor | Business Studio"
    site_title = "Business Studio"
    index_title = "Overview"
    enable_nav_sidebar = True

    def get_urls(self):
        return [path("monetization/", self.admin_view(lambda request: manager_view(self, request)), name="monetization")] + super().get_urls()

    def each_context(self, request):
        context = super().each_context(request)
        available = {m["object_name"]:m for app in context["available_apps"] for m in app["models"]}
        groups = []
        for name, items in NAV_GROUPS:
            links = []
            for key, label, code in items:
                model = available.get(key)
                if not model:
                    continue
                url = model.get("admin_url") or model.get("add_url")
                if not url:
                    continue
                links.append({"name":label,"code":code,"url":url,"add_url":model.get("add_url"),"description":DESCRIPTIONS[key],"active":request.path.startswith(url)})
            if name == "Monetization" and request.user.has_perm("core.view_adsettings") and request.user.has_perm("core.view_adnetwork") and request.user.has_perm("core.view_directcampaign"):
                url=reverse("studio:monetization")
                links.insert(0, {"name":"Advertisement Manager","code":"AM","url":url,"add_url":None,"description":"Preview eligibility, safety rules and emergency controls.","active":request.path==url})
            if links:
                groups.append({"name":name,"links":links})
        context["studio_nav"] = groups
        context["studio_overview_active"] = request.path == reverse("studio:index")
        return context

    def index(self, request, extra_context=None):
        def can_read(model):
            opts=model._meta
            return any(request.user.has_perm(f"{opts.app_label}.{action}_{opts.model_name}") for action in ("view","change"))
        metrics=[]
        def metric(model,label,value,note,code):
            if can_read(model):
                metrics.append({"label":label,"value":value(),"note":note,"code":code,"url":reverse(f"studio:{model._meta.app_label}_{model._meta.model_name}_changelist")})
        metric(Page,"Website pages",lambda:Page.objects.count(),"Imported and new page records","PG")
        metric(Page,"Blog records",lambda:Page.objects.filter(kind="blog").exclude(slug="blog").count(),"Content drafts and metadata","BL")
        metric(Page,"Calculator pages",lambda:Page.objects.filter(kind="calculator").count(),"Existing estimator pages","CL")
        metric(Product,"Products",lambda:Product.objects.count(),"Catalog and inventory","PR")
        metric(AgentProfile,"Agent profiles",lambda:AgentProfile.objects.count(),"Registered profiles, not active agents","AI")
        metric(AdNetwork,"Networks enabled",lambda:AdNetwork.objects.filter(enabled=True).count(),"Configuration only; live ads disconnected","AD")
        actions = LogEntry.objects.filter(user=request.user).select_related("content_type").order_by("-action_time")[:8]
        return super().index(request, {**(extra_context or {}),"studio_metrics":metrics,"studio_actions":actions})

studio_admin = StudioAdmin(name="studio")
@admin.register(Category, site=studio_admin)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name","parent","position","active")
    search_fields = ("name","slug")
    prepopulated_fields = {"slug":("name",)}
@admin.register(Page, site=studio_admin)
class PageAdmin(admin.ModelAdmin):
    list_display = ("title","kind","status","updated_at")
    list_filter = ("kind","status")
    search_fields = ("title","slug","source_path")
    prepopulated_fields = {"slug":("title",)}
@admin.register(Product, site=studio_admin)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name","sku","price","stock","active")
    list_filter = ("active","category")
    search_fields = ("name","sku")
    prepopulated_fields = {"slug":("name",)}
@admin.register(CalculatorRate, site=studio_admin)
class RateAdmin(admin.ModelAdmin):
    list_display = ("category","tier","minimum","maximum","installation_pct","verified")
    list_filter = ("category","tier","verified")
@admin.register(AdNetwork, site=studio_admin)
class NetworkAdmin(admin.ModelAdmin):
    list_display = ("provider","approval","enabled","provider_safety_reviewed")
    list_filter = ("approval","enabled")
@admin.register(AdSettings, site=studio_admin)
class SettingsAdmin(admin.ModelAdmin):
    list_display = ("name","enabled","strict_family_safe","max_slots")
    def has_add_permission(self,request):
        return super().has_add_permission(request) and not AdSettings.objects.exists()
@admin.register(AgentProfile, site=studio_admin)
class AgentAdmin(admin.ModelAdmin):
    list_display = ("name","role","enabled","daily_budget_usd")
@admin.register(AgentJob, site=studio_admin)
class JobAdmin(admin.ModelAdmin):
    list_display = ("agent","status","created_at")
    list_filter = ("status",)
@admin.register(SocialDraft, site=studio_admin)
class SocialAdmin(admin.ModelAdmin):
    list_display = ("channel","page","status","scheduled_at")
    list_filter = ("channel","status")
studio_admin.register(MenuLink)
studio_admin.register(MediaAsset)
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.auth.admin import UserAdmin, GroupAdmin
studio_admin.register(get_user_model(), UserAdmin)
studio_admin.register(Group, GroupAdmin)

@admin.register(DirectCampaign, site=studio_admin)
class DirectCampaignAdmin(admin.ModelAdmin):
    list_display = ("advertiser","headline","status","enabled","family_safe_reviewed","priority","monthly_fee_pkr","starts_at","ends_at")
    list_filter = ("status","enabled","family_safe_reviewed","category")
    search_fields = ("advertiser","headline")
    readonly_fields = ("updated_at",)
    ordering = ("-priority","advertiser")
    fieldsets = (
        ("Creative", {"fields":("advertiser","headline","description","destination","category")}),
        ("Review & activation", {"fields":("status","family_safe_reviewed","rights_confirmed","review_note","enabled")}),
        ("Targeting & schedule", {"fields":("blog","calculator","mobile","desktop","starts_at","ends_at")}),
        ("Commercial terms", {"fields":("priority","monthly_fee_pkr","updated_at")}),
    )
    def save_model(self,request,obj,form,change):
        # A changed creative/destination must be re-reviewed, even if old approval was checked.
        if change and set(form.changed_data) & {"advertiser","headline","description","destination","category"}:
            obj.enabled=False;obj.status="draft";obj.family_safe_reviewed=False;obj.rights_confirmed=False;obj.review_note=""
        super().save_model(request,obj,form,change)
