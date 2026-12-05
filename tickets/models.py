
import secrets
from django.db import IntegrityError, models, transaction


class Ticket(models.Model):
    DEPARTMENT_CHOICES = [
        ("support", "پشتیبانی مشتریان و مصرف‌کنندگان"),
        ("sales", "فروش و امور نمایندگی‌ها"),
        ("export", "صادرات و بازرگانی بین‌الملل"),
        ("careers", "منابع انسانی و همکاری"),
        ("pr", "روابط عمومی و شکایات"),
    ]
    STATUS_CHOICES = [
        ("open", "ثبت‌شده (در انتظار بررسی)"),
        ("in_progress", "در حال پیگیری"),
        ("resolved", "پاسخ داده شده"),
    ]

    tracking_code = models.CharField(
    "کد پیگیری",
    max_length=36,
    unique=True,
    editable=False,
)
    full_name = models.CharField("نام و نام خانوادگی", max_length=150)
    phone_number = models.CharField("شماره تماس", max_length=20)
    email = models.EmailField("ایمیل (اختیاری)", blank=True)
    department = models.CharField("واحد مربوطه", max_length=20, choices=DEPARTMENT_CHOICES, default="support")
    subject = models.CharField("موضوع پیام", max_length=200)
    message = models.TextField("شرح درخواست")
    status = models.CharField("وضعیت", max_length=20, choices=STATUS_CHOICES, default="open")
    admin_reply = models.TextField("پاسخ کارشناس", blank=True)
    created_at = models.DateTimeField("تاریخ ثبت", auto_now_add=True)
    updated_at = models.DateTimeField("آخرین بروزرسانی", auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "تیکت پشتیبانی"
        verbose_name_plural = "تیکت‌های پشتیبانی"

    def save(self, *args, **kwargs):
        if self.tracking_code:
            return super().save(*args, **kwargs)

        for _ in range(10):
            self.tracking_code = f"ZAR-{secrets.token_hex(16).upper()}"
            try:
                with transaction.atomic():
                    return super().save(*args, **kwargs)
            except IntegrityError:
                self.tracking_code = ""
        raise RuntimeError("Failed to generate a unique tracking code.")

    def __str__(self):
        return f"{self.tracking_code} - {self.subject}"
