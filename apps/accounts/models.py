from django.contrib.auth.models import AbstractUser
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Organization(models.Model):
    """A donor or receiving organisation represented on FoodLoop."""

    class Type(models.TextChoices):
        DONOR = "donor", "Food donor"
        RECEIVER = "receiver", "Receiving organisation"

    class VerificationStatus(models.TextChoices):
        PENDING = "pending", "Pending review"
        VERIFIED = "verified", "Verified"
        REJECTED = "rejected", "Rejected"

    name = models.CharField(max_length=160)
    organization_type = models.CharField(max_length=12, choices=Type.choices)
    verification_status = models.CharField(
        max_length=10,
        choices=VerificationStatus.choices,
        default=VerificationStatus.PENDING,
    )
    contact_email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    address_line_1 = models.CharField(max_length=200, blank=True)
    address_line_2 = models.CharField(max_length=200, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        validators=[MinValueValidator(-90), MaxValueValidator(90)],
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        validators=[MinValueValidator(-180), MaxValueValidator(180)],
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class ReceiverProfile(models.Model):
    """Collection capacity and notes for a receiving organisation."""

    organization = models.OneToOneField(
        Organization,
        on_delete=models.CASCADE,
        related_name="receiver_profile",
    )
    maximum_pickup_servings = models.PositiveIntegerField(
        default=0,
        help_text="Maximum number of servings the organisation can collect at once.",
    )
    collection_notes = models.TextField(blank=True)

    def __str__(self):
        return f"Receiver profile for {self.organization.name}"


class User(AbstractUser):
    """Django's standard user with FoodLoop's role and primary organisation."""

    class Role(models.TextChoices):
        DONOR = "donor", "Donor"
        RECEIVER = "receiver", "Receiving organisation"
        VOLUNTEER = "volunteer", "Volunteer / collector"
        ADMIN = "admin", "Administrator"

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.DONOR)
    organization = models.ForeignKey(
        Organization,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="members",
    )

    def __str__(self):
        return self.get_full_name() or self.username
