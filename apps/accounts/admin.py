from django.contrib import admin
from .models import OEMProfile, User, PartnerProfile, CustomerProfile
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html


# Register your models here.

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    model = User

    list_display = (
        "username",
        "email",
        "role",
        "is_active",
        "is_deleted",
        "created_at",
    )

    list_filter = (
        "role",
        "is_active",
        "is_deleted",
        "created_at",
    )

    search_fields = (
        "username",
        "email",
    )

    ordering = ("-created_at",)

    readonly_fields = (
        "created_at",
        "updated_at",
        "last_login",
        "date_joined",
    )

    fieldsets = (
        ("Login Info", {
            "fields": ("username", "password")
        }),
        ("Personal Info", {
            "fields": ("first_name", "last_name", "email")
        }),
        ("Role & Hierarchy", {
            "fields": ("role", "parent")
        }),
        ("Status", {
            "fields": ("is_active", "is_deleted")
        }),
        ("Permissions", {
            "fields": ("is_staff", "is_superuser", "groups", "user_permissions")
        }),
        ("Important Dates", {
            "fields": ("last_login", "date_joined", "created_at", "updated_at")
        }),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": (
                "username",
                "email",
                "role",
                "password1",
                "password2",
                "is_active",
                "is_staff",
            ),
        }),
    )


@admin.register(OEMProfile)
class OEMProfileAdmin(admin.ModelAdmin):
    list_display = (
        "brand_name",
        "company_name",
        "user_username",
        "user_email",
        "country_of_origin",
        "is_verified",
        "created_at",
    )

    list_filter = (
        "country_of_origin",
        "is_verified",
        "created_at",
    )

    search_fields = (
        "brand_name",
        "company_name",
        "user__username",
        "user__email",
    )

    ordering = ("-created_at",)

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    autocomplete_fields = ("user",)

    def user_username(self, obj):
        return obj.user.username

    def user_email(self, obj):
        return obj.user.email

    user_username.short_description = "Username"
    user_email.short_description = "Email"



@admin.register(PartnerProfile)
class PartnerProfileAdmin(admin.ModelAdmin):
    list_display = (
        "company_name",
        "user_username",
        "email",
        "contact_number",
        "gst_number",
        "is_verified",
        "created_at",
    )

    list_filter = (
        "is_verified",
        "terms_approved",
        "created_at",
    )

    search_fields = (
        "company_name",
        "email",
        "gst_number",
        "pan_number",
        "user__username",
        "user__email",
    )

    ordering = ("-created_at",)

    readonly_fields = (
        "created_at",
    )

    autocomplete_fields = ("user",)

    def user_username(self, obj):
        return obj.user.username

    user_username.short_description = "Username"




admin.site.register(CustomerProfile)