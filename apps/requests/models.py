from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q

from apps.accounts.models import Organization
from apps.donations.models import DonationListing


class DonationRequest(models.Model):
    """A receiver's request for part of a donor's listing."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending donor decision"
        APPROVED = "approved", "Approved"
        DECLINED = "declined", "Declined"
        CANCELLED = "cancelled", "Cancelled"

    donation = models.ForeignKey(
        DonationListing,
        on_delete=models.PROTECT,
        related_name="donation_requests",
    )
    receiver_organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        related_name="food_requests",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="food_requests",
    )
    requested_quantity = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )
    message = models.TextField(blank=True)
    donor_message = models.TextField(blank=True)
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_food_requests",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=Q(requested_quantity__gt=0),
                name="food_request_quantity_positive",
            ),
            models.UniqueConstraint(
                fields=["donation", "receiver_organization"],
                condition=Q(status__in=["pending", "approved"]),
                name="one_active_request_per_receiver_listing",
            ),
        ]

    def __str__(self):
        return f"{self.receiver_organization.name}: {self.donation.title}"
