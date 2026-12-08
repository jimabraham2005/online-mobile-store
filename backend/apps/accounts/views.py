from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError
from django.views.decorators.cache import never_cache
from .forms import CustomerRegistrationForm, CustomerProfileForm
from cart.models import Cart, CartItem


@never_cache
def register_view(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('dashboard:home')
        return redirect('products:home')

    next_url = request.GET.get('next') or request.POST.get('next') or 'products:home'

    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()
            except IntegrityError:
                form.add_error('username', 'A user with this username already exists.')
                messages.error(request, "Please correct the errors below.")
            else:
                login(request, user)
                _merge_session_cart(request, user)
                messages.success(request, f"Welcome to Online Mobile Store, {user.first_name or user.username}! Your account has been created.")
                if next_url and next_url != 'None' and next_url != 'products:home':
                    return redirect(next_url)
                return redirect('products:home')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = CustomerRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form, 'next': next_url})


@never_cache
def login_view(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('dashboard:home')
        return redirect('products:home')

    next_url = request.GET.get('next') or request.POST.get('next') or 'products:home'

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            _merge_session_cart(request, user)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            # Redirect admin/staff directly to dashboard
            if user.is_staff:
                return redirect('dashboard:home')
            if next_url and next_url != 'None':
                return redirect(next_url)
            return redirect('products:home')
        else:
            messages.error(request, "Invalid username or password. Please try again.")
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form, 'next': next_url})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect('products:home')


@login_required
def profile_view(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = CustomerProfileForm(request.POST, instance=profile, user=request.user)
        if form.is_valid():
            # Update user fields
            request.user.first_name = form.cleaned_data['first_name']
            request.user.last_name = form.cleaned_data['last_name']
            request.user.email = form.cleaned_data['email']
            request.user.save()
            form.save()
            messages.success(request, "Your profile has been updated successfully.")
            return redirect('accounts:profile')
    else:
        form = CustomerProfileForm(instance=profile, user=request.user)

    recent_orders = request.user.orders.all()[:5]
    total_orders = request.user.orders.count()

    context = {
        'form': form,
        'profile': profile,
        'recent_orders': recent_orders,
        'total_orders': total_orders,
    }
    return render(request, 'accounts/profile.html', context)


def sync_user_cart_stock(user, request=None):
    """
    Validates all items in user's cart against current product inventory.
    - If a product has no stock (stock <= 0) or is inactive, removes it and warns user.
    - If product stock is less than cart quantity, adjusts quantity to available stock.
    """
    if not user or not user.is_authenticated or user.is_staff:
        return

    user_cart = Cart.objects.filter(user=user).first()
    if not user_cart or not user_cart.items.exists():
        return

    removed_items = []
    adjusted_items = []

    for item in list(user_cart.items.select_related('product').all()):
        prod = item.product
        if not prod or not prod.is_active or prod.stock <= 0:
            removed_items.append(prod.name if prod else "Item")
            item.delete()
        elif item.quantity > prod.stock:
            adjusted_items.append((prod.name, prod.stock))
            item.quantity = prod.stock
            item.save()

    if request:
        for name in removed_items:
            messages.warning(
                request,
                f"'{name}' in your cart has no stock available and was removed from your cart."
            )
        for name, new_stock in adjusted_items:
            messages.info(
                request,
                f"Quantity for '{name}' was updated to {new_stock} to match currently available stock."
            )


def _merge_session_cart(request, user):
    """Transfer items from session cart to user cart upon login/register, ensuring stock limits."""
    session_key = request.session.session_key
    if session_key:
        session_cart = Cart.objects.filter(session_key=session_key).first()
        if session_cart and session_cart.items.exists():
            user_cart, _ = Cart.objects.get_or_create(user=user)
            for item in session_cart.items.select_related('product').all():
                prod = item.product
                if not prod or not prod.is_active or prod.stock <= 0:
                    continue  # Do not transfer items with no stock

                existing_item = user_cart.items.filter(product=prod).first()
                if existing_item:
                    new_qty = existing_item.quantity + item.quantity
                    if new_qty > prod.stock:
                        new_qty = prod.stock
                    existing_item.quantity = new_qty
                    existing_item.save()
                else:
                    item.cart = user_cart
                    if item.quantity > prod.stock:
                        item.quantity = prod.stock
                    item.save()
            session_cart.delete()

    # Always synchronize user's cart against live stock on login
    sync_user_cart_stock(user, request)
