from django.urls import path
from . import views

app_name = "tickets"

urlpatterns = [
    path("", views.TicketListView.as_view(), name="ticket_list"),
    path("create/", views.TicketCreateView.as_view(), name="ticket_create"),
    path("<int:pk>/", views.TicketDetailView.as_view(), name="ticket_detail"),
    path("<int:pk>/edit/", views.TicketUpdateView.as_view(), name="ticket_update"),
    path("<int:pk>/delete/", views.TicketDeleteView.as_view(), name="ticket_delete"),
    path("<int:pk>/reply/", views.TicketReplyCreateView.as_view(), name="reply_create"),
    path("replies/<int:pk>/edit/", views.TicketReplyUpdateView.as_view(), name="reply_update"),
    path("replies/<int:pk>/delete/", views.TicketReplyDeleteView.as_view(), name="reply_delete"),
]