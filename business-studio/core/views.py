from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.views.decorators.cache import never_cache
from .models import AdSettings, AdNetwork

@require_GET
def health(request):
    return JsonResponse({"status":"ok","component":"business-studio"})

@require_GET
@never_cache
def ad_config(request):
    # Planning endpoint only. No script URLs, automatic activation or account claims.
    settings = AdSettings.objects.filter(name="default").first()
    page = request.GET.get("page","")
    device = request.GET.get("device","")
    eligible = bool(settings and settings.enabled and not settings.strict_family_safe and page in {"blog","calculator"} and device in {"mobile","desktop"})
    networks = []
    if eligible:
        for n in AdNetwork.objects.filter(enabled=True, approval="approved", provider_safety_reviewed=True):
            if getattr(n,page) and getattr(n,device) and n.publisher_id:
                networks.append({"provider":n.provider})
    return JsonResponse({"integration_active":False,"configured":eligible,"eligible_networks":networks,"max_slots":settings.max_slots if eligible else 0,"requires_consent":True,"note":"Configuration preview only; no advertising scripts are served."})
