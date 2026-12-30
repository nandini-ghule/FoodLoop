from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import DecimalField, OuterRef, Q, Subquery, Sum, Value
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST, require_http_methods

from apps.accounts.models import Organization, User
from apps.requests.models import DonationRequest

from .forms import DonationListingForm
from .models import DonationListing


def _eligible_organization(user, role):
    organization = user.organization
    return bool(
        user.role == role
        and organization
        and organization.organization_type == role
        and organization.verification_status == Organization.VerificationStatus.VERIFIED
    )


def _with_allocation_totals(listings):
    approved_totals = DonationRequest.objects.filter(
        donation_id=OuterRef("pk"),
        status=DonationRequest.Status.APPROVED,
    ).order_by().values("donation_id").annotate(
        total=Sum("requested_quantity"),
    ).values("total")[:1]
    amount_field = DecimalField(max_digits=8, decimal_places=2)
    return listings.annotate(
        allocated_quantity_total=Coalesce(
            Subquery(approved_totals, output_field=amount_field),
            Value(Decimal("0.00"), output_field=amount_field),
            output_field=amount_field,
        ),
    )


@login_required
def listing_index(request):
    if _eligible_organization(request.user, User.Role.RECEIVER):
        active_request = DonationRequest.objects.filter(
            donation=OuterRef("pk"),
            receiver_organization=request.user.organization,
            status__in=(DonationRequest.Status.PENDING, DonationRequest.Status.APPROVED),
        ).order_by("-created_at")
        listings = DonationListing.objects.filter(
            status=DonationListing.Status.AVAILABLE,
            available_until__gt=timezone.now(),
            organization__organization_type=Organization.Type.DONOR,
            organization__verification_status=Organization.VerificationStatus.VERIFIED,
        ).select_related("organization").annotate(
            receiver_request_status=Subquery(active_request.values("status")[:1]),
        )
        listings = _with_allocation_totals(listings)
        categories = DonationListing.Category.choices
        selected_category = request.GET.get("category", "")
        search_query = request.GET.get("q", "").strip()[:100]
        if selected_category in dict(categories):
            listings = listings.filter(category=selected_category)
        else:
            selected_category = ""
        if search_query:
            listings = listings.filter(
                Q(title__icontains=search_query)
                | Q(description__icontains=search_query)
                | Q(organization__name__icontains=search_query)
            )
        audience = "receiver"
    elif _eligible_organization(request.user, User.Role.DONOR):
        listings = _with_allocation_totals(DonationListing.objects.filter(
            organization=request.user.organization,
        ).select_related("organization"))
        audience = "donor"
    else:
        return render(request, "donations/access_required.html", status=403)

    return render(request, "donations/list.html", {
        "listings": listings,
        "audience": audience,
        "categories": categories if audience == "receiver" else (),
        "selected_category": selected_category if audience == "receiver" else "",
        "search_query": search_query if audience == "receiver" else "",
    })


@login_required
@require_http_methods(["GET", "POST"])
def create_listing(request):
    if not _eligible_organization(request.user, User.Role.DONOR):
        return render(request, "donations/access_required.html", status=403)

    organization = request.user.organization
    form = DonationListingForm(request.POST or None, organization=organization)
    if request.method == "POST" and form.is_valid():
        listing = form.save(commit=False)
        listing.organization = organization
        listing.created_by = request.user
        listing.save()
        messages.success(request, "Your food listing has been published.")
        return redirect("donations:index")

    return render(request, "donations/create.html", {"form": form})


@login_required
@require_POST
def close_listing(request, listing_id):
    if not _eligible_organization(request.user, User.Role.DONOR):
        return render(request, "donations/access_required.html", status=403)

    with transaction.atomic():
        listing = get_object_or_404(
            DonationListing.objects.select_for_update(),
            pk=listing_id,
            organization=request.user.organization,
        )
        if listing.status != DonationListing.Status.AVAILABLE:
            messages.info(request, "This food listing is already closed.")
        elif DonationRequest.objects.filter(
            donation=listing,
            status=DonationRequest.Status.PENDING,
        ).exists():
            messages.error(request, "Decide the pending requests before closing this listing.")
        else:
            listing.status = DonationListing.Status.CLOSED
            listing.save(update_fields=["status", "updated_at"])
            messages.success(request, "Your food listing has been closed.")

    return redirect("donations:index")
