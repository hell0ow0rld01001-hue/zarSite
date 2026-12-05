# articles/urls.py
from django.urls import path

from .views import EventListView, event_detail_view

urlpatterns = [
    path("", EventListView.as_view(), name="event_list"),
    path("<int:pk>/", event_detail_view, name="event_detail"),
]

