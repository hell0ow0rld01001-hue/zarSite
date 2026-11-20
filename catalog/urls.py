from django.urls import path
from .views import BrandDetailView, BrandListView, ProductDetailView, ProductListView

urlpatterns = [
    path("", BrandListView.as_view(), name="brand_list"),
    path("products/", ProductListView.as_view(), name="product_list"),
    path("products/<str:slug>/", ProductDetailView.as_view(), name="product_detail"),
    path("<str:slug>/", BrandDetailView.as_view(), name="brand_detail"),
]