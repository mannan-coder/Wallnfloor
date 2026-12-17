from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.views.decorators.cache import never_cache
from .ad_manager import evaluate_plan

@require_GET
def health(request):
    return JsonResponse({"status":"ok","component":"business-studio"})

@require_GET
@never_cache
def ad_config(request):
    # Public response never exposes credentials, sponsor details or executable scripts.
    plan = evaluate_plan(request.GET.get("page",""),request.GET.get("device",""))
    return JsonResponse({"integration_active":False,"configured":plan["network_eligible"],"eligible_networks":[{"provider":n.provider} for n in plan["networks"]],"max_slots":plan["max_slots"] if plan["network_eligible"] else 0,"requires_consent":True,"note":"Configuration preview only; no advertising scripts are served."})
