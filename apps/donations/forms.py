from django import forms
from django.utils import timezone

from .models import DonationListing


class DonationListingForm(forms.ModelForm):
    class Meta:
        model = DonationListing
        fields = (
            "title",
            "description",
            "category",
            "quantity",
            "unit",
            "pickup_location",
            "available_until",
            "handling_notes",
        )
        widgets = {
            "quantity": forms.NumberInput(attrs={
                "min": "0.01",
                "step": "0.01",
                "inputmode": "decimal",
            }),
            "description": forms.Textarea(attrs={"rows": 3}),
            "available_until": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "handling_notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, organization=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["quantity"].help_text = "Enter a positive amount, then choose its unit below."
        self.fields["available_until"].help_text = "Enter the pickup deadline in your local time."
        if organization and not self.instance.pk and not self.initial.get("pickup_location"):
            address = ", ".join(
                part for part in (
                    organization.address_line_1,
                    organization.address_line_2,
                    organization.city,
                    organization.state,
                    organization.postal_code,
                ) if part
            )
            if address:
                self.initial["pickup_location"] = address

    def clean_available_until(self):
        available_until = self.cleaned_data["available_until"]
        if available_until <= timezone.now():
            raise forms.ValidationError("Choose a pickup deadline in the future.")
        return available_until
