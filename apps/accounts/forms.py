from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Organization, ReceiverProfile, User


class SignUpForm(UserCreationForm):
    organization_name = forms.CharField(max_length=160, required=False, label="Organisation name")
    phone = forms.CharField(max_length=30, required=False)
    city = forms.CharField(max_length=100, required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email", "role")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["role"].choices = [
            (value, label)
            for value, label in User.Role.choices
            if value != User.Role.ADMIN
        ]

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get("role")
        if role in {User.Role.DONOR, User.Role.RECEIVER} and not cleaned_data.get("organization_name"):
            self.add_error("organization_name", "Enter your organisation name.")
        return cleaned_data

    def clean_role(self):
        role = self.cleaned_data["role"]
        if role not in {User.Role.DONOR, User.Role.RECEIVER, User.Role.VOLUNTEER}:
            raise ValidationError("Choose a valid account type.")
        return role

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        role = self.cleaned_data["role"]
        if commit:
            if role in {User.Role.DONOR, User.Role.RECEIVER}:
                organization = Organization.objects.create(
                    name=self.cleaned_data["organization_name"].strip(),
                    organization_type=role,
                    contact_email=user.email,
                    phone=self.cleaned_data.get("phone", "").strip(),
                    city=self.cleaned_data.get("city", "").strip(),
                )
                user.organization = organization
                if role == User.Role.RECEIVER:
                    ReceiverProfile.objects.create(organization=organization)
            user.save()
            self.save_m2m()
        return user


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()


class OrganizationProfileForm(forms.ModelForm):
    class Meta:
        model = Organization
        fields = ("name", "contact_email", "phone", "address_line_1", "address_line_2", "city", "state", "postal_code")


class ReceiverProfileForm(forms.ModelForm):
    class Meta:
        model = ReceiverProfile
        fields = ("maximum_pickup_servings", "collection_notes")
