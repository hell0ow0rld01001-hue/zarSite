from django.views.generic import TemplateView , DetailView ,CreateView
from .models import Event
from .forms import ParticipantsForm
from environs import Env
import qrcode
import io
import base64
env = Env()
env.read_env()

class EventsView(TemplateView):
    template_name = "events.html"

class EventsDetailView(DetailView):
    model = Event
    template_name = "events_detail.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["img"] = self.qrcodeMaker()

        if "form" not in context:
            context["form"] = ParticipantsForm()

        context["participants"] = self.object.participants.all()

        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()

        form = ParticipantsForm(request.POST)

        if form.is_valid():
            participant = form.save(commit=False)
            participant.event = self.object
            participant.save()

            from django.shortcuts import redirect
            return redirect(self.request.path)

        context = self.get_context_data(form=form)

        return self.render_to_response(context)

    def qrcodeMaker(self):
        event = self.object

        url = self.request.build_absolute_uri(
            self.request.path
        )

        qr = qrcode.QRCode()
        qr.add_data(url)
        qr.make(fit=True)

        img = qr.make_image()

        buffer = io.BytesIO()
        img.save(buffer, format="PNG")

        return base64.b64encode(
            buffer.getvalue()
        ).decode("utf-8")

class EventsCreateView(CreateView):
    model=Event
    template_name ="events_create.html"
    fields = ["description","title"]