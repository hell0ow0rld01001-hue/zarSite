# articles/urls.py
from django.urls import path
from .views import *

urlpatterns = [
    path("",EventsView.as_view(),name="events"),
    path("new/",EventsCreateView.as_view(),name="event_create"),
    path("<int:pk>/",EventsDetailView.as_view(),name="event_detail"),
]
