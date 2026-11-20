from django.contrib import admin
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


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "subsidiary", "category", "hero_slot", "is_featured", "display_order")
    list_filter = ("subsidiary", "is_featured", "hero_slot")
    search_fields = ("name", "category", "short_description")
    prepopulated_fields = {"slug": ("name",)}
