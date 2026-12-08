from django.db import models
from django.contrib.auth.models import User
from products.models import Product


class InventoryLog(models.Model):
    CHANGE_TYPES = [
        ('Restock', 'Restock / Addition'),
        ('Order Deduction', 'Order Deduction'),
        ('Adjustment', 'Manual Adjustment'),
        ('Order Cancellation', 'Stock Returned (Cancelled Order)'),
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='inventory_logs')
    change_type = models.CharField(max_length=30, choices=CHANGE_TYPES)
    quantity_change = models.IntegerField(help_text="Positive for addition, negative for deduction")
    previous_stock = models.PositiveIntegerField()
    new_stock = models.PositiveIntegerField()
    notes = models.CharField(max_length=255, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.product.name}: {self.quantity_change:+d} ({self.change_type}) on {self.created_at.strftime('%Y-%m-%d %H:%M')}"
