from django.db.models import Q
from django.views.generic import DetailView, ListView
from .models import Product, Subsidiary


class BrandListView(ListView):
    model = Subsidiary
    template_name = "catalog/brand_list.html"
    context_object_name = "subsidiaries"

    def get_queryset(self):
        qs = super().get_queryset()
        sector = self.request.GET.get("sector", "").strip()
        if sector:
            qs = qs.filter(sector=sector)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["sectors"] = Subsidiary.SECTOR_CHOICES
        context["active_sector"] = self.request.GET.get("sector", "").strip()
        return context


class BrandDetailView(DetailView):
    model = Subsidiary
    template_name = "catalog/brand_detail.html"
    context_object_name = "subsidiary"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["products"] = self.object.products.all()
        context["other_subsidiaries"] = Subsidiary.objects.exclude(pk=self.object.pk)[:6]
        return context


class ProductListView(ListView):
    model = Product
    template_name = "catalog/product_list.html"
    context_object_name = "products"
    paginate_by = 12

    def get_queryset(self):
        qs = super().get_queryset().select_related("subsidiary")
        brand_slug = self.request.GET.get("brand", "").strip()
        query = self.request.GET.get("q", "").strip()
        if brand_slug:
            qs = qs.filter(subsidiary__slug=brand_slug)
        if query:
            qs = qs.filter(
                Q(name__icontains=query)
                | Q(category__icontains=query)
                | Q(short_description__icontains=query)
                | Q(subsidiary__name__icontains=query)
            )
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["subsidiaries"] = Subsidiary.objects.all()
        context["active_brand"] = self.request.GET.get("brand", "").strip()
        context["search_query"] = self.request.GET.get("q", "").strip()
        return context


class ProductDetailView(DetailView):
    model = Product
    template_name = "catalog/product_detail.html"
    context_object_name = "product"

    def get_queryset(self):
        return super().get_queryset().select_related("subsidiary")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["related_products"] = (
            Product.objects.select_related("subsidiary")
            .filter(subsidiary=self.object.subsidiary)
            .exclude(pk=self.object.pk)[:4]
        )
        return context
