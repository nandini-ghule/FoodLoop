from django.contrib import admin

from .models import DonationListing


@admin.register(DonationListing)
class DonationListingAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "organization",
        "category",
        "quantity",
        "unit",
        "status",
        "available_until",
    )
    list_filter = ("category", "status", "organization__city")
    search_fields = ("title", "organization__name", "description")
    readonly_fields = ("created_at", "updated_at")
