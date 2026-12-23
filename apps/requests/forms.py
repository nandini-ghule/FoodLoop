from django import forms

from .models import DonationRequest


class DonationRequestForm(forms.ModelForm):
    class Meta:
        model = DonationRequest
        fields = ("requested_quantity", "message")
        widgets = {"message": forms.Textarea(attrs={"rows": 3})}


class DonorDecisionForm(forms.Form):
    action = forms.ChoiceField(choices=(
        ("approve", "Approve"),
        ("decline", "Decline"),
        ("cancel", "Cancel request"),
    ))
    donor_message = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 2}))
