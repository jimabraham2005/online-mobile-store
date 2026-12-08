import uuid
from django.db import models
from django.contrib.auth.models import User
from products.models import Product


class Order(models.Model):
    STATUS_PENDING = 'Pending'
    STATUS_CONFIRMED = 'Confirmed'
    STATUS_PROCESSING = 'Processing'
    STATUS_SHIPPED = 'Shipped'
    STATUS_DELIVERED = 'Delivered'
    STATUS_CANCELLED = 'Cancelled'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_CONFIRMED, 'Confirmed'),
        (STATUS_PROCESSING, 'Processing'),
        (STATUS_SHIPPED, 'Shipped'),
        (STATUS_DELIVERED, 'Delivered'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    order_number = models.CharField(max_length=50, unique=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    shipping_address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    shipping_fee = models.DecimalField(max_digits=6, decimal_places=2, default=0.00)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Order #{self.order_number} - {self.user.username}"

    @property
    def get_items_subtotal(self):
        subtotal = sum(item.subtotal for item in self.items.all())
        return subtotal if subtotal > 0 else (self.total_amount - self.shipping_fee)

    @property
    def gst_amount(self):
        import decimal
        # 18% GST already included in product prices (18/118 of subtotal)
        return round(self.get_items_subtotal * decimal.Decimal('0.152542'), 2)

    @property
    def can_cancel(self):
        return self.status == self.STATUS_PENDING

    @property
    def status_badge_class(self):
        mapping = {
            self.STATUS_PENDING: 'bg-warning text-dark',
            self.STATUS_CONFIRMED: 'bg-info text-dark',
            self.STATUS_PROCESSING: 'bg-primary text-white',
            self.STATUS_SHIPPED: 'bg-secondary text-white',
            self.STATUS_DELIVERED: 'bg-success text-white',
            self.STATUS_CANCELLED: 'bg-danger text-white',
        }
        return mapping.get(self.status, 'bg-secondary text-white')

    @property
    def step_progress(self):
        """Returns integer 1 to 5 for progress bar when active."""
        steps = {
            self.STATUS_PENDING: 1,
            self.STATUS_CONFIRMED: 2,
            self.STATUS_PROCESSING: 3,
            self.STATUS_SHIPPED: 4,
            self.STATUS_DELIVERED: 5,
            self.STATUS_CANCELLED: 0,
        }
        return steps.get(self.status, 1)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True, related_name='order_items')
    product_name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity} x {self.product_name} (Order #{self.order.order_number})"
