
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path


from .views import about_view, chat_api, chat_clear_api, chat_history_api, index_view

urlpatterns = [
    path("", index_view, name="index"),
    path("about/", about_view, name="about"),
    path("admin/", admin.site.urls),
    path("brands/", include("catalog.urls")),
    path("articles/", include("articles.urls")),
    path("events/", include("events.urls")),
    path("tickets/", include("tickets.urls")),

    path(
        "accounts/login/",
        auth_views.LoginView.as_view(template_name="registration/login.html"),
        name="login",
    ),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("api/chat/", chat_api, name="chat_api"),
    path("api/chat/history/", chat_history_api, name="chat_history_api"),
    path("api/chat/clear/", chat_clear_api, name="chat_clear_api"),

]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)