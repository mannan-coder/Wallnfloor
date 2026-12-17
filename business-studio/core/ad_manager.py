"""Fail-closed advertisement planning, no external requests or ad execution."""
import re
from django.contrib import messages
from django.contrib.admin.models import LogEntry, CHANGE
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.shortcuts import redirect
from django.template.response import TemplateResponse
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from .models import AdSettings, AdNetwork, DirectCampaign

PAGES=("blog","calculator")
DEVICES=("mobile","desktop")
SAFE_CATEGORIES=("home_improvement","furniture","lighting","interior_services","other")

def evaluate_plan(page,device,now=None):
    settings=AdSettings.objects.filter(name="default").first()
    valid=page in PAGES and device in DEVICES
    enabled=bool(settings and settings.enabled and valid and 0 < settings.max_slots <= 4)
    network_eligible=bool(enabled and not settings.strict_family_safe)
    networks=[]
    campaigns=[]
    if network_eligible:
        networks=[n for n in AdNetwork.objects.filter(enabled=True,approval="approved",provider_safety_reviewed=True).order_by("provider")
                  if getattr(n,page) and getattr(n,device) and n.publisher_id]
    if enabled:
        now=now or timezone.now()
        candidates=DirectCampaign.objects.filter(enabled=True,status="approved",family_safe_reviewed=True,rights_confirmed=True,starts_at__lte=now,ends_at__gt=now,category__in=SAFE_CATEGORIES).filter(**{page:True,device:True}).order_by("-priority","-monthly_fee_pkr","pk")
        for campaign in candidates:
            try:
                campaign.full_clean()
            except ValidationError:
                continue
            campaigns.append(campaign)
            if len(campaigns)>=settings.max_slots: break
    return {"settings":settings,"enabled":enabled,"network_eligible":network_eligible,"networks":networks,"campaigns":campaigns,"max_slots":settings.max_slots if enabled else 0,"valid":valid}

def provider_snippet(network):
    if network.provider=="infolinks" and re.fullmatch(r"[0-9]{1,15}",network.publisher_id or "") and re.fullmatch(r"[0-9]{1,10}",network.site_id or ""):
        return ('<script>var infolinks_pid = '+network.publisher_id+'; var infolinks_wsid = '+network.site_id+';</script>\n'
                '<script src="https://resources.infolinks.com/js/infolinks_main.js"></script>')
    if network.provider=="adsense" and re.fullmatch(r"ca-pub-[0-9]{16}",network.publisher_id or ""):
        return '<meta name="google-adsense-account" content="'+network.publisher_id+'">'
    return ""

@require_http_methods(["GET","POST"])
def _manager(request,admin_site):
    if not all(request.user.has_perm(p) for p in ("core.view_adsettings","core.view_adnetwork","core.view_directcampaign")):
        raise PermissionDenied
    if request.method=="POST":
        if request.POST.get("action")!="stop" or not request.user.has_perm("core.change_adsettings"):
            raise PermissionDenied
        with transaction.atomic():
            settings,_=AdSettings.objects.select_for_update().get_or_create(name="default")
            settings.enabled=False
            settings.save(update_fields=["enabled"])
            LogEntry.objects.create(user=request.user,content_type=ContentType.objects.get_for_model(settings),object_id=str(settings.pk),object_repr=str(settings),action_flag=CHANGE,change_message="Emergency stop: advertising plan disabled.")
        messages.success(request,"Emergency stop saved. All planned placements are now disabled. Live delivery is not connected.")
        return redirect("studio:monetization")
    page=request.GET.get("page","blog")
    device=request.GET.get("device","desktop")
    plan=evaluate_plan(page,device)
    providers=[{"network":n,"snippet":provider_snippet(n)} for n in AdNetwork.objects.order_by("provider")]
    context={**admin_site.each_context(request),"title":"Advertisement Manager","plan":plan,"page":page,"device":device,"providers":providers,
             "can_stop":request.user.has_perm("core.change_adsettings"),
             "can_add_campaign":request.user.has_perm("core.add_directcampaign"),
             "can_edit_settings":request.user.has_perm("core.change_adsettings"),
             "can_add_settings":request.user.has_perm("core.add_adsettings")}
    return TemplateResponse(request,"studio/monetization.html",context)

def manager_view(admin_site,request):
    return _manager(request,admin_site)
