from django.db import models
from django.urls import reverse
from django.utils import timezone


class Event(models.Model):

    title = models.CharField("عنوان رویداد", max_length=200)
    description = models.TextField("شرح رویداد", blank=True)
    event_date = models.DateTimeField("تاریخ برگزاری", blank=True, null=True)
    location = models.CharField("محل برگزاری", max_length=200, blank=True)
    cover_image = models.ImageField("تصویر رویداد", upload_to="events/", blank=True, null=True)
    is_active = models.BooleanField("پذیرش ثبت‌نام فعال", default=True)
    created_at = models.DateTimeField("تاریخ ایجاد", auto_now_add=True)

    @property
    def is_registration_open(self) -> bool:
        if not self.is_active:
            return False
        if self.event_date is not None and self.event_date < timezone.now():
            return False
        return True
    
    class Meta:
        ordering = ["-event_date", "-created_at"]
        verbose_name = "رویداد"
        verbose_name_plural = "رویدادها"


    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("event_detail", kwargs={"pk": self.pk})


class EventParticipant(models.Model):

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="participants", verbose_name="رویداد")
    full_name = models.CharField("نام و نام خانوادگی", max_length=150)
    phone_number = models.CharField("شماره تماس", max_length=20)
    registered_at = models.DateTimeField("زمان ثبت‌نام", auto_now_add=True)

    class Meta:
        ordering = ["-registered_at"]
        verbose_name = "شرکت‌کننده"
        verbose_name_plural = "شرکت‌کنندگان"
        constraints = [
            models.UniqueConstraint(
                fields=["event", "phone_number"],
                name="unique_event_participant_phone",
            )
        ]


    def __str__(self):
        return f"{self.full_name} ({self.phone_number})"