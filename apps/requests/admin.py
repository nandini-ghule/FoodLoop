from django.contrib import admin

from .models import DonationRequest


@admin.register(DonationRequest)
class DonationRequestAdmin(admin.ModelAdmin):
    list_display = (
        "donation",
        "receiver_organization",
        "requested_quantity",
        "status",
        "created_at",
        "reviewed_at",
    )
    list_filter = ("status", "created_at")
    search_fields = ("donation__title", "receiver_organization__name")
    readonly_fields = ("created_at", "updated_at", "reviewed_at")
