from django import forms
from .models import EventParticipant

class ParticipantsForm(forms.ModelForm):
    class Meta:
        model = EventParticipant
        fields = ("full_name","phone_number")