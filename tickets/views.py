from django.contrib import messages

from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from zarsite.utils import normalize_phone
from zarsite.views import _is_rate_limited
from .forms import TicketForm
from .models import Ticket


def ticket_create_view(request):
    if request.method == "POST":
        form = TicketForm(request.POST)
        if form.is_valid():
            ticket = form.save()
            request.session["last_ticket_code"] = ticket.tracking_code
            messages.success(
                request,
                f"درخواست شما با موفقیت ثبت شد. کد پیگیری شما: {ticket.tracking_code}",
            )
            return redirect("ticket_create")
    else:
        form = TicketForm()

    submitted_code = request.session.pop("last_ticket_code", "")
    return render(
        request,
        "tickets/ticket_create.html",
        {"form": form, "submitted_code": submitted_code},
    )


def ticket_track_view(request):
    ticket = None
    searched = False
    code = ""
    phone = ""

    if request.method == "POST":
        if _is_rate_limited(request, "ticket_track", limit=10, window_seconds=60):
            messages.error(request, "تعداد تلاش‌های شما بیش از حد مجاز است. لطفاً کمی بعد تلاش کنید.")
            return redirect("ticket_track")

        code = request.POST.get("code", "").strip().upper()
        raw_phone = request.POST.get("phone", "").strip()
        if code and raw_phone:
            searched = True
            try:
                phone = normalize_phone(raw_phone)
                ticket = Ticket.objects.filter(tracking_code=code, phone_number=phone).first()
            except ValidationError:
                phone = raw_phone

    return render(
        request,
        "tickets/ticket_track.html",
        {"ticket": ticket, "searched": searched, "code": code, "phone": phone},
    )

