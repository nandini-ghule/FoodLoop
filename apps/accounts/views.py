from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .forms import OrganizationProfileForm, ProfileForm, ReceiverProfileForm, SignUpForm
from .models import Organization, User


@require_http_methods(["GET", "POST"])
def signup(request):
    if request.user.is_authenticated:
        return redirect("accounts:profile")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your FoodLoop account is ready. Please sign in.")
        return redirect("accounts:login")
    return render(request, "accounts/signup.html", {"form": form})


@login_required
@require_http_methods(["GET", "POST"])
def profile(request):
    user_form = ProfileForm(request.POST or None, instance=request.user, prefix="user")
    organization = request.user.organization
    organization_form = None
    receiver_form = None
    if organization:
        organization_form = OrganizationProfileForm(
            request.POST or None, instance=organization, prefix="organization"
        )
        if organization.organization_type == organization.Type.RECEIVER:
            receiver_form = ReceiverProfileForm(
                request.POST or None,
                instance=getattr(organization, "receiver_profile", None),
                prefix="receiver",
            )

    if request.method == "POST":
        forms = [user_form]
        if organization_form:
            forms.append(organization_form)
        if receiver_form:
            forms.append(receiver_form)
        if all(form.is_valid() for form in forms):
            verification_reset = bool(
                organization_form
                and organization_form.has_changed()
                and organization.verification_status == Organization.VerificationStatus.VERIFIED
            )
            with transaction.atomic():
                user_form.save()
                if organization_form:
                    if verification_reset:
                        organization_form.instance.verification_status = (
                            Organization.VerificationStatus.PENDING
                        )
                    organization_form.save()
                if receiver_form:
                    if receiver_form.instance.pk is None:
                        receiver_form.instance.organization = organization
                    receiver_form.save()
            if verification_reset:
                messages.success(
                    request,
                    "Your profile is updated. Organisation details changed, "
                    "so verification is pending review again.",
                )
            else:
                messages.success(request, "Your profile has been updated.")
            return redirect("accounts:profile")
    return render(request, "accounts/profile.html", {
        "user_form": user_form,
        "organization_form": organization_form,
        "receiver_form": receiver_form,
        "organization": organization,
        "role_label": "Administrator" if request.user.is_superuser else request.user.get_role_display(),
    })
