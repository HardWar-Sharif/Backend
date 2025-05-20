from django.contrib import admin
from django.utils.html import format_html
from .models import Component, Team, MemberShip, PurchasedComponent


@admin.register(Component)
class ComponentAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "display_image",
        "count",
        "credit_cost",
        "availability_status",
        "updated_at",
    )
    list_filter = ("created_at", "updated_at")
    search_fields = ("name",)
    readonly_fields = ("created_at", "updated_at")
    ordering = ("name",)

    def display_image(self, obj):
        return format_html('<img src="{}" width="50" height="50" />', obj.image_url)

    display_image.short_description = "Image Preview"

    def availability_status(self, obj):
        return obj.is_available()

    availability_status.boolean = True
    availability_status.short_description = "Available"


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "code",
        "display_members",
        "credit",
        "member_count",
        "created_at",
    )
    list_filter = ("created_at",)
    search_fields = ("name", "code", "members__username")
    readonly_fields = ("created_at", "updated_at")
    actions = ["generate_team_codes"]

    def display_members(self, obj):
        return ", ".join([member.username for member in obj.members.all()])

    display_members.short_description = "Members"

    def member_count(self, obj):
        return obj.members.count()

    member_count.short_description = "Members Count"

    @admin.action(description="Generate codes for selected teams")
    def generate_team_codes(self, request, queryset):
        for team in queryset:
            team.generate_code()
        self.message_user(
            request, f"Successfully generated codes for {queryset.count()} teams."
        )


@admin.register(MemberShip)
class MemberShipAdmin(admin.ModelAdmin):
    list_display = ("user", "team", "joined_at")
    list_filter = ("joined_at", "team")
    search_fields = ("user__username", "team__name")
    raw_id_fields = ("user", "team")
    date_hierarchy = "joined_at"


@admin.register(PurchasedComponent)
class PurchasedComponentAdmin(admin.ModelAdmin):
    list_display = ("team", "component", "quantity", "delivered_status", "purchased_at")
    list_filter = ("delivered", "purchased_at", "component")
    search_fields = ("team__name", "component__name")
    raw_id_fields = ("team", "component")
    date_hierarchy = "purchased_at"
    actions = ["mark_as_delivered"]

    def delivered_status(self, obj):
        return obj.delivered

    delivered_status.boolean = True
    delivered_status.short_description = "Delivered"

    @admin.action(description="Mark selected purchases as delivered")
    def mark_as_delivered(self, request, queryset):
        updated = queryset.update(delivered=True)
        self.message_user(
            request, f"Successfully marked {updated} purchases as delivered."
        )
