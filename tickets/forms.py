from django import forms
from .models import Ticket, TicketReply


class TicketCreateForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = [
            "title",
            "description",
            "priority",
            "category",
            "contact_name",
            "contact_email",
        ]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Short summary of the issue"}),
            "description": forms.Textarea(
                attrs={"rows": 5, "placeholder": "Describe your issue or request in detail..."}
            ),
            "category": forms.TextInput(attrs={"placeholder": "Optional (e.g., Technical, Billing)"}),
            "contact_name": forms.TextInput(attrs={"placeholder": "Your name (optional for guests)"}),
            "contact_email": forms.EmailInput(attrs={"placeholder": "you@example.com (optional)"}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None and user.is_authenticated:
            self.fields.pop("contact_name", None)
            self.fields.pop("contact_email", None)

    def clean_title(self):
        title = self.cleaned_data.get("title", "")
        if not title.strip():
            raise forms.ValidationError("Title cannot be empty or contain only whitespace.")
        return title.strip()

    def clean_description(self):
        description = self.cleaned_data.get("description", "")
        if not description.strip():
            raise forms.ValidationError("Description cannot be empty or contain only whitespace.")
        return description.strip()


class TicketUpdateForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ["title", "description", "status", "priority", "category"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
        }

    def clean_title(self):
        title = self.cleaned_data.get("title", "")
        if not title.strip():
            raise forms.ValidationError("Title cannot be empty or contain only whitespace.")
        return title.strip()

    def clean_description(self):
        description = self.cleaned_data.get("description", "")
        if not description.strip():
            raise forms.ValidationError("Description cannot be empty or contain only whitespace.")
        return description.strip()


class TicketReplyForm(forms.ModelForm):
    class Meta:
        model = TicketReply
        fields = ["body", "author_name"]
        widgets = {
            "body": forms.Textarea(
                attrs={"rows": 4, "placeholder": "Write your reply here..."}
            ),
            "author_name": forms.TextInput(
                attrs={"placeholder": "Your name (optional for guests)"}
            ),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None and user.is_authenticated:
            self.fields.pop("author_name", None)

    def clean_body(self):
        body = self.cleaned_data.get("body", "")
        if not body.strip():
            raise forms.ValidationError("Reply text cannot be empty or contain only whitespace.")
        return body.strip()