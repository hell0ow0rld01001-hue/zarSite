from django.views.generic import TemplateView , DetailView ,CreateView
from .models import Event
from .forms import ParticipantsForm
from environs import Env
import qrcode
import qrcode.image.svg
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import ListView
from django import forms
from django.db import IntegrityError, transaction
from django.utils import timezone
from zarsite.utils import normalize_phone
from .models import Event, EventParticipant
from zarsite.views import _is_rate_limited


def generate_qr_svg_base64(url: str) -> str:
    factory = qrcode.image.svg.SvgPathImage
    img = qrcode.make(url, image_factory=factory, box_size=10, border=2)
    buffer = io.BytesIO()
    img.save(buffer)
    svg_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
    return f"data:image/svg+xml;base64,{svg_base64}"


class EventListView(ListView):
    model = Event
    template_name = "event_list.html"
    context_object_name = "events"


class EventRegistrationForm(forms.ModelForm):
    phone_number = forms.CharField(max_length=32, label="شماره تماس")

    class Meta:
        model = EventParticipant
        fields = ("full_name", "phone_number")

    def clean_phone_number(self):
        return normalize_phone(self.cleaned_data["phone_number"])


def event_detail_view(request, pk):
    event = get_object_or_404(Event, pk=pk)
    is_closed = not event.is_registration_open

    if request.method == "POST":
        if is_closed:
            messages.error(request, "مهلت ثبت‌نام در این رویداد به پایان رسیده است.")
            return redirect("event_detail", pk=event.pk)

        if _is_rate_limited(request, "event_register", limit=10, window_seconds=60):
            messages.error(request, "تعداد تلاش‌های شما بیش از حد مجاز است. لطفاً کمی بعد تلاش کنید.")
            return redirect("event_detail", pk=event.pk)

        form = EventRegistrationForm(request.POST)
        if form.is_valid():
            participant = form.save(commit=False)
            participant.event = event
            try:
                with transaction.atomic():
                    participant.save()
                messages.success(request, "اطلاعات شما با موفقیت در رویداد ثبت شد.")
            except IntegrityError:
                messages.info(request, "این شماره تماس پیش‌تر برای این رویداد ثبت شده است.")
            return redirect("event_detail", pk=event.pk)

        messages.error(request, "لطفاً نام و شماره تماس معتبر وارد کنید.")
    else:
        form = EventRegistrationForm()

    canonical_url = request.build_absolute_uri(event.get_absolute_url())
    qr_data_uri = generate_qr_svg_base64(canonical_url)

    return render(
        request,
        "event_detail.html",
        {
            "event": event,
            "form": form,
            "is_closed": is_closed,
            "qr_data_uri": qr_data_uri,
            "current_url": canonical_url,
            "participant_count": event.participants.count(),
        },
    )

