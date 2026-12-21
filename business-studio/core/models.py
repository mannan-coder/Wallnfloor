from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator, FileExtensionValidator, validate_email
from urllib.parse import urlsplit, quote, urlencode
import re
from django.conf import settings
from django.utils import timezone

class Category(models.Model):
    name = models.CharField(max_length=140, unique=True)
    slug = models.SlugField(max_length=160, unique=True)
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.PROTECT, related_name='children')
    description = models.TextField(blank=True)
    position = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)
    def __str__(self): return self.name
    def clean(self):
        super().clean()
        seen = {self.pk} if self.pk else set()
        p = self.parent
        while p:
            if p.pk in seen: raise ValidationError({"parent":"Category cycles are not allowed."})
            seen.add(p.pk); p = p.parent

class Page(models.Model):
    shop_product = models.ForeignKey('Product',null=True,blank=True,on_delete=models.PROTECT,related_name='linked_pages',editable=False)
    shop_key = models.SlugField(max_length=180,null=True,blank=True,unique=True,editable=False)
    shop_design = models.JSONField(default=dict,blank=True,editable=False)
    title = models.CharField(max_length=220)
    slug = models.SlugField(max_length=180, unique=True)
    kind = models.CharField(max_length=24, choices=[('home','Home'),('blog','Blog'),('category','Category'),('product','Product'),('calculator','Calculator'),('standard','Standard')], default='standard')
    category = models.ForeignKey('Category', null=True, blank=True, on_delete=models.PROTECT)
    source_path = models.CharField(max_length=240, blank=True)
    body = models.TextField(blank=True, help_text='Plain-text opening paragraphs. Add ordered sections below.')
    excerpt = models.TextField(blank=True, help_text='Short introduction for the page hero.')
    hero = models.ForeignKey('MediaAsset', null=True, blank=True, on_delete=models.PROTECT, related_name='hero_pages')
    appearance = models.JSONField(default=dict, blank=True, editable=False)
    imported_at = models.DateTimeField(null=True, blank=True, editable=False)
    source_digest = models.CharField(max_length=64, blank=True, editable=False)
    seo_title = models.CharField(max_length=220, blank=True)
    seo_description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=[('draft','Draft'),('review','Ready for review'),('approved','Approved for future publishing')], default='draft')
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        permissions = [('approve_page_revision', 'Can approve CMS revisions for staging export')]
    def __str__(self): return self.title
    def clean(self):
        super().clean()
        if self.shop_product_id:
            if self.kind!='product' or self.source_path or self.shop_key!=(self.shop_product.family or self.shop_product.slug):
                raise ValidationError('A linked shop page must keep its product family and product page type.')
        elif self.shop_key:
            raise ValidationError('Select a linked product.')

class MenuLink(models.Model):
    label = models.CharField(max_length=100)
    page = models.ForeignKey('Page', null=True, blank=True, on_delete=models.PROTECT)
    external_url = models.URLField(blank=True)
    location = models.CharField(max_length=16, choices=[('header','Header'),('footer','Footer'),('drawer','Hamburger'),('top','Header extra'),('bottom','Footer extra'),('hero','Home category bar')], default='header')
    placement = models.CharField(max_length=12, choices=[('auto','Automatic'),('left','Left of logo'),('right','Right of logo'),('actions','Action buttons'),('main','Main links'),('categories','Category links'),('social','Social links')], default='auto')
    position = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)
    appearance = models.CharField(max_length=12, choices=[('link','Text link'),('primary','Solid button'),('outline','Outline button')], default='link')
    button_size = models.CharField(max_length=12, choices=[('compact','Compact'),('regular','Regular')], default='compact')
    new_tab = models.BooleanField(default=False)
    action = models.CharField(max_length=12, choices=[('link','Page or website'),('whatsapp','WhatsApp chat'),('phone','Call'),('email','Email')], default='link')
    contact_value = models.CharField(max_length=254, blank=True)
    contact_message = models.CharField(max_length=300, blank=True)
    def __str__(self): return self.label

    def contact_url(self):
        if self.action == 'whatsapp':
            phone = self.contact_value.removeprefix('+')
            return 'https://wa.me/'+phone+('?' + urlencode({'text':self.contact_message}) if self.contact_message else '')
        if self.action == 'phone':
            return 'tel:'+self.contact_value
        if self.action == 'email':
            return 'mailto:'+quote(self.contact_value, safe='@+._-')
        return self.external_url

    def clean(self):
        super().clean()
        allowed={'header':{'auto','left','right','actions'},'drawer':{'auto','main','categories','actions'},'footer':{'auto','main','social'},'top':{'auto'},'bottom':{'auto'},'hero':{'auto'}}
        if self.placement not in allowed.get(self.location,set()):
            raise ValidationError({'placement':'Choose a placement available for this menu.'})
        if self.action == 'link':
            if bool(self.page_id)==bool(self.external_url):
                raise ValidationError("Select a page OR an external URL.")
            if self.external_url:
                try:
                    parts=urlsplit(self.external_url)
                    if parts.scheme!='https' or not parts.hostname or parts.username or parts.password:
                        raise ValueError()
                except ValueError:
                    raise ValidationError({"external_url":"Use a valid HTTPS address without credentials."})
            if self.contact_value or self.contact_message:
                raise ValidationError("Clear contact details for page or website links.")
        else:
            if self.page_id or self.external_url:
                raise ValidationError("Contact actions cannot also link to a page or external URL.")
            if self.action in ('phone','whatsapp'):
                if not re.fullmatch(r'\+[1-9][0-9]{6,14}',self.contact_value):
                    raise ValidationError({"contact_value":"Enter an international number such as +923001234567 (digits only after +)."})
            elif self.action=='email':
                try: validate_email(self.contact_value)
                except ValidationError:
                    raise ValidationError({"contact_value":"Enter a valid email address."})
                if any(c in self.contact_value for c in '?&#%\r\n'):
                    raise ValidationError({"contact_value":"Email address contains unsupported characters."})
            if self.action!='whatsapp' and self.contact_message:
                raise ValidationError("A preset message is only supported for WhatsApp.")
            if self.action in ('phone','email') and self.new_tab:
                raise ValidationError("Call and email actions use the device's app, not a new browser tab.")

class MediaAsset(models.Model):
    title = models.CharField(max_length=180)
    source_url = models.URLField(blank=True)
    local_path = models.CharField(max_length=240, blank=True)
    alt_text = models.CharField(max_length=250, blank=True)
    license_note = models.TextField(blank=True)
    rights_confirmed = models.BooleanField(default=False)
    ai_generated = models.BooleanField(default=False)
    upload = models.ImageField(upload_to='editorial/%Y/%m/', blank=True, validators=[FileExtensionValidator(['jpg','jpeg','png','webp'])])
    def __str__(self): return self.title
    def clean(self):
        super().clean()
        from .cms_assets import check_asset
        if sum(bool(x) for x in (self.upload,self.local_path,self.source_url)) != 1:
            raise ValidationError('Choose exactly one image source: upload, existing asset path, or reference URL.')
        if self.source_url and not self.source_url.startswith('https://'):
            raise ValidationError({'source_url':'Use an HTTPS reference URL.'})
        if self.upload or self.local_path:
            check_asset(self)
        if self.rights_confirmed and (not self.license_note.strip() or not self.alt_text.strip()):
            raise ValidationError('Rights confirmation requires a license note and alternative text.')

UNITS = {'wallpaper':'roll', 'moulding':'ft', 'flooring':'sq.ft', 'wall-panel':'sq.ft',
         'blinds':'sq.ft', 'ceiling':'sq.ft', 'curtains':'sq.ft'}
CUTTING = {'wallpaper','flooring','wall-panel','moulding'}


PRODUCT_UNITS = (
    ('piece','Piece (pc)'),('panel','Panel'),('roll','Roll'),('sheet','Sheet'),('tile','Tile'),
    ('box','Box'),('bundle','Bundle'),('pack','Pack'),('set','Set'),('pair','Pair'),
    ('sq.ft','Square foot (sq.ft)'),('sq.m','Square metre (m²)'),('sq.yd','Square yard'),
    ('ft','Linear foot (ft)'),('meter','Linear metre (m)'),('yard','Linear yard'),
    ('window','Window'),('door','Door'),('kg','Kilogram'),('litre','Litre'),('job','Job / service'),
)

class Product(models.Model):
    brand = models.CharField(max_length=120,blank=True)
    material = models.CharField(max_length=160,blank=True,help_text='For example: PVC, MDF, vinyl or engineered wood.')
    care = models.TextField(blank=True,verbose_name='Installation & care')
    seo_title = models.CharField(max_length=160,blank=True,help_text='Optional. Defaults to product name.')
    seo_description = models.CharField(max_length=320,blank=True,help_text='Optional. Defaults to product description.')
    gallery = models.ManyToManyField('MediaAsset',blank=True,related_name='product_galleries',help_text='Additional product photos. Use the existing website image or media picker.')
    cost_price = models.DecimalField(max_digits=12,decimal_places=2,null=True,blank=True,validators=[MinValueValidator(0)],verbose_name='Cost per stock unit (PKR)',help_text='Private purchase cost. Never included in the storefront or calculator.')
    sale_price = models.DecimalField(max_digits=12,decimal_places=2,null=True,blank=True,validators=[MinValueValidator(0.01)],verbose_name='Sale price per unit (PKR)')
    sale_pack_price = models.DecimalField(max_digits=12,decimal_places=2,null=True,blank=True,validators=[MinValueValidator(0.01)],verbose_name='Sale price per bundle (PKR)')
    sale_starts = models.DateTimeField(null=True,blank=True,verbose_name='Sale starts (PKT)')
    sale_ends = models.DateTimeField(null=True,blank=True,verbose_name='Sale ends (PKT)')

    family = models.SlugField(max_length=180,blank=True,help_text='Shared product URL key for all colour or size options. Leave empty for a standalone SKU.')
    colour = models.CharField(max_length=80,blank=True)
    specification = models.CharField(max_length=180,blank=True,help_text='Size, finish, thickness or fabric, e.g. 8 ft × 6 in · 12 mm.')
    storefront = models.BooleanField(default=False,help_text='Include this active SKU in the shop on the next release.')
    pack_size = models.PositiveIntegerField(default=1,validators=[MinValueValidator(1)],verbose_name='Units per bundle')
    pack_price = models.DecimalField(max_digits=12,decimal_places=2,null=True,blank=True,validators=[MinValueValidator(0.01)],verbose_name='Bundle price (PKR)',help_text='Optional. Defaults to unit price × units per bundle.')
    bundles_only = models.BooleanField(default=False,help_text='Round orders up to complete bundles. Otherwise, allow loose units.')
    coverage = models.DecimalField(max_digits=10,decimal_places=4,null=True,blank=True,validators=[MinValueValidator(0.0001)],help_text='Calculator units covered by ONE item, e.g. 4 sq.ft per panel or 8 ft per trim strip.')

    @property
    def selling_mode(self):
        return 'bundles' if self.bundles_only else 'both' if self.pack_size>1 else 'pieces'

    @property
    def variant(self):
        return ' · '.join(filter(None,[self.colour,self.specification])) or self.sku

    @property
    def bundle_price(self):
        return self.pack_price if self.pack_price is not None else self.price*self.pack_size

    def sale_window(self, at=None):
        at=at or timezone.now()
        if self.sale_price is None and self.sale_pack_price is None:
            return 'No sale'
        if self.sale_ends and at>=self.sale_ends:
            return 'Ended'
        if self.sale_starts and at<self.sale_starts:
            return 'Scheduled'
        return 'On sale'

    def effective_prices(self, at=None):
        unit,pack=self.price,self.bundle_price
        if self.sale_window(at)=='On sale':
            if not self.bundles_only and self.sale_price is not None:
                unit=self.sale_price
                # Loose purchases must never cost less than the automatically applied bundle.
                if self.pack_size>1:
                    pack=min(pack,unit*self.pack_size)
                else:
                    pack=unit
            if self.sale_pack_price is not None:
                pack=min(pack,self.sale_pack_price)
        return unit,pack

    @property
    def effective_unit_price(self):
        return self.effective_prices()[0]

    @property
    def effective_bundle_price(self):
        return self.effective_prices()[1]

    @property
    def sale_status(self):
        return self.sale_window()

    @property
    def available(self):
        return self.stock>= (self.pack_size if self.bundles_only else 1)

    calculator_rate = models.ForeignKey('CalculatorRate', null=True, blank=True, on_delete=models.PROTECT,
        help_text='Optional. Active products appear on the linked calculator after rate verification and publication.')
    reorder_level = models.PositiveIntegerField(default=0, help_text='Low stock warning at or below this quantity.')

    def clean(self):
        super().clean()
        errors={}
        if self.pk and self.linked_pages.exclude(shop_key=self.family or self.slug).exists():
            errors['family']='This SKU anchors a linked product page. Keep the family key unchanged.'
        if self.sale_price is not None:
            if self.bundles_only:
                errors['sale_price']='For bundle-only products, enter a sale price per bundle instead.'
            elif self.price is None or self.sale_price>=self.price:
                errors['sale_price']='Sale price must be below the regular unit price.'
        if self.sale_pack_price is not None:
            if not self.pack_size or self.pack_size<2:
                errors['sale_pack_price']='Set at least two units per bundle before discounting a bundle.'
            elif self.price is not None and self.sale_pack_price>=self.bundle_price:
                errors['sale_pack_price']='Sale bundle price must be below the regular bundle price.'
        if (self.sale_starts or self.sale_ends) and self.sale_price is None and self.sale_pack_price is None:
            errors['sale_starts']='Enter a sale price before scheduling a sale.'
        if self.sale_starts and self.sale_ends and self.sale_ends<=self.sale_starts:
            errors['sale_ends']='End must be after the start.'
        if errors:
            raise ValidationError(errors)
        if self.pack_size and self.pack_size==1 and (self.pack_price is not None or self.bundles_only):
            raise ValidationError({'pack_size':'Enter at least two units for a bundle.'})
        if self.active and self.storefront and (self.price is None or self.price<=0):
            raise ValidationError({'price':'Enter a positive selling price.'})
        if self.calculator_rate_id:
            if self.calculator_rate.category=='wallpaper' and (self.unit!='roll' or self.coverage not in (None,1)):
                raise ValidationError({'unit':'Wallpaper stock must be in rolls with one roll per unit.'})
            if self.unit != UNITS[self.calculator_rate.category] and not self.coverage:
                raise ValidationError({'unit':'Use '+UNITS[self.calculator_rate.category]+' for this calculator.'})
            if self.active and (self.price is None or self.price<=0):
                raise ValidationError({'price':'A published product needs a positive PKR price.'})
            # Unverified tiers are excluded by commerce.snapshot; standalone shop listings remain valid.

    name = models.CharField(max_length=180)
    sku = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=180, unique=True)
    category = models.ForeignKey('Category', null=True, blank=True, on_delete=models.PROTECT)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    stock = models.PositiveIntegerField(default=0)
    unit = models.CharField(max_length=32, default='piece')
    image = models.ForeignKey('MediaAsset', null=True, blank=True, on_delete=models.PROTECT)
    active = models.BooleanField(default=False)
    def __str__(self): return self.name
    @property
    def in_stock(self): return self.available

class StockMovement(models.Model):
    product = models.ForeignKey(Product,on_delete=models.PROTECT,related_name='movements')
    actor = models.ForeignKey(settings.AUTH_USER_MODEL,null=True,on_delete=models.SET_NULL)
    change = models.IntegerField()
    balance = models.PositiveIntegerField()
    reason = models.CharField(max_length=180)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['-pk']


class CalculatorRate(models.Model):
    category = models.CharField(max_length=24, choices=[(x,x) for x in ('wallpaper','flooring','wall-panel','blinds','curtains','ceiling','moulding')])
    tier = models.CharField(max_length=16, choices=[(x,x) for x in ('economy','standard','premium')])
    unit = models.CharField(max_length=24)
    minimum = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    maximum = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    installation_pct = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(0),MaxValueValidator(100)])
    wastage_pct = models.DecimalField(max_digits=5, decimal_places=2, default=10, validators=[MinValueValidator(0),MaxValueValidator(100)])
    verified = models.BooleanField(default=False)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['category','tier'], name='unique_calculator_tier')]
    def __str__(self): return f"{self.category} / {self.tier}"
    def clean(self):
        super().clean()
        if self.verified and self.category in UNITS:
            if self.unit != UNITS[self.category]:
                raise ValidationError({'unit':'Expected '+UNITS[self.category]})
            if self.category not in CUTTING and self.wastage_pct:
                raise ValidationError({'wastage_pct':'This calculator uses actual billable area. Set wastage to zero.'})
            if not self.minimum:
                raise ValidationError({'minimum':'Verified rates must be positive.'})
        if self.minimum is not None and self.maximum is not None and self.minimum > self.maximum: raise ValidationError({"maximum":"Must be at least the minimum."})

class AdSettings(models.Model):
    name = models.CharField(max_length=30, unique=True, default='default')
    enabled = models.BooleanField(default=False)
    strict_family_safe = models.BooleanField(default=True, help_text='Strict mode excludes programmatic networks; direct campaigns require review.')
    target_cpm = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)], help_text='Planning target only; not an AdSense auction floor.')
    blocked_categories = models.JSONField(default=list, blank=True, help_text='Desired policy; configure matching restrictions in each provider.')
    max_slots = models.PositiveSmallIntegerField(default=2, validators=[MaxValueValidator(4)])
    def __str__(self): return self.name
    def clean(self):
        super().clean()
        if self.name != 'default': raise ValidationError({"name":"Use the default singleton record."})

class AdNetwork(models.Model):
    provider = models.CharField(max_length=24, unique=True, choices=[('adsense','Google AdSense'),('infolinks','Infolinks'),('adsterra','Adsterra')])
    publisher_id = models.CharField(max_length=100, blank=True)
    site_id = models.CharField(max_length=60, blank=True)
    approval = models.CharField(max_length=16, choices=[('pending','Pending'),('approved','Approved'),('rejected','Rejected')], default='pending')
    enabled = models.BooleanField(default=False)
    blog = models.BooleanField(default=True)
    calculator = models.BooleanField(default=True)
    mobile = models.BooleanField(default=True)
    desktop = models.BooleanField(default=True)
    provider_safety_reviewed = models.BooleanField(default=False, help_text='Confirm provider-side restrictions and formats separately.')
    def __str__(self): return self.get_provider_display()
    def clean(self):
        super().clean()
        if self.enabled and (self.approval!='approved' or not self.publisher_id or not self.provider_safety_reviewed): raise ValidationError("Before enabling, verify approval, publisher ID and provider safety settings.")

class AgentProfile(models.Model):
    name = models.CharField(max_length=100, unique=True)
    role = models.CharField(max_length=24, choices=[(x,x) for x in ('research','writing','design','seo','publishing','social','revenue','support')])
    description = models.TextField(blank=True)
    adapter_key = models.SlugField(max_length=80, blank=True, help_text='Future registered adapter; no executable code or credentials.')
    enabled = models.BooleanField(default=False)
    daily_budget_usd = models.DecimalField(max_digits=9, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    def __str__(self): return self.name

class AgentJob(models.Model):
    agent = models.ForeignKey('AgentProfile', on_delete=models.PROTECT)
    brief = models.TextField()
    status = models.CharField(max_length=20, choices=[('draft','Draft'),('review','Awaiting review'),('approved','Approved brief'),('cancelled','Cancelled')], default='draft')
    output = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return f"{self.agent}: {self.pk or 'new'}"

class SocialDraft(models.Model):
    page = models.ForeignKey('Page', null=True, blank=True, on_delete=models.PROTECT)
    channel = models.CharField(max_length=24, choices=[(x,x) for x in ('facebook','instagram','pinterest','linkedin','tiktok','youtube','x')])
    caption = models.TextField()
    media = models.ForeignKey('MediaAsset', null=True, blank=True, on_delete=models.PROTECT)
    scheduled_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=16, choices=[('draft','Draft'),('review','Review'),('approved','Approved draft')], default='draft')
    def __str__(self): return f"{self.channel}: {self.caption[:50]}"

class DirectCampaign(models.Model):
    """Reviewed, text-only direct sponsorship; no third-party code."""
    advertiser = models.CharField(max_length=140)
    headline = models.CharField(max_length=140)
    description = models.CharField(max_length=300)
    destination = models.URLField(max_length=500)
    category = models.CharField(max_length=24, choices=[(x,x.replace("_"," ").title()) for x in ("home_improvement","furniture","lighting","interior_services","other")])
    status = models.CharField(max_length=16, choices=[("draft","Draft"),("approved","Approved"),("paused","Paused")], default="draft")
    family_safe_reviewed = models.BooleanField(default=False)
    rights_confirmed = models.BooleanField(default=False)
    enabled = models.BooleanField(default=False)
    blog = models.BooleanField(default=True)
    calculator = models.BooleanField(default=True)
    mobile = models.BooleanField(default=True)
    desktop = models.BooleanField(default=True)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    priority = models.PositiveSmallIntegerField(default=0, validators=[MaxValueValidator(100)], help_text="Manual placement priority, not an auction bid.")
    monthly_fee_pkr = models.DecimalField(max_digits=12, decimal_places=2, default=0, validators=[MinValueValidator(0)], help_text="Contracted monthly sponsorship amount, not measured earnings.")
    review_note = models.TextField(blank=True, help_text="Record creative, destination and advertiser review.")
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self): return f"{self.advertiser}: {self.headline}"
    def clean(self):
        from urllib.parse import urlsplit
        super().clean()
        u = urlsplit(self.destination)
        if u.scheme != "https" or not u.hostname or u.username or u.password:
            raise ValidationError({"destination":"Use an HTTPS advertiser URL without embedded credentials."})
        if self.starts_at and self.ends_at and self.ends_at <= self.starts_at:
            raise ValidationError({"ends_at":"End must be after start."})
        if self.enabled and (self.status != "approved" or not self.family_safe_reviewed or not self.rights_confirmed or not self.review_note.strip()):
            raise ValidationError("Approval, family-safe review, rights confirmation and a review note are required before enabling.")
        if self.enabled and (not (self.blog or self.calculator) or not (self.mobile or self.desktop)):
            raise ValidationError("Choose at least one eligible page type and device.")


class ContentBlock(models.Model):
    page = models.ForeignKey(Page, on_delete=models.CASCADE, related_name='blocks')
    position = models.PositiveIntegerField(default=0)
    kind = models.CharField(max_length=12, choices=[('text','Text section'),('heading','Heading'),('image','Image and caption'),('faq','FAQ'),('card','Collection card'),('link','Related link'),('table','Table (text)'),('separator','Separator'),('spacer','Spacer')], default='text')
    heading = models.CharField(max_length=220, blank=True)
    text = models.TextField(blank=True)
    image = models.ForeignKey(MediaAsset, null=True, blank=True, on_delete=models.PROTECT)
    target = models.ForeignKey(Page, null=True, blank=True, on_delete=models.PROTECT, related_name='linked_blocks')
    appearance = models.JSONField(default=dict, blank=True, editable=False)
    rich_text = models.TextField(blank=True, editable=False)
    class Meta:
        ordering = ['position','pk']
    def __str__(self): return self.heading or self.get_kind_display()
    def clean(self):
        super().clean()
        if self.kind in ('image','card') and not self.image_id:
            raise ValidationError({'image':'Choose an image for this block.'})
        if self.kind in ('heading','faq','card','link') and not self.heading.strip():
            raise ValidationError({'heading':'A heading is required.'})
        if self.kind in ('card','link') and not self.target_id:
            raise ValidationError({'target':'Choose an internal page.'})
        if self.kind == 'faq' and not self.text.strip():
            raise ValidationError({'text':'Enter an answer.'})
        if self.kind in ('text','table') and not (self.heading.strip() or self.text.strip()):
            raise ValidationError('Enter a heading or text.')

class PageRevision(models.Model):
    page = models.ForeignKey(Page, on_delete=models.PROTECT, related_name='revisions')
    content = models.JSONField()
    digest = models.CharField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    class Meta:
        ordering = ['-created_at','-pk']
    def __str__(self): return f'{self.page.slug} / revision {self.pk}'

class SiteImport(models.Model):
    """Remember completed imports even if an editor deletes every menu link."""
    key = models.CharField(max_length=40, primary_key=True)
    completed_at = models.DateTimeField(auto_now_add=True)


class SiteLayout(models.Model):
    """One shared design for all CMS documents."""
    header_logo = models.ForeignKey(MediaAsset, null=True, blank=True, on_delete=models.PROTECT, related_name='+')
    footer_logo = models.ForeignKey(MediaAsset, null=True, blank=True, on_delete=models.PROTECT, related_name='+')
    options = models.JSONField(default=dict, blank=True)
