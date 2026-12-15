from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import Organization, ReceiverProfile, User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    list_display = ("username", "email", "role", "organization", "is_staff", "is_active")
    list_filter = (*DjangoUserAdmin.list_filter, "role")
    fieldsets = DjangoUserAdmin.fieldsets + (
        ("FoodLoop access", {"fields": ("role", "organization")}),
    )
    add_fieldsets = DjangoUserAdmin.add_fieldsets + (
        ("FoodLoop access", {"fields": ("email", "role", "organization")}),
    )


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ("name", "organization_type", "verification_status", "city", "state")
    list_filter = ("organization_type", "verification_status", "state")
    search_fields = ("name", "city", "contact_email")
    readonly_fields = ("created_at", "updated_at")


@admin.register(ReceiverProfile)
class ReceiverProfileAdmin(admin.ModelAdmin):
    list_display = ("organization", "maximum_pickup_servings")
    search_fields = ("organization__name",)
