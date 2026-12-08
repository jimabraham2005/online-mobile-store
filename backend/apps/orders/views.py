from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from cart.models import Cart
from products.models import Product
from payments.models import Payment
from dashboard.models import InventoryLog
from .models import Order, OrderItem
from .forms import CheckoutForm


@login_required
def checkout_view(request):
    # Admin/staff cannot checkout as a customer
    if request.user.is_staff:
        messages.warning(request, "Admins cannot place orders. Please use the Admin Dashboard to manage the store.")
        return redirect('dashboard:home')

    from accounts.views import sync_user_cart_stock
    sync_user_cart_stock(request.user, request)

    cart = Cart.objects.filter(user=request.user).first()
    if not cart or not cart.items.exists():
        messages.warning(request, "Your shopping cart is empty. Add items before checking out.")
        return redirect('products:product_list')

    # Pre-check stock availability
    for item in cart.items.select_related('product'):
        if item.product.stock <= 0:
            messages.error(
                request,
                f"Sorry, {item.product.name} has no stock available. Please adjust your cart."
            )
            return redirect('cart:cart_detail')
        if item.quantity > item.product.stock:
            messages.error(
                request,
                f"Sorry, {item.product.name} only has {item.product.stock} units available. Please adjust your cart."
            )
            return redirect('cart:cart_detail')

    profile = getattr(request.user, 'profile', None)

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                # Re-verify stock inside atomic block with select_for_update
                for item in cart.items.all():
                    prod = Product.objects.select_for_update().get(id=item.product.id)
                    if prod.stock <= 0:
                        messages.error(
                            request,
                            f"Sorry, {prod.name} has no stock available."
                        )
                        return redirect('cart:cart_detail')
                    if item.quantity > prod.stock:
                        messages.error(
                            request,
                            f"Stock changed: {prod.name} has only {prod.stock} available."
                        )
                        return redirect('cart:cart_detail')

                payment_method = form.cleaned_data['payment_method']
                initial_status = Order.STATUS_CONFIRMED if payment_method == Payment.METHOD_COD else Order.STATUS_PENDING

                # Create Order
                order = Order.objects.create(
                    user=request.user,
                    full_name=form.cleaned_data['full_name'],
                    email=form.cleaned_data['email'],
                    phone=form.cleaned_data['phone'],
                    shipping_address=form.cleaned_data['shipping_address'],
                    city=form.cleaned_data['city'],
                    state=form.cleaned_data['state'],
                    postal_code=form.cleaned_data['postal_code'],
                    notes=form.cleaned_data['notes'],
                    shipping_fee=cart.get_shipping_fee,
                    total_amount=cart.get_total_price,
                    status=initial_status,
                )

                # Create OrderItems and Deduct Inventory immediately for all payment types
                for item in cart.items.select_related('product'):
                    OrderItem.objects.create(
                        order=order,
                        product=item.product,
                        product_name=f"{item.product.brand} {item.product.name}",
                        price=item.product.get_effective_price,
                        quantity=item.quantity,
                        subtotal=item.get_subtotal,
                    )
                    prod = Product.objects.select_for_update().get(id=item.product.id)
                    prev_stock = prod.stock
                    prod.stock = max(0, prod.stock - item.quantity)
                    prod.save()
                    InventoryLog.objects.create(
                        product=prod,
                        change_type='Order Deduction',
                        quantity_change=-item.quantity,
                        previous_stock=prev_stock,
                        new_stock=prod.stock,
                        notes=f"Order #{order.order_number} ({payment_method})",
                        created_by=request.user,
                    )

                # Create initial Payment record
                payment = Payment.objects.create(
                    order=order,
                    amount=order.total_amount,
                    payment_method=payment_method,
                    payment_status=Payment.STATUS_PENDING,
                )

                # Empty cart items
                cart.items.all().delete()

                if payment_method == Payment.METHOD_COD:
                    messages.success(request, f"Order #{order.order_number} placed successfully with Cash on Delivery!")
                    return redirect('orders:order_success', order_number=order.order_number)
                else:
                    # Online Payment Simulation
                    return redirect('payments:process_payment', order_number=order.order_number)
        else:
            messages.error(request, "Please fill in all required shipping and contact details correctly.")
    else:
        # Pre-fill with user and profile data
        initial_data = {
            'full_name': f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username,
            'email': request.user.email,
            'phone': profile.phone if profile else '',
            'shipping_address': profile.address if profile else '',
            'city': profile.city if profile else '',
            'state': profile.state if profile else '',
            'postal_code': profile.postal_code if profile else '',
            'payment_method': Payment.METHOD_COD,
        }
        form = CheckoutForm(initial=initial_data)

    context = {
        'form': form,
        'cart': cart,
        'items': cart.items.all(),
    }
    return render(request, 'orders/checkout.html', context)


@login_required
def order_success_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    payment = getattr(order, 'payment', None)
    context = {
        'order': order,
        'payment': payment,
    }
    return render(request, 'orders/order_success.html', context)


@login_required
def order_list_view(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    context = {
        'orders': orders,
    }
    return render(request, 'orders/order_list.html', context)


@login_required
def order_detail_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    payment = getattr(order, 'payment', None)
    context = {
        'order': order,
        'payment': payment,
    }
    return render(request, 'orders/order_detail.html', context)


@login_required
def cancel_order_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    if not order.can_cancel:
        messages.error(request, f"Order #{order.order_number} cannot be cancelled as it is already {order.status.lower()}.")
        return redirect('orders:order_detail', order_number=order.order_number)

    with transaction.atomic():
        order.status = Order.STATUS_CANCELLED
        order.save()
        if hasattr(order, 'payment'):
            order.payment.payment_status = Payment.STATUS_FAILED
            order.payment.save()

        # If items had already deducted stock, return stock
        # In our logic, stock is deducted on confirmation. If pending, check if confirmed.
        # But if cancelled, let's restore stock just in case
        for item in order.items.all():
            if item.product:
                prod = item.product
                prev_stock = prod.stock
                prod.stock += item.quantity
                prod.save()
                InventoryLog.objects.create(
                    product=prod,
                    change_type='Order Cancellation',
                    quantity_change=item.quantity,
                    previous_stock=prev_stock,
                    new_stock=prod.stock,
                    notes=f"Cancelled Order #{order.order_number}",
                    created_by=request.user,
                )

    messages.warning(request, f"Order #{order.order_number} has been cancelled.", extra_tags='delete')
    return redirect('orders:order_detail', order_number=order.order_number)
