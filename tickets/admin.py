from django.contrib import admin

from .models import Ticket


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("tracking_code", "subject", "department", "full_name", "phone_number", "status", "created_at")
    list_filter = ("status", "department")
    search_fields = ("tracking_code", "full_name", "phone_number", "subject")
    readonly_fields = ("tracking_code", "created_at", "updated_at")

