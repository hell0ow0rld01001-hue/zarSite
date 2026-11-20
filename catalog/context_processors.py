from django.core.cache import cache
from .models import Subsidiary


def global_navigation(request):
    subsidiaries = cache.get("nav_subsidiaries")
    if subsidiaries is None:
        subsidiaries = list(Subsidiary.objects.values("name", "slug", "sector")[:10])
        cache.set("nav_subsidiaries", subsidiaries, timeout=300)
    return {"nav_subsidiaries": subsidiaries}