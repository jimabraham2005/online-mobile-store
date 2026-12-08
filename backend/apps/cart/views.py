from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib import messages
from django.http import JsonResponse
from products.models import Product
from .models import Cart, CartItem


def _get_cart(request):
    if not request.user.is_authenticated:
        return None
    cart, _ = Cart.objects.get_or_create(user=request.user)
    return cart


def cart_detail_view(request):
    if not request.user.is_authenticated:
        messages.info(request, "Please log in to view your shopping cart.")
        return redirect(f"{reverse('accounts:login')}?next={reverse('cart:cart_detail')}")

    # Admin/staff cannot use the customer cart
    if request.user.is_staff:
        messages.warning(request, "Admins cannot use the shopping cart. Use the Admin Dashboard to manage the store.")
        return redirect('dashboard:home')

    from accounts.views import sync_user_cart_stock
    sync_user_cart_stock(request.user, request)

    cart = _get_cart(request)
    items = cart.items.select_related('product').all() if cart else []
    has_out_of_stock = any(item.product.stock <= 0 or item.quantity > item.product.stock for item in items)
    context = {
        'cart': cart,
        'items': items,
        'has_out_of_stock': has_out_of_stock,
    }
    return render(request, 'cart/cart.html', context)


def add_to_cart_view(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    next_url = request.POST.get('next') or request.GET.get('next') or product.get_absolute_url()

    if not request.user.is_authenticated:
        login_url = f"{reverse('accounts:login')}?next={next_url}"
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'status': 'login_required',
                'message': 'Please log in to add items to your cart.',
                'login_url': login_url
            }, status=401)
        messages.info(request, "Please log in to add items to your cart.")
        return redirect(login_url)

    # Admin/staff cannot add to cart
    if request.user.is_staff:
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'status': 'error', 'message': 'Admins cannot add items to cart.'}, status=403)
        messages.warning(request, "Admins cannot add items to cart. Please use the Admin Dashboard.")
        return redirect('dashboard:home')

    if product.stock <= 0:
        cart = _get_cart(request)
        if cart:
            CartItem.objects.filter(cart=cart, product=product).delete()
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'status': 'error', 'message': f"Sorry, {product.name} has no stock available."})
        messages.error(request, f"Sorry, {product.name} has no stock available.")
        return redirect(product.get_absolute_url())

    cart = _get_cart(request)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)

    try:
        requested_qty = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        requested_qty = 1

    if not created:
        new_quantity = cart_item.quantity + requested_qty
        if new_quantity > product.stock:
            cart_item.quantity = product.stock
            cart_item.save()
            msg = f"Only {product.stock} units available in stock. Cart updated to maximum available."
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'warning', 'message': msg, 'cart_count': cart.get_total_quantity})
            messages.warning(request, msg)
            return redirect('cart:cart_detail')
        else:
            cart_item.quantity = new_quantity
            cart_item.save()
    else:
        if requested_qty > product.stock:
            cart_item.quantity = product.stock
            cart_item.save()
            messages.warning(request, f"Only {product.stock} units available in stock.")
        else:
            cart_item.quantity = requested_qty
            cart_item.save()

    msg = f"{product.name} has been added to your cart."
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'message': msg,
            'cart_count': cart.get_total_quantity,
        })

    messages.success(request, msg)
    next_url = request.POST.get('next') or request.GET.get('next')
    if next_url:
        return redirect(next_url)
    return redirect('cart:cart_detail')


def update_cart_item_view(request, item_id):
    if not request.user.is_authenticated:
        messages.info(request, "Please log in to manage your cart.")
        return redirect(f"{reverse('accounts:login')}?next={reverse('cart:cart_detail')}")

    # Admin/staff cannot modify cart
    if request.user.is_staff:
        messages.warning(request, "Admins cannot modify cart items.")
        return redirect('dashboard:home')

    cart = _get_cart(request)
    item = get_object_or_404(CartItem, id=item_id, cart=cart)

    action = request.POST.get('action')
    try:
        new_qty = int(request.POST.get('quantity', item.quantity))
    except (ValueError, TypeError):
        new_qty = item.quantity

    if action == 'increase':
        new_qty = item.quantity + 1
    elif action == 'decrease':
        new_qty = item.quantity - 1

    if new_qty <= 0:
        item.delete()
        messages.warning(request, f"'{item.product.name}' was removed from your cart.", extra_tags='delete')
    elif new_qty > item.product.stock:
        item.quantity = item.product.stock
        item.save()
        messages.warning(request, f"Cannot add more than {item.product.stock} units of {item.product.name}.")
    else:
        item.quantity = new_qty
        item.save()
        messages.success(request, f"Updated quantity for {item.product.name}.")

    return redirect('cart:cart_detail')


def remove_cart_item_view(request, item_id):
    if not request.user.is_authenticated:
        messages.info(request, "Please log in to manage your cart.")
        return redirect(f"{reverse('accounts:login')}?next={reverse('cart:cart_detail')}")

    # Admin/staff cannot modify cart
    if request.user.is_staff:
        messages.warning(request, "Admins cannot remove cart items.")
        return redirect('dashboard:home')

    cart = _get_cart(request)
    item = get_object_or_404(CartItem, id=item_id, cart=cart)
    product_name = item.product.name
    item.delete()
    messages.warning(request, f"'{product_name}' was removed from your cart.", extra_tags='delete')
    return redirect('cart:cart_detail')
