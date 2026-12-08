from decimal import Decimal
from django.db import models
from django.contrib.auth.models import User
from products.models import Product


class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='carts')
    session_key = models.CharField(max_length=40, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        if self.user:
            return f"Cart of {self.user.username}"
        return f"Guest Cart ({self.session_key})"

    @property
    def get_total_quantity(self):
        return sum(item.quantity for item in self.items.all())

    @property
    def get_subtotal(self):
        return sum(item.get_subtotal for item in self.items.all())

    @property
    def get_shipping_fee(self):
        subtotal = self.get_subtotal
        if subtotal == 0 or subtotal >= Decimal('10000.00'):
            return Decimal('0.00')
        return Decimal('149.00')

    @property
    def get_total_price(self):
        return self.get_subtotal + self.get_shipping_fee


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='cart_items')
    quantity = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('cart', 'product')

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"

    @property
    def get_subtotal(self):
        return self.product.get_effective_price * self.quantity
