from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponseRedirect
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    FormView,
    ListView,
    UpdateView,
)
from django.views.generic.detail import SingleObjectMixin

from .forms import TicketCreateForm, TicketReplyForm, TicketUpdateForm
from .models import Ticket, TicketReply


class TicketListView(ListView):
    model = Ticket
    template_name = "tickets/ticket_list.html"
    context_object_name = "tickets"
    paginate_by = 15

    def get_queryset(self):
        queryset = Ticket.objects.select_related("created_by").all()

        search_query = self.request.GET.get("q", "").strip()
        status_filter = self.request.GET.get("status", "").strip()
        priority_filter = self.request.GET.get("priority", "").strip()

        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query)
                | Q(description__icontains=search_query)
                | Q(category__icontains=search_query)
                | Q(contact_name__icontains=search_query)
            )

        valid_statuses = {choice[0] for choice in Ticket.Status.choices}
        if status_filter in valid_statuses:
            queryset = queryset.filter(status=status_filter)

        valid_priorities = {choice[0] for choice in Ticket.Priority.choices}
        if priority_filter in valid_priorities:
            queryset = queryset.filter(priority=priority_filter)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["status_choices"] = Ticket.Status.choices
        context["priority_choices"] = Ticket.Priority.choices
        context["current_q"] = self.request.GET.get("q", "")
        context["current_status"] = self.request.GET.get("status", "")
        context["current_priority"] = self.request.GET.get("priority", "")
        return context


class TicketDetailView(DetailView):
    model = Ticket
    template_name = "tickets/ticket_detail.html"
    context_object_name = "ticket"

    def get_queryset(self):
        return Ticket.objects.select_related("created_by").prefetch_related(
            "replies__author"
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["replies"] = self.object.replies.select_related("author").all()
        context["reply_form"] = TicketReplyForm(user=self.request.user)
        return context


class TicketCreateView(CreateView):
    model = Ticket
    form_class = TicketCreateForm
    template_name = "tickets/ticket_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        if self.request.user.is_authenticated:
            form.instance.created_by = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, "Ticket created successfully.")
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Create New Ticket"
        context["submit_label"] = "Submit Ticket"
        return context


class TicketUpdateView(UpdateView):
    model = Ticket
    form_class = TicketUpdateForm
    template_name = "tickets/ticket_form.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Ticket updated successfully.")
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = f"Edit Ticket #{self.object.pk}"
        context["submit_label"] = "Save Changes"
        return context


class TicketDeleteView(DeleteView):
    model = Ticket
    template_name = "tickets/ticket_confirm_delete.html"
    context_object_name = "ticket"
    success_url = reverse_lazy("tickets:ticket_list")

    def form_valid(self, form):
        messages.success(self.request, f"Ticket #{self.object.pk} has been deleted.")
        return super().form_valid(form)


class TicketReplyCreateView(SingleObjectMixin, FormView):
    model = Ticket
    form_class = TicketReplyForm
    template_name = "tickets/ticket_detail.html"

    def dispatch(self, request, *args, **kwargs):
        self.object = self.get_object()
        return super().dispatch(request, *args, **kwargs)

    def get(self, request, *args, **kwargs):
        return HttpResponseRedirect(self.object.get_absolute_url())

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        reply = form.save(commit=False)
        reply.ticket = self.object
        if self.request.user.is_authenticated:
            reply.author = self.request.user
        reply.save()
        messages.success(self.request, "Your reply has been posted.")
        return HttpResponseRedirect(self.get_success_url())

    def form_invalid(self, form):
        context = {
            "ticket": self.object,
            "object": self.object,
            "replies": self.object.replies.select_related("author").all(),
            "reply_form": form,
        }
        return self.render_to_response(context)

    def get_success_url(self):
        return self.object.get_absolute_url()


class TicketReplyUpdateView(UpdateView):
    model = TicketReply
    form_class = TicketReplyForm
    template_name = "tickets/reply_form.html"
    context_object_name = "reply"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Reply updated successfully.")
        return response

    def get_success_url(self):
        return self.object.ticket.get_absolute_url()


class TicketReplyDeleteView(DeleteView):
    model = TicketReply
    template_name = "tickets/reply_confirm_delete.html"
    context_object_name = "reply"

    def form_valid(self, form):
        ticket_url = self.object.ticket.get_absolute_url()
        self.object.delete()
        messages.success(self.request, "Reply deleted successfully.")
        return HttpResponseRedirect(ticket_url)