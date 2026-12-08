from django.contrib import admin
from .models import InventoryLog


@admin.register(InventoryLog)
class InventoryLogAdmin(admin.ModelAdmin):
    list_display = ['product', 'change_type', 'quantity_change', 'previous_stock', 'new_stock', 'created_at', 'created_by']
    list_filter = ['change_type', 'created_at']
    search_fields = ['product__name', 'notes']
    readonly_fields = ['product', 'change_type', 'quantity_change', 'previous_stock', 'new_stock', 'created_at', 'created_by']
