from django.contrib import admin
from .models import Category, Page, MenuLink, MediaAsset, Product, CalculatorRate, AdSettings, AdNetwork, AgentProfile, AgentJob, SocialDraft

class StudioAdmin(admin.AdminSite):
    site_header = "Wall & Floor | Business Studio"
    site_title = "Business Studio"
    index_title = "Administration • Development workspace"
    def index(self, request, extra_context=None):
        counts = {"pages":Page.objects.count(),"products":Product.objects.count(),"agents":AgentProfile.objects.count(),"ads":AdNetwork.objects.filter(enabled=True).count()}
        return super().index(request, {**(extra_context or {}),"studio_counts":counts})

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
