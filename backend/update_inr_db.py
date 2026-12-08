import os
import sys
import django
from decimal import Decimal

if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'store_project.settings')
django.setup()

from products.models import Product
from orders.models import Order, OrderItem
from payments.models import Payment

inr_prices = {
    'iPhone 15 Pro Max': (Decimal('134900.00'), Decimal('129900.00')),
    'Galaxy S24 Ultra': (Decimal('139999.00'), Decimal('129999.00')),
    'Pixel 8 Pro': (Decimal('106999.00'), Decimal('97999.00')),
    'Galaxy Z Fold 5': (Decimal('164999.00'), Decimal('154999.00')),
    'OnePlus 12': (Decimal('69999.00'), Decimal('64999.00')),
    'ROG Phone 8 Pro': (Decimal('94999.00'), None),
    'Phone (2)': (Decimal('44999.00'), Decimal('39999.00')),
    'Pixel 8a': (Decimal('52999.00'), None),
    'Galaxy A55 5G': (Decimal('41999.00'), Decimal('39999.00')),
    'iPhone 13': (Decimal('59900.00'), Decimal('49900.00')),
}

for name, (price, disc) in inr_prices.items():
    p = Product.objects.filter(name=name).first()
    if p:
        p.price = price
        p.discount_price = disc
        p.save()

# Also update any existing orders to realistic INR amounts
for o in Order.objects.all():
    total = sum(item.subtotal for item in o.items.all())
    if total > 0 and total < 10000:
        for item in o.items.all():
            if item.product:
                item.price = item.product.get_effective_price
                item.subtotal = item.price * item.quantity
                item.save()
        o.total_amount = sum(item.subtotal for item in o.items.all())
        o.save()
        if hasattr(o, 'payment'):
            o.payment.amount = o.total_amount
            o.payment.save()

print("All database product prices and orders successfully updated to Indian Rupee (INR).")
