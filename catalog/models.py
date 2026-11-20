from django.db import models
from django.urls import reverse
from django.core.exceptions import ValidationError
from django.db.models import Q


class Subsidiary(models.Model):
    SECTOR_CHOICES = [
        ("food", "صنایع غذایی"),
        ("refinery", "پالایش غلات و مواد اولیه"),
        ("logistics", "پخش و لجستیک"),
        ("infrastructure", "زیرساخت و توسعه"),
    ]

    name = models.CharField("نام شرکت / برند", max_length=120)
    slug = models.SlugField("شناسه یکتا", max_length=120, unique=True, allow_unicode=True)
    short_summary = models.CharField("خلاصه معرفی", max_length=240)
    description = models.TextField("توضیحات کامل")
    sector = models.CharField("حوزه فعالیت", max_length=30, choices=SECTOR_CHOICES, default="food")
    founded_year = models.CharField("سال تاسیس", max_length=20, blank=True)
    website_url = models.URLField("وب‌سایت اختصاصی", blank=True)
    logo = models.ImageField("لوگو", upload_to="brands/logos/", blank=True, null=True)
    banner_image = models.ImageField("تصویر کاور", upload_to="brands/banners/", blank=True, null=True)
    placeholder_key = models.CharField(
        "کلید تصویر جایگزین",
        max_length=50,
        default="brand-default",
        help_text="نام فایل جایگزین در assets/img/placeholders/",
    )
    display_order = models.PositiveIntegerField("ترتیب نمایش", default=0)
    is_featured = models.BooleanField("نمایش در صفحه اصلی", default=True)

    class Meta:
        ordering = ["display_order", "name"]
        verbose_name = "شرکت زیرمجموعه"
        verbose_name_plural = "شرکت‌های زیرمجموعه"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("brand_detail", kwargs={"slug": self.slug})

    def clean(self):
        if self.slug == "products":
            raise ValidationError({"slug": "شناسه 'products' رزرو شده است."})

class Product(models.Model):
    HERO_SLOT_CHOICES = [
        ("", "نمایش عادی (خارج از صحنه اصلی)"),
        ("cabinet_oil", "کابینت بالا - روغن (زر اویل)"),
        ("cabinet_pasta", "کابینت بالا - ماکارونی (زرماکارون)"),
        ("sack_flour", "کیسه ۱ - آرد سفید (آرد زر)"),
        ("sack_grains", "کیسه ۲ - غلات پالایش‌شده (زرفروکتوز)"),
        ("sack_wheat", "کیسه ۳ - گندم و سمولینا"),
    ]

    subsidiary = models.ForeignKey(
        Subsidiary,
        on_delete=models.CASCADE,
        related_name="products",
        verbose_name="شرکت تولیدکننده",
    )
    name = models.CharField("نام محصول", max_length=150)
    slug = models.SlugField("شناسه یکتا", max_length=150, unique=True, allow_unicode=True)
    category = models.CharField("دسته‌بندی", max_length=80)
    short_description = models.CharField("معرفی کوتاه", max_length=240)
    description = models.TextField("مشخصات و توضیحات", blank=True)
    image = models.ImageField("تصویر محصول", upload_to="products/", blank=True, null=True)
    placeholder_key = models.CharField("کلید تصویر جایگزین", max_length=50, default="product-default")
    hero_slot = models.CharField(
        "جایگاه در صحنه صفحه اصلی",
        max_length=30,
        choices=HERO_SLOT_CHOICES,
        blank=True,
        default="",
    )
    is_featured = models.BooleanField("محصول منتخب", default=False)
    display_order = models.PositiveIntegerField("ترتیب نمایش", default=0)

    class Meta:
        ordering = ["display_order", "name"]
        verbose_name = "محصول"
        verbose_name_plural = "محصولات"
        constraints = [
            models.UniqueConstraint(
                fields=["hero_slot"],
                condition=~Q(hero_slot=""),
                name="unique_non_empty_hero_slot",
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.subsidiary.name})"

    def get_absolute_url(self):
        return reverse("product_detail", kwargs={"slug": self.slug})