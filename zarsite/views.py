import json
import logging
from django.core.cache import cache
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST
from articles.models import Articles
from catalog.models import Product, Subsidiary
from events.models import Event
from .gemini_service import GeminiChatError, ask_zar_bot

logger = logging.getLogger(__name__)
MAX_CHAT_MESSAGE_LEN = 1000
CHAT_RATE_LIMIT = 20  # requests per minute per client


def _is_rate_limited(request, scope: str, limit: int, window_seconds: int = 60) -> bool:
    ip = request.META.get("REMOTE_ADDR", "unknown")
    key = f"rl:{scope}:{ip}"
    if cache.add(key, 1, timeout=window_seconds):
        return False
    try:
        return cache.incr(key) > limit
    except ValueError:
        cache.set(key, 1, timeout=window_seconds)
        return False


def index_view(request):
    subsidiaries = Subsidiary.objects.filter(is_featured=True)[:8]
    upcoming_events = (
        Event.objects
        .filter(is_active=True)
        .filter(Q(event_date__isnull=True) | Q(event_date__gte=timezone.now()))
        .order_by("event_date", "-created_at")[:3]
    )
    hero_products = {
        p.hero_slot: p
        for p in Product.objects.select_related("subsidiary").exclude(hero_slot="")
    }
    featured_products = Product.objects.select_related("subsidiary").filter(is_featured=True)[:8]
    latest_articles = Articles.objects.all()[:6]
    upcoming_events = (
        Event.objects
        .filter(
            is_active=True,
            event_date__gte=timezone.now(),
        )
        .order_by("event_date", "-created_at")[:3]
    )
    return render(
        request,
        "index.html",
        {
            "subsidiaries": subsidiaries,
            "hero_products": hero_products,
            "featured_products": featured_products,
            "latest_articles": latest_articles,
            "upcoming_events": upcoming_events,
        },
    )


def about_view(request):
    subsidiaries = Subsidiary.objects.all()
    return render(request, "about.html", {"subsidiaries": subsidiaries})


@require_GET
def chat_history_api(request):
    return JsonResponse({"history": request.session.get("chat_history", [])})


@require_POST
def chat_clear_api(request):
    request.session["chat_history"] = []
    return JsonResponse({"status": "cleared"})


@require_POST
def chat_api(request):
    if _is_rate_limited(request, "chat", CHAT_RATE_LIMIT):
        return JsonResponse(
            {"error": "تعداد پیام‌های شما بیش از حد مجاز است. لطفاً کمی صبر کنید."},
            status=429,
        )

    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "فرمت درخواست نامعتبر است"}, status=400)

    if not isinstance(data, dict) or not isinstance(data.get("message"), str):
        return JsonResponse({"error": "فیلد پیام نامعتبر است"}, status=400)

    user_message = data["message"].strip()
    if not user_message:
        return JsonResponse({"error": "پیام نمی‌تواند خالی باشد"}, status=400)
    if len(user_message) > MAX_CHAT_MESSAGE_LEN:
        return JsonResponse(
            {"error": f"طول پیام نمی‌تواند بیش از {MAX_CHAT_MESSAGE_LEN} کاراکتر باشد"},
            status=400,
        )

    history = request.session.get("chat_history", [])
    try:
        bot_reply = ask_zar_bot(user_message, history=history)
        history.append({"role": "user", "text": user_message})
        history.append({"role": "model", "text": bot_reply})
        request.session["chat_history"] = history[-10:]
        return JsonResponse({"reply": bot_reply})
    except GeminiChatError as e:
        return JsonResponse({"error": e.user_message}, status=e.status_code)
    except Exception:
        logger.exception("Unexpected error in chat_api")
        return JsonResponse(
            {"error": "خطای داخلی سرور رخ داد. لطفاً دوباره تلاش کنید"},
            status=500,
        )