from django import forms

from .models import Ticket
from zarsite.utils import normalize_phone


class TicketForm(forms.ModelForm):
    phone_number = forms.CharField(
        max_length=32,
        label="شماره تماس",
        widget=forms.TextInput(attrs={"placeholder": "مثلاً 09123456789", "dir": "ltr"}),
    )
    class Meta:
        model = Ticket
        fields = ("full_name", "phone_number", "email", "department", "subject", "message")
        widgets = {
            "full_name": forms.TextInput(attrs={"placeholder": "نام و نام خانوادگی"}),
            "email": forms.EmailInput(attrs={"placeholder": "example@domain.com", "dir": "ltr"}),
            "subject": forms.TextInput(attrs={"placeholder": "موضوع پیام یا درخواست شما"}),
            "message": forms.Textarea(attrs={"rows": 5, "placeholder": "جزئیات درخواست یا پرسش خود را بنویسید..."}),
        }

    def clean_phone_number(self):
        return normalize_phone(self.cleaned_data["phone_number"])

