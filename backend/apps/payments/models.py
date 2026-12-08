import uuid
from django.db import models
from orders.models import Order


class Payment(models.Model):
    METHOD_COD = 'Cash on Delivery'
    METHOD_CARD = 'Credit / Debit Card'
    METHOD_UPI = 'UPI / NetBanking'

    METHOD_CHOICES = [
        (METHOD_COD, 'Cash on Delivery (COD)'),
        (METHOD_CARD, 'Demo Card Payment (Credit / Debit)'),
        (METHOD_UPI, 'Demo UPI / NetBanking'),
    ]

    STATUS_PENDING = 'Pending'
    STATUS_COMPLETED = 'Completed'
    STATUS_FAILED = 'Failed'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_COMPLETED, 'Completed'),
        (STATUS_FAILED, 'Failed'),
    ]

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=50, choices=METHOD_CHOICES)
    payment_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    transaction_id = models.CharField(max_length=100, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.transaction_id:
            self.transaction_id = f"TXN-{uuid.uuid4().hex[:12].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Payment for Order #{self.order.order_number} - {self.payment_status} ({self.transaction_id})"

    @property
    def status_badge_class(self):
        if self.payment_status == self.STATUS_COMPLETED:
            return 'bg-success text-white'
        elif self.payment_status == self.STATUS_PENDING:
            return 'bg-warning text-dark'
        return 'bg-danger text-white'
