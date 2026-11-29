from django.contrib import admin
from .models import Ticket, TicketReply


class TicketReplyInline(admin.TabularInline):
    model = TicketReply
    extra = 0
    readonly_fields = ("created_at", "updated_at")


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "status", "priority", "submitter_display", "created_at", "updated_at")
    list_filter = ("status", "priority", "created_at")
    search_fields = ("title", "description", "category", "contact_name", "contact_email")
    readonly_fields = ("created_at", "updated_at")
    inlines = [TicketReplyInline]


@admin.register(TicketReply)
class TicketReplyAdmin(admin.ModelAdmin):
    list_display = ("id", "ticket", "author_display", "created_at", "updated_at")
    list_filter = ("created_at",)
    search_fields = ("body", "author_name")
    readonly_fields = ("created_at", "updated_at")