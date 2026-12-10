from django.contrib import admin

from .models import ItemReport


@admin.register(ItemReport)
class ItemReportAdmin(admin.ModelAdmin):
    list_display = ("title", "report_type", "category", "location", "status", "created_at")
    list_filter = ("report_type", "category", "status")
