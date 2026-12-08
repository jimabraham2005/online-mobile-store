from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Sum, Count, Q
from django.db import transaction

from products.models import Product, Category
from orders.models import Order, OrderItem
from payments.models import Payment
from .models import InventoryLog
from .forms import ProductForm, CategoryForm, RestockForm, OrderStatusUpdateForm


def is_admin_or_staff(user):
    return user.is_authenticated and user.is_staff


@user_passes_test(is_admin_or_staff, login_url='accounts:login')
def dashboard_home_view(request):
    total_products = Product.objects.count()
    total_customers = User.objects.filter(is_staff=False).count()
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(status=Order.STATUS_PENDING).count()
    delivered_orders = Order.objects.filter(status=Order.STATUS_DELIVERED).count()

    total_sales = Order.objects.exclude(status=Order.STATUS_CANCELLED).aggregate(
        total=Sum('total_amount')
    )['total'] or Decimal('0.00')

    recent_orders = Order.objects.select_related('user').order_by('-created_at')[:7]
    low_stock_products = Product.objects.filter(stock__lte=5).order_by('stock')[:6]

    # Top selling products
    top_selling = OrderItem.objects.filter(
        order__status__in=[Order.STATUS_CONFIRMED, Order.STATUS_PROCESSING, Order.STATUS_SHIPPED, Order.STATUS_DELIVERED]
    ).values('product_name').annotate(
        units_sold=Sum('quantity'),
        revenue=Sum('subtotal')
    ).order_by('-units_sold')[:5]

    context = {
        'total_products': total_products,
        'total_customers': total_customers,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'delivered_orders': delivered_orders,
        'total_sales': total_sales,
        'recent_orders': recent_orders,
        'low_stock_products': low_stock_products,
        'top_selling': top_selling,
    }
    return render(request, 'dashboard/dashboard.html', context)


# ==================== PRODUCT MANAGEMENT ====================

@user_passes_test(is_admin_or_staff, login_url='accounts:login')
def product_list_admin_view(request):
    query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category')
    stock_status = request.GET.get('stock')

    products = Product.objects.all().select_related('category')

    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(brand__icontains=query)
        )
    if category_id:
        products = products.filter(category_id=category_id)
    if stock_status == 'out':
        products = products.filter(stock=0)
    elif stock_status == 'low':
        products = products.filter(stock__gt=0, stock__lte=5)

    categories = Category.objects.all()

    context = {
        'products': products,
        'categories': categories,
        'query': query,
        'selected_category': category_id,
        'selected_stock': stock_status,
    }
    return render(request, 'dashboard/products.html', context)


@user_passes_test(is_admin_or_staff, login_url='accounts:login')
def product_add_view(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            # Initial stock log
            if product.stock > 0:
                InventoryLog.objects.create(
                    product=product,
                    change_type='Restock',
                    quantity_change=product.stock,
                    previous_stock=0,
                    new_stock=product.stock,
                    notes="Initial stock upon product creation",
                    created_by=request.user,
                )
            messages.success(request, f"Product '{product.name}' was added successfully.")
            return redirect('dashboard:products')
        else:
            messages.error(request, "Please correct the form errors.")
    else:
        form = ProductForm()

    return render(request, 'dashboard/product_form.html', {'form': form, 'title': 'Add New Smartphone'})


@user_passes_test(is_admin_or_staff, login_url='accounts:login')
def product_edit_view(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    prev_stock = product.stock

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            updated_product = form.save()
            # If stock manually changed in edit form
            if updated_product.stock != prev_stock:
                diff = updated_product.stock - prev_stock
                InventoryLog.objects.create(
                    product=updated_product,
                    change_type='Adjustment',
                    quantity_change=diff,
                    previous_stock=prev_stock,
                    new_stock=updated_product.stock,
                    notes="Manual stock update via Edit Product",
                    created_by=request.user,
                )
            messages.success(request, f"Product '{updated_product.name}' updated successfully.")
            return redirect('dashboard:products')
    else:
        form = ProductForm(instance=product)

    return render(request, 'dashboard/product_form.html', {
        'form': form,
        'product': product,
        'title': f"Edit {product.brand} {product.name}"
    })


@user_passes_test(is_admin_or_staff, login_url='accounts:login')
def product_delete_view(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        name = product.name
        product.delete()
        messages.warning(request, f"Product '{name}' has been permanently deleted.", extra_tags='delete')
        return redirect('dashboard:products')
    return render(request, 'dashboard/product_confirm_delete.html', {'product': product})


# ==================== CATEGORY MANAGEMENT ====================

@user_passes_test(is_admin_or_staff, login_url='accounts:login')
def category_list_admin_view(request):
    categories = Category.objects.annotate(product_count=Count('products')).all()

    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "New category created successfully.")
            return redirect('dashboard:categories')
    else:
        form = CategoryForm()

    return render(request, 'dashboard/categories.html', {'categories': categories, 'form': form})


@user_passes_test(is_admin_or_staff, login_url='accounts:login')
def category_edit_view(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, f"Category '{category.name}' updated.")
            return redirect('dashboard:categories')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'dashboard/category_form.html', {'form': form, 'category': category})


@user_passes_test(is_admin_or_staff, login_url='accounts:login')
def category_delete_view(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    if request.method == 'POST':
        name = category.name
        category.delete()
        messages.warning(request, f"Category '{name}' was permanently deleted.", extra_tags='delete')
        return redirect('dashboard:categories')
    return render(request, 'dashboard/category_confirm_delete.html', {'category': category})


# ==================== INVENTORY MANAGEMENT ====================

@user_passes_test(is_admin_or_staff, login_url='accounts:login')
def inventory_admin_view(request):
    products = Product.objects.all().order_by('stock')
    recent_logs = InventoryLog.objects.select_related('product', 'created_by')[:20]
    restock_form = RestockForm()

    context = {
        'products': products,
        'recent_logs': recent_logs,
        'restock_form': restock_form,
    }
    return render(request, 'dashboard/inventory.html', context)


@user_passes_test(is_admin_or_staff, login_url='accounts:login')
def restock_product_view(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        form = RestockForm(request.POST)
        if form.is_valid():
            qty = form.cleaned_data['quantity']
            notes = form.cleaned_data['notes']
            prev_stock = product.stock
            product.stock += qty
            product.save()

            InventoryLog.objects.create(
                product=product,
                change_type='Restock',
                quantity_change=qty,
                previous_stock=prev_stock,
                new_stock=product.stock,
                notes=notes or "Restocked via Inventory Manager",
                created_by=request.user,
            )
            messages.success(request, f"Added {qty} units to {product.brand} {product.name}. New stock: {product.stock}.")
    return redirect('dashboard:inventory')


# ==================== CUSTOMER MANAGEMENT ====================

@user_passes_test(is_admin_or_staff, login_url='accounts:login')
def customer_list_admin_view(request):
    query = request.GET.get('q', '').strip()
    customers = User.objects.filter(is_staff=False).select_related('profile').annotate(
        order_count=Count('orders'),
        total_spend=Sum('orders__total_amount', filter=~Q(orders__status=Order.STATUS_CANCELLED))
    ).order_by('-date_joined')

    if query:
        customers = customers.filter(
            Q(username__icontains=query) |
            Q(email__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)
        )

    context = {
        'customers': customers,
        'query': query,
    }
    return render(request, 'dashboard/customers.html', context)


# ==================== ORDER MANAGEMENT ====================

@user_passes_test(is_admin_or_staff, login_url='accounts:login')
def order_list_admin_view(request):
    status_filter = request.GET.get('status')
    query = request.GET.get('q', '').strip()

    orders = Order.objects.select_related('user', 'payment').all().order_by('-created_at')

    if status_filter:
        orders = orders.filter(status=status_filter)
    if query:
        orders = orders.filter(
            Q(order_number__icontains=query) |
            Q(full_name__icontains=query) |
            Q(user__username__icontains=query) |
            Q(phone__icontains=query)
        )

    context = {
        'orders': orders,
        'status_filter': status_filter,
        'query': query,
        'status_choices': Order.STATUS_CHOICES,
    }
    return render(request, 'dashboard/orders.html', context)


@user_passes_test(is_admin_or_staff, login_url='accounts:login')
def order_detail_admin_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    payment = getattr(order, 'payment', None)

    if request.method == 'POST':
        form = OrderStatusUpdateForm(request.POST, instance=order)
        if form.is_valid():
            old_status = order.status
            updated_order = form.save()

            # If order changed to Cancelled from confirmed/pending, return inventory
            if updated_order.status == Order.STATUS_CANCELLED and old_status != Order.STATUS_CANCELLED:
                for item in updated_order.items.all():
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
                            notes=f"Cancelled by Admin for Order #{updated_order.order_number}",
                            created_by=request.user,
                        )

            messages.success(request, f"Order status updated to {updated_order.status}.")
            return redirect('dashboard:order_detail', order_number=order.order_number)
    else:
        form = OrderStatusUpdateForm(instance=order)

    context = {
        'order': order,
        'payment': payment,
        'form': form,
    }
    return render(request, 'dashboard/order_detail.html', context)


# ==================== SALES INFORMATION ====================

@user_passes_test(is_admin_or_staff, login_url='accounts:login')
def sales_analytics_view(request):
    total_revenue = Order.objects.exclude(status=Order.STATUS_CANCELLED).aggregate(
        total=Sum('total_amount')
    )['total'] or Decimal('0.00')

    delivered_revenue = Order.objects.filter(status=Order.STATUS_DELIVERED).aggregate(
        total=Sum('total_amount')
    )['total'] or Decimal('0.00')

    orders_by_status = Order.objects.values('status').annotate(count=Count('id')).order_by('-count')

    top_brands = OrderItem.objects.filter(
        order__status__in=[Order.STATUS_CONFIRMED, Order.STATUS_PROCESSING, Order.STATUS_SHIPPED, Order.STATUS_DELIVERED]
    ).values('product__brand').annotate(
        total_units=Sum('quantity'),
        total_sales=Sum('subtotal')
    ).order_by('-total_sales')[:6]

    context = {
        'total_revenue': total_revenue,
        'delivered_revenue': delivered_revenue,
        'orders_by_status': orders_by_status,
        'top_brands': top_brands,
    }
    return render(request, 'dashboard/sales.html', context)
