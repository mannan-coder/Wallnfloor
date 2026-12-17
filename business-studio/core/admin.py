from django.contrib import admin
from .models import Category, Page, MenuLink, MediaAsset, Product, CalculatorRate, AdSettings, AdNetwork, AgentProfile, AgentJob, SocialDraft

from django.urls import reverse
from django.contrib.admin.models import LogEntry

# Only expose models the current staff member is permitted to use.
NAV_GROUPS = [
    ("Website", [("Page","Content pages","PG"),("Category","Categories","CT"),("MenuLink","Navigation","NV"),("MediaAsset","Media library","ML")]),
    ("Commerce", [("Product","Products & inventory","PR"),("CalculatorRate","Calculator rates","CL")]),
    ("Monetization", [("AdNetwork","Ad networks","AD"),("AdSettings","Brand safety & rules","BS")]),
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
