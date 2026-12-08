import uuid
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from orders.models import Order
from dashboard.models import InventoryLog
from .models import Payment


@login_required
def process_payment_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    payment = get_object_or_404(Payment, order=order)

    # If already completed, redirect to success
    if payment.payment_status == Payment.STATUS_COMPLETED:
        return redirect('orders:order_success', order_number=order.order_number)

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'simulate_success':
            with transaction.atomic():
                payment.payment_status = Payment.STATUS_COMPLETED
                payment.transaction_id = f"TXN-{uuid.uuid4().hex[:12].upper()}"
                payment.save()

                order.status = Order.STATUS_CONFIRMED
                order.save()

            messages.success(
                request,
                f"Payment successful! Transaction Reference: {payment.transaction_id}"
            )
            return redirect('orders:order_success', order_number=order.order_number)

        elif action == 'simulate_failure':
            payment.payment_status = Payment.STATUS_FAILED
            payment.save()
            messages.error(
                request,
                "Payment simulation was declined or failed. You can try again or change payment method."
            )
            return redirect('payments:process_payment', order_number=order.order_number)

    context = {
        'order': order,
        'payment': payment,
    }
    return render(request, 'payments/payment_process.html', context)
