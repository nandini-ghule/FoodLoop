from django import forms
from django.core.validators import MaxValueValidator

from .models import DonationRequest


class DonationRequestForm(forms.ModelForm):
    class Meta:
        model = DonationRequest
        fields = ("requested_quantity", "message")
        widgets = {"message": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, listing=None, **kwargs):
        super().__init__(*args, **kwargs)
        quantity_field = self.fields["requested_quantity"]
        quantity_field.widget.attrs.update({
            "min": "0.01",
            "step": "0.01",
            "inputmode": "decimal",
        })
        if listing is not None:
            remaining = listing.remaining_quantity
            quantity_field.max_value = remaining
            quantity_field.validators.append(MaxValueValidator(
                remaining,
                message=f"Request no more than {remaining} {listing.get_unit_display()}.",
            ))
            quantity_field.widget.attrs["max"] = str(remaining)
            quantity_field.help_text = f"Up to {remaining} {listing.get_unit_display()} are available."


class DonorDecisionForm(forms.Form):
    action = forms.ChoiceField(choices=(
        ("approve", "Approve"),
        ("decline", "Decline"),
        ("cancel", "Cancel request"),
    ))
    donor_message = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 2}))
