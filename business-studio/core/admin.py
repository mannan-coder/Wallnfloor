from django.contrib import admin
from .models import Category, Page, MenuLink, MediaAsset, Product, CalculatorRate, AdSettings, AdNetwork, AgentProfile, AgentJob, SocialDraft, DirectCampaign, ContentBlock, PageRevision

from django.urls import reverse, path
from django.core.exceptions import PermissionDenied, ValidationError
from .ad_manager import manager_view
from . import cms, visual_editor, native_admin, release_admin, catalogue, product_editor
from django.shortcuts import redirect
from django.utils.html import format_html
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
        return [
            path("commerce/product/<int:pk>/preview/", self.admin_view(catalogue.product_preview), name="product_preview"),
            path("commerce/product/<int:pk>/image/<int:asset_id>/", self.admin_view(catalogue.product_image), name="product_image"),
            path("commerce/images/", self.admin_view(catalogue.images), name="site_images"),
            path("commerce/", self.admin_view(self.commerce), name="commerce"),
            path("publish/", self.admin_view(lambda request: release_admin.panel(request,self)), name="publish_site"),
            path("native-site/", self.admin_view(lambda request: native_admin.staging(request,self)), name="native_site"),
            path("monetization/", self.admin_view(lambda request: manager_view(self, request)), name="monetization"),
            path("content/<int:pk>/checks/", self.admin_view(lambda request, pk: cms.checks(self,request,pk)), name="cms_checks"),
            path("content/", self.admin_view(lambda request: cms.cms_home(self, request)), name="cms_home"),
            path("content/<int:pk>/preview/", self.admin_view(lambda request, pk: cms.preview(self,request,pk)), name="cms_preview"),
            path("content/<int:pk>/workflow/", self.admin_view(lambda request, pk: cms.workflow(self,request,pk)), name="cms_workflow"),
            path("content/<int:pk>/export/", self.admin_view(lambda request, pk: cms.export(self,request,pk)), name="cms_export"),
            path("content/new/", self.admin_view(lambda request: visual_editor.new_page(self,request)), name="cms_visual_new"),
            path("content/<int:pk>/edit/", self.admin_view(lambda request, pk: visual_editor.visual(self,request,pk)), name="cms_visual"),
            path("content/<int:pk>/save/", self.admin_view(visual_editor.save), name="cms_visual_save"),
            path("content/media/", self.admin_view(visual_editor.media), name="cms_visual_media"),
            path("content/upload/", self.admin_view(visual_editor.upload), name="cms_visual_upload"),
            path("content/font/<str:name>/", self.admin_view(visual_editor.font_view), name="cms_font"),
            path("content/image/<int:pk>/", self.admin_view(lambda request, pk: cms.image_view(self,request,pk)), name="cms_image"),
        ] + super().get_urls()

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
            if name == "Website" and cms.can_read(request.user):
                url=reverse("studio:cms_home")
                links.insert(0, {"name":"Content Studio","code":"CS","url":url,"add_url":None,"description":"Drafts, visual preview, review and static staging export.","active":request.path.startswith(url)})
            if name=="Commerce" and request.user.has_perms(['core.view_product','core.view_calculatorrate']):
                url=reverse('studio:commerce')
                links.insert(0,dict(name='Commerce overview',code='CO',url=url,add_url=None,
                                    description='Check stock and pricing before publication.',active=request.path==url))
            if name == "Monetization" and request.user.has_perm("core.view_adsettings") and request.user.has_perm("core.view_adnetwork") and request.user.has_perm("core.view_directcampaign"):
                url=reverse("studio:monetization")
                links.insert(0, {"name":"Advertisement Manager","code":"AM","url":url,"add_url":None,"description":"Preview eligibility, safety rules and emergency controls.","active":request.path==url})
            if links:
                groups.append({"name":name,"links":links})
        context["studio_nav"] = groups
        context["studio_overview_active"] = request.path == reverse("studio:index")
        return context

    def commerce(self,request):
        from django.shortcuts import render
        if not request.user.has_perms(['core.view_product','core.view_calculatorrate']):
            raise PermissionDenied
        rates=CalculatorRate.objects.order_by('category','tier')
        products=Product.objects.all()
        return render(request,'studio/commerce.html',{**self.each_context(request),
            'title':'Commerce overview','items':products.select_related('category').order_by('-pk')[:30],'rates':rates,'verified':rates.filter(verified=True).count(),
            'total':products.count(),'out':products.filter(unavailable()).count(),
            'low':products.exclude(unavailable()).filter(stock__lte=F('reorder_level')).count(),
            'moves':StockMovement.objects.select_related('product','actor')[:15]})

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
from django.utils.html import format_html_join

class VisibleActions(admin.ModelAdmin):
    def has_delete_permission(self,request,obj=None):
        return request.GET.get('inspect')!='1' and super().has_delete_permission(request,obj)

    def has_change_permission(self,request,obj=None):
        return request.GET.get('inspect')!='1' and super().has_change_permission(request,obj)

    change_list_template = 'studio/action_list.html'
    def get_list_display(self, request):
        base = super().get_list_display(request)
        @admin.display(description='Actions')
        def row_actions(obj):
            prefix = 'studio:core_' + self.model._meta.model_name
            links = [(reverse(prefix+'_change',args=[obj.pk]), 'Edit' if self.has_change_permission(request,obj) else 'View')]
            if self.has_view_permission(request,obj) and self.has_change_permission(request,obj):
                links.insert(0,(reverse(prefix+'_change',args=[obj.pk])+'?inspect=1','View'))
            if self.model is Product and self.has_view_or_change_permission(request,obj):
                links.append((reverse('studio:product_preview',args=[obj.pk]),'Product preview'))
                if cms.can_read(request.user) and request.user.has_perm('core.add_page'):
                    links.append((reverse('studio:cms_visual_new')+f'?product={obj.pk}','Design product page'))
            if self.model is Product and self.has_add_permission(request):
                links.append((reverse(prefix+'_add')+f'?variant_of={obj.pk}','Add variant'))
            if self.model is Page and cms.can_read(request.user):
                links.append((reverse('studio:cms_preview',args=[obj.pk]),'Preview'))
            if self.has_delete_permission(request,obj):
                links.append((reverse(prefix+'_delete',args=[obj.pk]),'Delete'))
            return format_html_join(' ', '<a class="wf-row-action" href="{}">{}</a>',links)
        return (base[0],row_actions,*base[1:])

@admin.register(Category, site=studio_admin)
class CategoryAdmin(VisibleActions):
    list_display = ("name","parent","position","active")
    search_fields = ("name","slug")
    prepopulated_fields = {"slug":("name",)}
class ContentBlockInline(admin.StackedInline):
    model = ContentBlock
    fk_name = 'page'
    extra = 0
    fields = ('position','kind','heading','text','image','target')
    autocomplete_fields = ('image','target')
    # Inline permissions follow the parent page permissions.
    def has_view_permission(self, request, obj=None):
        return request.user.has_perm('core.view_page') or request.user.has_perm('core.change_page')
    def has_change_permission(self,request,obj=None):
        return request.user.has_perm('core.change_page')
    def has_add_permission(self,request,obj=None):
        return request.user.has_perm('core.change_page') or request.user.has_perm('core.add_page')
    def has_delete_permission(self,request,obj=None):
        return request.user.has_perm('core.change_page')

@admin.register(Page, site=studio_admin)
class PageAdmin(VisibleActions):
    ordering = ("-updated_at", "-pk")
    list_display = ("title","kind","content_source","status","updated_at")
    @admin.display(description='Content')
    def content_source(self,obj):
        return 'Imported' if obj.imported_at else ('Local draft' if not obj.source_path or obj.body or obj.blocks.exists() else 'Needs sync')
    list_filter = ("kind","status")
    search_fields = ("title","slug","source_path")
    prepopulated_fields = {"slug":("title",)}
    inlines = [ContentBlockInline]
    change_form_template = 'admin/core/page/change_form.html'
    fieldsets = (
        ('Page identity', {'fields':('title','slug','kind','category','source_path','status','imported_at')}),
        ('Hero and introduction', {'fields':('excerpt','hero','body')}),
        ('Search engine metadata', {'fields':('seo_title','seo_description')}),
    )
    readonly_fields = ('source_path','status','imported_at')
    autocomplete_fields = ('hero','category')
    def get_readonly_fields(self,request,obj=None):
        return self.readonly_fields + (('slug','kind') if obj and obj.source_path else ())
    def get_prepopulated_fields(self,request,obj=None):
        return {} if obj and obj.source_path else super().get_prepopulated_fields(request,obj)
    def save_model(self,request,obj,form,change):
        if change: obj.status='draft'
        super().save_model(request,obj,form,change)
    def save_formset(self,request,form,formset,change):
        if formset.model is ContentBlock:
            for block_form in formset.forms:
                if 'text' in block_form.changed_data and block_form.instance.pk:
                    block_form.instance.rich_text=''
        super().save_formset(request,form,formset,change)
    def add_view(self,request,form_url='',extra_context=None):
        if request.method=='GET' and request.GET.get('advanced')!='1' and '_popup' not in request.GET and cms.can_read(request.user) and self.has_add_permission(request):
            return redirect('studio:cms_visual_new')
        return super().add_view(request,form_url,extra_context)
    def change_view(self,request,object_id,form_url='',extra_context=None):
        obj=self.get_object(request,object_id)
        if obj and request.method=='GET' and request.GET.get('inspect')!='1' and request.GET.get('advanced')!='1' and '_popup' not in request.GET and cms.can_read(request.user):
            return redirect('studio:cms_visual',pk=obj.pk)
        context={'cms_read':cms.can_read(request.user),'cms_approve':request.user.has_perm('core.approve_page_revision'),'cms_revision':obj.revisions.first() if obj else None}
        return super().change_view(request,object_id,form_url,{**(extra_context or {}),**context})
from django import forms
from django.db.models import F
from .models import StockMovement, PRODUCT_UNITS


def unavailable():
    from django.db.models import Q
    return Q(stock=0)|Q(bundles_only=True,stock__lt=F('pack_size'))


class StockFilter(admin.SimpleListFilter):
    title = 'Stock status'
    parameter_name = 'availability'
    def lookups(self,request,model_admin):
        return [('out','Out of stock'),('low','Low stock'),('ok','Available')]
    def queryset(self,request,queryset):
        if self.value()=='out': return queryset.filter(unavailable())
        if self.value()=='low': return queryset.exclude(unavailable()).filter(stock__lte=F('reorder_level'))
        if self.value()=='ok': return queryset.exclude(unavailable()).filter(stock__gt=F('reorder_level'))
        return queryset


class SaleFilter(admin.SimpleListFilter):
    title='Promotion status'
    parameter_name='promotion'
    def lookups(self,request,model_admin):
        return [('configured','Discount configured'),('now','On sale now'),('scheduled','Scheduled'),('ended','Ended')]
    def queryset(self,request,queryset):
        from django.db.models import Q
        from django.utils import timezone
        now=timezone.now()
        configured=Q(sale_price__isnull=False)|Q(sale_pack_price__isnull=False)
        not_ended=Q(sale_ends__isnull=True)|Q(sale_ends__gt=now)
        if self.value()=='configured': return queryset.filter(configured)
        if self.value()=='now': return queryset.filter(configured,not_ended,Q(sale_starts__isnull=True)|Q(sale_starts__lte=now))
        if self.value()=='scheduled': return queryset.filter(configured,not_ended,sale_starts__gt=now)
        if self.value()=='ended': return queryset.filter(configured,sale_ends__lte=now)
        return queryset


class ProductForm(forms.ModelForm):
    selling_mode=forms.ChoiceField(choices=product_editor.MODES,required=False,label='Selling options',help_text='Choose single units, full bundles, or offer both.')
    extra_colours=forms.JSONField(required=False,widget=forms.Textarea(attrs={'rows':2}),label='Additional colours / variants',
        help_text='Create multiple colour options together. Each has its own SKU, prices and opening stock. Other details are inherited.')
    allow_extra_variants=True
    price = forms.DecimalField(help_text='Regular retail price for one chosen unit. For bundle-only sales, leave blank and set a bundle price below.',required=False,max_digits=12,decimal_places=2,min_value=0,label='Regular price (PKR)')
    unit = forms.ChoiceField(choices=PRODUCT_UNITS,help_text='The stock count and selling price use this unit. Quantities are whole units.')
    pack_size = forms.IntegerField(initial=1,min_value=1,required=False,label='Units per bundle')
    bundles_received = forms.IntegerField(required=False,label='Bundle adjustment',help_text='For example, 3 bundles of 12 adds 36 units. Use a negative number to issue bundles.')
    def clean_pack_size(self):
        return self.cleaned_data.get('pack_size') or 1

    stock_version = forms.IntegerField(widget=forms.HiddenInput,required=False)

    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        # Preserve older custom units without silently changing their inventory meaning.
        if 'pack_price' in self.fields: self.fields['pack_price'].label='Regular bundle price (PKR)'
        if 'selling_mode' in self.fields:
            try: size=int(self.initial.get('pack_size',self.instance.pack_size))
            except (TypeError,ValueError): size=1
            only=self.initial.get('bundles_only',self.instance.bundles_only)
            self.initial['selling_mode']='bundles' if only else 'both' if size>1 else 'pieces'
        if not self.allow_extra_variants and 'extra_colours' in self.fields:
            self.fields['extra_colours'].widget.attrs['disabled']=True
            self.fields['extra_colours'].help_text='Adding variants requires Add product permission.'
        existing_unit=self.instance.unit if self.instance.pk else (self.data.get('unit') if self.is_bound else self.initial.get('unit'))
        if 'unit' in self.fields and existing_unit and existing_unit not in dict(PRODUCT_UNITS) and Product.objects.filter(unit=existing_unit).exists():
            self.fields['unit'].choices=[*PRODUCT_UNITS,(existing_unit,existing_unit+' (existing)')]
        if self.instance.pk:
            self.initial['stock_version']=self.instance.movements.values_list('pk',flat=True).first() or 0

    adjustment = forms.IntegerField(required=False,help_text='Use +10 to receive or -3 to issue stock.')
    reason = forms.CharField(max_length=180,required=False,help_text='Required for any change in stock.')
    class Meta:
        model = Product
        fields = '__all__'
        widgets={'bundles_only':forms.HiddenInput()}

    def clean(self):
        data=super().clean()
        mode=data.get('selling_mode')
        if mode:
            try: product_editor.normalize_mode(data,mode)
            except ValidationError as exc: self.add_error('selling_mode',exc)
        if data.get('price') is None and 'price' not in self.errors:
            if data.get('bundles_only') and data.get('pack_price') and data.get('pack_size'):
                from decimal import Decimal
                data['price']=(data['pack_price']/data['pack_size']).quantize(Decimal('0.01'))
            else:
                self.add_error('price','Enter a unit price or set a bundle price and choose bundles only.')
        delta=(data.get('adjustment') or 0)+(data.get('bundles_received') or 0)*(data.get('pack_size') or 1)
        data['adjustment']=delta
        if delta and not data.get('reason'):
            self.add_error('reason','Enter an invoice, sale or correction reference.')
        if self.instance.pk:
            current=Product.objects.select_for_update().get(pk=self.instance.pk)
            latest=current.movements.values_list('pk',flat=True).first() or 0
            if delta and data.get('stock_version')!=latest:
                raise forms.ValidationError('Stock changed. Reload the product and check its balance before adjusting.')
            if (latest or current.stock) and data.get('unit')!=current.unit:
                self.add_error('unit','Create a separate SKU for a different stock unit.')
            self.instance.stock=current.stock
        if not 0<=self.instance.stock+delta<=2147483647:
            self.add_error('adjustment','The resulting stock must be between 0 and 2,147,483,647.')
        return data

    def _post_clean(self):
        super()._post_clean()
        self.colour_objects=[]
        if self.errors: return
        rows=self.cleaned_data.get('extra_colours')
        if rows:
            if not self.allow_extra_variants:
                self.add_error('extra_colours','You do not have permission to add SKUs.')
                return
            try: self.colour_objects=product_editor.new_colours(self.instance,rows)
            except ValidationError as exc: self.add_error('extra_colours',exc)


class Movements(admin.TabularInline):
    model=StockMovement
    fields=readonly_fields=('created_at','actor','change','balance','reason')
    extra=0
    can_delete=False
    def has_add_permission(self,request,obj=None): return False
    def has_change_permission(self,request,obj=None): return False
    def has_view_permission(self,request,obj=None): return request.user.has_perm('core.view_product')


@admin.register(Product, site=studio_admin)
class ProductAdmin(VisibleActions):
    form=ProductForm
    inlines=[Movements]
    readonly_fields=('stock','product_page','price_summary')
    fieldsets=(
        ('Product',{'fields':('name','sku','slug','category','brand','material','description','care','image','gallery')}),
        ('Storefront and variants',{'fields':('family','colour','specification','extra_colours','storefront','product_page'),
          'description':'Add several colours below, each with its own SKU and stock. The family key groups options on one product page. Saved products can be linked in Content Studio and designed in the visual editor.'}),
        ('Price and calculator',{'fields':('unit','price','cost_price','calculator_rate','coverage','active'),
          'description':'Choose the selling unit. Calculator linkage is optional and independent of the storefront. The website uses verified calculator tiers. Active products with Storefront enabled are eligible for the next release.'}),
        ('Bundles and boxes',{'fields':('selling_mode','pack_size','pack_price','bundles_only'),
          'description':'Stock and unit price are for ONE panel, roll or selling unit. Choose single units, full bundles or both.'}),
        ('Sale & promotions',{'fields':('sale_price','sale_pack_price','sale_starts','sale_ends','price_summary'),
          'description':'Optional discount per unit or per bundle. Leave dates empty for an immediate ongoing discount. Preview follows the dates in Pakistan time. Live static releases must be republished at sale start/end; no automatic live scheduling is configured.'}),
        ('Search engine details',{'fields':('seo_title','seo_description'),'description':'Optional overrides for the automatic product page. Product description, images, SKU, availability and price are used automatically.'}),
        ('Inventory',{'fields':('stock','stock_version','bundles_received','adjustment','reason','reorder_level'),
          'description':'Enter opening stock as a positive adjustment. Estimates never deduct inventory.'}),
    )
    list_display = ('name','sku','variant','regular_price','current_price','sale_status','unit','stock','packs','availability','storefront','active')

    @admin.display(description='Regular price (PKR)')
    def regular_price(self,obj):
        if obj.bundles_only: return f'{obj.bundle_price} / bundle of {obj.pack_size}'
        return f'{obj.price} / {obj.unit}'+(f' · {obj.bundle_price} / bundle' if obj.pack_size>1 else '')

    @admin.display(description='Current price (PKR)')
    def current_price(self,obj):
        unit,pack=obj.effective_prices()
        if obj.bundles_only: return f'{pack} / bundle of {obj.pack_size}'
        return f'{unit} / {obj.unit}'+(f' · {pack} / bundle' if obj.pack_size>1 else '')

    @admin.display(description='Sale status')
    def sale_status(self,obj):
        return obj.sale_status

    @admin.display(description='Product page')
    def product_page(self,obj):
        if not obj or not obj.pk:
            return 'Save this product, then design its linked page in Content Studio.'
        return format_html('<a href="{}?product={}">Design linked page in Content Studio</a> · <a href="{}" target="_blank" rel="noopener">Quick preview ↗</a>',reverse('studio:cms_visual_new'),obj.pk,reverse('studio:product_preview',args=[obj.pk]))

    @admin.display(description='Current offer')
    def price_summary(self,obj):
        if not obj or not obj.pk: return 'Save to calculate the current offer.'
        unit,pack=obj.effective_prices()
        if obj.bundles_only: return f'{obj.sale_status} · PKR {pack} / bundle of {obj.pack_size}'
        return f'{obj.sale_status} · PKR {unit} / {obj.unit}' + (f' · PKR {pack} / bundle of {obj.pack_size}' if obj.pack_size>1 else '')
    @admin.display(description='Bundles + loose')
    def packs(self,obj):
        return '%s + %s'%divmod(obj.stock,obj.pack_size) if obj.pack_size>1 else '—'

    def get_changeform_initial_data(self,request):
        initial=super().get_changeform_initial_data(request)
        initial.setdefault('storefront',True)
        source_id=request.GET.get('variant_of','')
        if source_id.isascii() and source_id.isdigit() and len(source_id)<19 and self.has_view_permission(request):
            source=Product.objects.filter(pk=request.GET['variant_of']).first()
            if source:
                initial={k:getattr(source,k) for k in ('name','description','brand','material','care','unit','price','cost_price','coverage','pack_size','pack_price','bundles_only','specification','seo_title','seo_description')}
                initial.update(family=source.family or source.slug,category=source.category_id,image=source.image_id,calculator_rate=source.calculator_rate_id,storefront=source.storefront,gallery=list(source.gallery.values_list('pk',flat=True)))
        return initial

    list_filter = (StockFilter,SaleFilter,'active','storefront','category','calculator_rate__category')
    list_select_related=('calculator_rate',)
    search_fields = ('name','sku','slug','family','colour','specification','brand','material')
    prepopulated_fields = {'slug':('name',)}
    list_per_page=25
    ordering=('-pk',)

    @admin.display(description='Availability')
    def availability(self,obj):
        return 'Out of stock' if not obj.available else 'Low stock' if obj.stock<=obj.reorder_level else 'Available'

    def get_form(self,request,obj=None,**kwargs):
        form=super().get_form(request,obj,**kwargs)
        form.allow_extra_variants=self.has_add_permission(request)
        return form

    def save_related(self,request,form,formsets,change):
        super().save_related(request,form,formsets,change)
        for child in form.colour_objects:
            child.save()
            child.gallery.set(form.instance.gallery.all())
            if child.stock:
                StockMovement.objects.create(product=child,actor=request.user,change=child.stock,balance=child.stock,reason='Opening stock for colour variant')
            from django.contrib.admin.models import ADDITION
            LogEntry.objects.log_actions(user_id=request.user.pk,queryset=Product.objects.filter(pk=child.pk),action_flag=ADDITION,change_message='Created colour variant with product.')

    def save_model(self,request,obj,form,change):
        delta=form.cleaned_data.get('adjustment') or 0
        obj.stock+=delta
        super().save_model(request,obj,form,change)
        if delta:
            StockMovement.objects.create(product=obj,actor=request.user,change=delta,
                                         balance=obj.stock,reason=form.cleaned_data['reason'])


@admin.register(CalculatorRate, site=studio_admin)
class RateAdmin(VisibleActions):
    list_display = ('category','tier','unit','minimum','maximum','installation_pct','wastage_pct','verified')
    list_filter = ('category','tier','verified')
    list_editable=('minimum','maximum','installation_pct','wastage_pct','verified')
    def delete_model(self,request,obj):
        from .models import SiteImport
        SiteImport.objects.get_or_create(key=f'deleted:{obj.category}:{obj.tier}')
        super().delete_model(request,obj)
    def save_model(self,request,obj,form,change):
        from .models import SiteImport
        super().save_model(request,obj,form,change)
        SiteImport.objects.filter(key=f'deleted:{obj.category}:{obj.tier}').delete()
    ordering=('category','tier')
    def get_readonly_fields(self,request,obj=None):
        return ('category','tier') if obj else ()
    actions=None


@admin.register(AdNetwork, site=studio_admin)
class NetworkAdmin(VisibleActions):
    list_display = ("provider","approval","enabled","provider_safety_reviewed")
    list_filter = ("approval","enabled")
@admin.register(AdSettings, site=studio_admin)
class SettingsAdmin(VisibleActions):
    list_display = ("name","enabled","strict_family_safe","max_slots")
    def has_add_permission(self,request):
        return super().has_add_permission(request) and not AdSettings.objects.exists()
@admin.register(AgentProfile, site=studio_admin)
class AgentAdmin(VisibleActions):
    list_display = ("name","role","enabled","daily_budget_usd")
@admin.register(AgentJob, site=studio_admin)
class JobAdmin(VisibleActions):
    list_display = ("agent","status","created_at")
    list_filter = ("status",)
@admin.register(SocialDraft, site=studio_admin)
class SocialAdmin(VisibleActions):
    list_display = ("channel","page","status","scheduled_at")
    list_filter = ("channel","status")
@admin.register(MenuLink,site=studio_admin)
class MenuAdmin(VisibleActions):
    def changelist_view(self,request,extra_context=None):
        from .navigation import builder
        if (cms.can_read(request.user) and self.has_change_permission(request)
                and '_popup' not in request.GET and '_list' not in request.GET
                and (request.method=='GET' or request.content_type=='application/json')):
            return builder(request,self.admin_site)
        if '_list' in request.GET:
            request.GET=request.GET.copy()
            request.GET.pop('_list')
        return super().changelist_view(request,extra_context)

    ordering=('location','position','pk')
    list_display=('label','location','destination','position','active')
    list_editable=('position','active')
    @admin.display(description='Destination')
    def destination(self,obj):
        return obj.page.slug+'.html' if obj.page_id else obj.contact_url()
    def get_queryset(self,request):
        return super().get_queryset(request).select_related('page')
    list_filter=('location','active')
    search_fields=('label',)
    autocomplete_fields=('page',)

@admin.register(MediaAsset,site=studio_admin)
class MediaAdmin(VisibleActions):
    list_display=('title','local_path','rights_confirmed','ai_generated')
    list_filter=('rights_confirmed','ai_generated')
    search_fields=('title','alt_text','local_path')
    fieldsets=(('Image',{'fields':('title','upload','local_path','source_url','alt_text')}),('Rights',{'fields':('rights_confirmed','license_note','ai_generated')}))
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.auth.admin import UserAdmin, GroupAdmin
studio_admin.register(get_user_model(), UserAdmin)
studio_admin.register(Group, GroupAdmin)

@admin.register(DirectCampaign, site=studio_admin)
class DirectCampaignAdmin(VisibleActions):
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
