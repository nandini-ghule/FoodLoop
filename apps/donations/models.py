from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Sum
from decimal import Decimal
from django.utils import timezone

from apps.accounts.models import Organization


class DonationListing(models.Model):
    """A donor's offer of surplus food for nearby receiving organisations."""

    class Category(models.TextChoices):
        PRODUCE = "produce", "Fruit and vegetables"
        BAKERY = "bakery", "Bakery"
        PREPARED = "prepared", "Prepared food"
        DAIRY = "dairy", "Dairy and eggs"
        DRY_GOODS = "dry_goods", "Dry goods"
        OTHER = "other", "Other"

    class Unit(models.TextChoices):
        SERVINGS = "servings", "servings"
        KG = "kg", "kg"
        BOXES = "boxes", "boxes"
        ITEMS = "items", "items"

    class Status(models.TextChoices):
        AVAILABLE = "available", "Available"
        CLOSED = "closed", "Closed"

    organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        related_name="donation_listings",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_donation_listings",
    )
    title = models.CharField(max_length=160)
    description = models.TextField()
    category = models.CharField(max_length=12, choices=Category.choices)
    quantity = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )
    unit = models.CharField(max_length=10, choices=Unit.choices)
    pickup_location = models.CharField(max_length=240)
    available_until = models.DateTimeField()
    handling_notes = models.TextField(blank=True)
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.AVAILABLE,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["available_until", "-created_at"]

    def __str__(self):
        return self.title

    @property
    def is_available(self):
        return (
            self.status == self.Status.AVAILABLE
            and not self.is_expired
            and not self.is_fully_allocated
        )

    @property
    def is_expired(self):
        return self.available_until <= timezone.now()

    @property
    def is_fully_allocated(self):
        return self.remaining_quantity <= 0

    @property
    def allocated_quantity(self):
        if hasattr(self, "allocated_quantity_total"):
            return self.allocated_quantity_total
        if not hasattr(self, "_allocated_quantity"):
            approved = self.donation_requests.filter(status="approved").aggregate(
                total=Sum("requested_quantity")
            )["total"]
            self._allocated_quantity = approved or Decimal("0")
        return self._allocated_quantity

    @property
    def remaining_quantity(self):
        return self.quantity - self.allocated_quantity
