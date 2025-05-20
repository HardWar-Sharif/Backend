from django.contrib import admin
from .models import DiscountCode, Transaction


@admin.register(DiscountCode)
class DiscountCodeAdmin(admin.ModelAdmin):
    list_display = ("code", "discount_amount")
    search_fields = ("code",)
    ordering = ("code",)


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("authority", "user", "amount", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("authority", "user__username", "ref_id")
    raw_id_fields = ("user", "discount")
    date_hierarchy = "created_at"
    ordering = ("-created_at",)
