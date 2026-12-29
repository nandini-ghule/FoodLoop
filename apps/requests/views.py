from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Case, IntegerField, Sum, Value, When
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.accounts.models import Organization, User
from apps.donations.models import DonationListing

from .forms import DonationRequestForm, DonorDecisionForm
from .models import DonationRequest


ACTIVE_REQUEST_STATUSES = (DonationRequest.Status.PENDING, DonationRequest.Status.APPROVED)


def _eligible_organization(user, role):
    organization = user.organization
    return bool(
        user.role == role
        and organization
        and organization.organization_type == role
        and organization.verification_status == Organization.VerificationStatus.VERIFIED
    )


@login_required
def request_index(request):
    if _eligible_organization(request.user, User.Role.RECEIVER):
        requests = DonationRequest.objects.filter(
            receiver_organization=request.user.organization,
        ).select_related("donation", "donation__organization")
        audience = "receiver"
    elif _eligible_organization(request.user, User.Role.DONOR):
        requests = DonationRequest.objects.filter(
            donation__organization=request.user.organization,
        ).select_related("donation", "receiver_organization").order_by(
            Case(
                When(status=DonationRequest.Status.PENDING, then=Value(0)),
                default=Value(1),
                output_field=IntegerField(),
            ),
            "-created_at",
        )
        audience = "donor"
    else:
        return render(request, "donations/access_required.html", status=403)

    pending_count = requests.filter(status=DonationRequest.Status.PENDING).count()
    statuses = DonationRequest.Status.choices
    selected_status = request.GET.get("status", "")
    if selected_status in dict(statuses):
        requests = requests.filter(status=selected_status)
    else:
        selected_status = ""

    return render(request, "requests/index.html", {
        "requests": requests,
        "audience": audience,
        "statuses": statuses,
        "selected_status": selected_status,
        "pending_count": pending_count,
    })


@login_required
def create_request(request, listing_id):
    if not _eligible_organization(request.user, User.Role.RECEIVER):
        return render(request, "donations/access_required.html", status=403)

    listing = get_object_or_404(
        DonationListing.objects.select_related("organization"),
        pk=listing_id,
    )
    if not listing_is_still_open(listing):
        return render(request, "requests/unavailable.html", {"listing": listing}, status=409)
    form = DonationRequestForm(request.POST or None, listing=listing)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            listing = get_object_or_404(
                DonationListing.objects.select_for_update().select_related("organization"),
                pk=listing_id,
            )
            already_requested = DonationRequest.objects.filter(
                donation=listing,
                receiver_organization=request.user.organization,
                status__in=ACTIVE_REQUEST_STATUSES,
            ).exists()
            requested_quantity = form.cleaned_data["requested_quantity"]
            if already_requested:
                form.add_error(None, "You already have a pending or approved request for this listing.")
            elif not listing_is_still_open(listing):
                form.add_error(None, "This listing is no longer available.")
            elif requested_quantity > listing.remaining_quantity:
                form.add_error(
                    "requested_quantity",
                    f"Only {listing.remaining_quantity} {listing.get_unit_display()} remain available.",
                )
            else:
                food_request = form.save(commit=False)
                food_request.donation = listing
                food_request.receiver_organization = request.user.organization
                food_request.created_by = request.user
                food_request.save()
                messages.success(request, "Your request was sent to the donor.")
                return redirect("requests:index")

    return render(request, "requests/create.html", {"form": form, "listing": listing})


@login_required
@require_POST
def update_decision(request, request_id):
    decision_form = DonorDecisionForm(request.POST)
    if not decision_form.is_valid():
        messages.error(request, "Choose a valid action and try again.")
        return redirect("requests:index")

    requested_item = get_object_or_404(DonationRequest, pk=request_id)
    action = decision_form.cleaned_data["action"]
    is_donor = _eligible_organization(request.user, User.Role.DONOR)
    is_receiver = _eligible_organization(request.user, User.Role.RECEIVER)

    if action == "cancel":
        if not is_receiver or requested_item.receiver_organization_id != request.user.organization_id:
            return render(request, "donations/access_required.html", status=403)
    elif not is_donor or requested_item.donation.organization_id != request.user.organization_id:
        return render(request, "donations/access_required.html", status=403)

    with transaction.atomic():
        donation = get_object_or_404(
            DonationListing.objects.select_for_update(),
            pk=requested_item.donation_id,
        )
        food_request = get_object_or_404(
            DonationRequest.objects.select_for_update(),
            pk=request_id,
            donation=donation,
        )
        if food_request.status != DonationRequest.Status.PENDING:
            messages.error(request, "This request has already been decided.")
            return redirect("requests:index")

        if action == "cancel":
            food_request.status = DonationRequest.Status.CANCELLED
            food_request.reviewed_by = request.user
            food_request.reviewed_at = timezone.now()
            food_request.save(update_fields=["status", "reviewed_by", "reviewed_at", "updated_at"])
            messages.success(request, "Your request was cancelled.")
        elif action == "decline":
            food_request.status = DonationRequest.Status.DECLINED
            food_request.donor_message = decision_form.cleaned_data["donor_message"]
            food_request.reviewed_by = request.user
            food_request.reviewed_at = timezone.now()
            food_request.save(update_fields=[
                "status", "donor_message", "reviewed_by", "reviewed_at", "updated_at",
            ])
            messages.success(request, "The request was declined.")
        elif action == "approve":
            if not listing_is_still_open(donation):
                messages.error(request, "This listing is no longer open for approval.")
                return redirect("requests:index")
            allocated = donation.donation_requests.filter(
                status=DonationRequest.Status.APPROVED,
            ).aggregate(total=Sum("requested_quantity"))["total"] or 0
            if allocated + food_request.requested_quantity > donation.quantity:
                remaining = donation.quantity - allocated
                messages.error(
                    request,
                    f"Only {remaining} {donation.get_unit_display()} remain, so this request cannot be approved.",
                )
                return redirect("requests:index")
            food_request.status = DonationRequest.Status.APPROVED
            food_request.donor_message = decision_form.cleaned_data["donor_message"]
            food_request.reviewed_by = request.user
            food_request.reviewed_at = timezone.now()
            food_request.save(update_fields=[
                "status", "donor_message", "reviewed_by", "reviewed_at", "updated_at",
            ])
            if donation.quantity - allocated - food_request.requested_quantity <= 0:
                donation.status = DonationListing.Status.CLOSED
                donation.save(update_fields=["status", "updated_at"])
            messages.success(request, "The request was approved.")

    return redirect("requests:index")


def listing_is_still_open(donation):
    return (
        donation.status == DonationListing.Status.AVAILABLE
        and donation.available_until > timezone.now()
        and donation.remaining_quantity > 0
        and donation.organization.organization_type == Organization.Type.DONOR
        and donation.organization.verification_status == Organization.VerificationStatus.VERIFIED
    )
