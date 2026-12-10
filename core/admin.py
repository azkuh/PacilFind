from django.contrib import admin

from .models import ClaimRequest, ItemReport


@admin.register(ItemReport)
class ItemReportAdmin(admin.ModelAdmin):
    list_display = ("title", "report_type", "category", "location", "status", "created_at")
    list_filter = ("report_type", "category", "status")


@admin.register(ClaimRequest)
class ClaimRequestAdmin(admin.ModelAdmin):
    list_display = ("item", "claimant", "contact_info", "status", "created_at")
    list_filter = ("status",)
