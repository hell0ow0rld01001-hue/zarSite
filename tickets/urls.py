from django.urls import path

from .views import ticket_create_view, ticket_track_view

urlpatterns = [
    path("", ticket_create_view, name="ticket_create"),
    path("track/", ticket_track_view, name="ticket_track"),

]