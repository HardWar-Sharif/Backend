from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


class CustomUserAdmin(UserAdmin):
    model = User
    list_display = (
        "email",
        "persian_full_name",
        "phone_number",
        "university_name",
        "is_verified",
        "has_paid",
        "profile_completed",
        "is_staff",
    )
    list_filter = (
        "is_verified",
        "has_paid",
        "profile_completed",
        "is_staff",
        "is_superuser",
        "university_name",
        "data_to_sponsor",
    )
    search_fields = (
        "email",
        "persian_first_name",
        "persian_last_name",
        "phone_number",
        "national_code",
        "university_name",
        "student_id",
    )
    ordering = ("email",)
    filter_horizontal = ()

    fieldsets = (
        (None, {"fields": ("unique_email", "email", "password")}),
        (
            "Personal Info",
            {
                "fields": (
                    "persian_first_name",
                    "persian_last_name",
                    "phone_number",
                    "national_code",
                    "university_name",
                    "department_name",
                    "student_id",
                    "courses_list",
                )
            },
        ),
        (
            "Status",
            {
                "fields": (
                    "data_to_sponsor",
                    "profile_completed",
                    "is_verified",
                    "has_paid",
                )
            },
        ),
        (
            "Verification",
            {"fields": ("verification_code", "code_updated_at", "try_count")},
        ),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
    )

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "password1",
                    "password2",
                    "persian_first_name",
                    "persian_last_name",
                    "phone_number",
                    "national_code",
                    "university_name",
                    "is_staff",
                    "is_superuser",
                ),
            },
        ),
    )

    def persian_full_name(self, obj):
        return f"{obj.persian_first_name} {obj.persian_last_name}"

    persian_full_name.short_description = "Full Name"

    def get_readonly_fields(self, request, obj=None):
        readonly_fields = super().get_readonly_fields(request, obj)
        if obj:  # editing an existing object
            return readonly_fields + (
                "unique_email",
                "verification_code",
                "code_updated_at",
            )
        return readonly_fields


admin.site.register(User, CustomUserAdmin)
