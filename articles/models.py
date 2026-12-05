from django.db import models
from django.urls import reverse


class Articles(models.Model):
    CATEGORY_CHOICES = [
        ("news", "اخبار گروه زر"),
        ("industry", "مقالات تخصصی و پژوهش"),
        ("csr", "مسئولیت اجتماعی"),
        ("culinary", "آشپزی و تغذیه سالم"),
    ]

    title = models.CharField("عنوان", max_length=200)
    summary = models.CharField("خلاصه کوتاه", max_length=280, blank=True)
    body = models.TextField("متن کامل")
    category = models.CharField("دسته‌بندی", max_length=30, choices=CATEGORY_CHOICES, default="news")
    cover_image = models.ImageField("تصویر شاخص", upload_to="articles/", blank=True, null=True)
    date = models.DateTimeField("تاریخ انتشار", auto_now_add=True)
    author = models.CharField("نویسنده", max_length=100)

    class Meta:
        ordering = ["-date"]
        verbose_name = "خبر / مقاله"
        verbose_name_plural = "اخبار و مقالات"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("article_detail", kwargs={"pk": self.pk})


class Comment(models.Model):
    article = models.ForeignKey(Articles, on_delete=models.CASCADE, verbose_name="مقاله")
    comment = models.CharField("متن دیدگاه", max_length=280)
    author = models.CharField("نام شما", max_length=100)
    created_at = models.DateTimeField("تاریخ ثبت", auto_now_add=True, null=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "دیدگاه"
        verbose_name_plural = "دیدگاه‌ها"

    def __str__(self):
        return self.comment

    def get_absolute_url(self):
        return reverse("article_list")