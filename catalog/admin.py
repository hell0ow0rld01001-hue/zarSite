from django.contrib import admin
from django.core.cache import cache
from .models import Product, Subsidiary


class ProductInline(admin.TabularInline):
    model = Product
    extra = 0
    fields = ("name", "slug", "category", "hero_slot", "is_featured", "display_order")


@admin.register(Subsidiary)
class SubsidiaryAdmin(admin.ModelAdmin):
    list_display = ("name", "sector", "is_featured", "display_order")
    list_filter = ("sector", "is_featured")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ProductInline]

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        cache.delete("nav_subsidiaries")

    def delete_model(self, request, obj):
        super().delete_model(request, obj)
        cache.delete("nav_subsidiaries")

    def delete_queryset(self, request, queryset):
        super().delete_queryset(request, queryset)
        cache.delete("nav_subsidiaries")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "subsidiary", "category", "hero_slot", "is_featured", "display_order")
    list_filter = ("subsidiary", "is_featured", "hero_slot")
    search_fields = ("name", "category", "short_description")
    prepopulated_fields = {"slug": ("name",)}
