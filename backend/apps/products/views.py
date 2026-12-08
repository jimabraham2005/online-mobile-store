from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Count
from django.core.paginator import Paginator
from .models import Category, Product, Wishlist
from django.utils import timezone


def home_view(request):
    featured_products = Product.objects.filter(is_active=True, is_featured=True)[:8]
    latest_products = Product.objects.filter(is_active=True).order_by('-created_at')[:8]
    deals = Product.objects.filter(is_active=True, discount_price__isnull=False).order_by('-created_at')[:6]
    categories = Category.objects.filter(is_active=True)

    context = {
        'featured_products': featured_products,
        'latest_products': latest_products,
        'deals': deals,
        'categories': categories,
    }
    return render(request, 'products/home.html', context)


def product_list_view(request):
    products = Product.objects.filter(is_active=True)
    categories = Category.objects.filter(is_active=True)
    brands = [b[0] for b in Product.BRAND_CHOICES]

    # Filter by Category
    category_slug = request.GET.get('category')
    selected_category = None
    if category_slug:
        selected_category = get_object_or_404(Category, slug=category_slug, is_active=True)
        products = products.filter(category=selected_category)

    # Filter by Brand (sanitize empty/whitespace values)
    raw_brands = request.GET.getlist('brand')
    selected_brands = [b.strip() for b in raw_brands if b and b.strip()]
    if selected_brands:
        products = products.filter(brand__in=selected_brands)

    # Filter by Price Range
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        try:
            products = products.filter(price__gte=float(min_price))
        except ValueError:
            pass
    if max_price:
        try:
            products = products.filter(price__lte=float(max_price))
        except ValueError:
            pass

    # Filter by Availability
    in_stock_only = request.GET.get('in_stock')
    if in_stock_only == '1':
        products = products.filter(stock__gt=0)

    # Sorting
    sort = request.GET.get('sort', 'newest')
    if sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        products = products.order_by('-price')
    elif sort == 'name':
        products = products.order_by('name')
    else:
        products = products.order_by('-created_at')

    # Build brand counts and structured brand list
    brand_counts_qs = Product.objects.filter(is_active=True).values('brand').annotate(total=Count('id'))
    brand_counts_map = dict(brand_counts_qs.values_list('brand', 'total'))

    brands_data = []
    for brand_code, brand_label in Product.BRAND_CHOICES:
        count = brand_counts_map.get(brand_code, 0)
        brands_data.append({
            'name': brand_code,
            'label': brand_label,
            'count': count,
            'is_selected': brand_code in selected_brands,
        })

    # Pagination
    paginator = Paginator(products, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'categories': categories,
        'brands': brands,
        'brands_data': brands_data,
        'selected_category': selected_category,
        'selected_brands': selected_brands,
        'min_price': min_price,
        'max_price': max_price,
        'in_stock_only': in_stock_only,
        'sort': sort,
        'total_count': products.count(),
    }
    return render(request, 'products/product_list.html', context)


def category_products_view(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    products = Product.objects.filter(category=category, is_active=True)
    paginator = Paginator(products, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'category': category,
        'page_obj': page_obj,
        'total_count': products.count(),
    }
    return render(request, 'products/category_products.html', context)


def product_detail_view(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    related_products = Product.objects.filter(
        category=product.category, is_active=True
    ).exclude(id=product.id)[:4]

    context = {
        'product': product,
        'related_products': related_products,
    }
    return render(request, 'products/product_detail.html', context)


def search_view(request):
    query = request.GET.get('q', '').strip()
    products = Product.objects.filter(is_active=True)

    if query:
        search_q = (
            Q(name__icontains=query)  # type: ignore
            | Q(brand__icontains=query)  # type: ignore
            | Q(description__icontains=query)  # type: ignore
            | Q(processor__icontains=query)  # type: ignore
            | Q(category__name__icontains=query)  # type: ignore
        )  # type: ignore
        products = products.filter(search_q).distinct()
    else:
        products = Product.objects.none()

    paginator = Paginator(products, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'query': query,
        'page_obj': page_obj,
        'total_count': products.count(),
    }
    return render(request, 'products/search_results.html', context)


def wishlist_view(request):
    if not request.user.is_authenticated:
        messages.info(request, "Please log in to view your wishlist.")
        return redirect(f"{reverse('accounts:login')}?next={reverse('products:wishlist')}")

    wishlist_items = Wishlist.objects.filter(user=request.user).select_related('product')
    context = {
        'wishlist_items': wishlist_items,
    }
    return render(request, 'products/wishlist.html', context)


def toggle_wishlist_view(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    next_url = request.POST.get('next') or request.GET.get('next') or product.get_absolute_url()

    if not request.user.is_authenticated:
        login_url = f"{reverse('accounts:login')}?next={next_url}"
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'status': 'login_required',
                'message': 'Please log in to add items to your wishlist.',
                'login_url': login_url
            }, status=401)
        messages.info(request, "Please log in to add items to your wishlist.")
        return redirect(login_url)

    wishlist_item = Wishlist.objects.filter(user=request.user, product=product).first()
    if wishlist_item:
        wishlist_item.delete()
        added = False
        msg = f"{product.name} removed from your wishlist."
    else:
        Wishlist.objects.create(user=request.user, product=product)
        added = True
        msg = f"{product.name} added to your wishlist!"

    wishlist_count = Wishlist.objects.filter(user=request.user).count()

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'added': added,
            'message': msg,
            'wishlist_count': wishlist_count
        })

    if added:
        messages.success(request, msg)
    else:
        messages.warning(request, msg, extra_tags='delete')

    return redirect(next_url)


def add_to_wishlist_view(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    next_url = request.POST.get('next') or request.GET.get('next') or product.get_absolute_url()

    if not request.user.is_authenticated:
        login_url = f"{reverse('accounts:login')}?next={next_url}"
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'status': 'login_required',
                'message': 'Please log in to add items to your wishlist.',
                'login_url': login_url
            }, status=401)
        messages.info(request, "Please log in to add items to your wishlist.")
        return redirect(login_url)

    _, created = Wishlist.objects.get_or_create(user=request.user, product=product)
    if created:
        messages.success(request, f"{product.name} added to your wishlist!")
    else:
        messages.info(request, f"{product.name} is already in your wishlist.")

    return redirect(next_url)


def remove_from_wishlist_view(request, product_id):
    next_url = request.POST.get('next') or request.GET.get('next') or reverse('products:wishlist')
    if not request.user.is_authenticated:
        login_url = f"{reverse('accounts:login')}?next={next_url}"
        messages.info(request, "Please log in to manage your wishlist.")
        return redirect(login_url)

    product = get_object_or_404(Product, id=product_id)
    Wishlist.objects.filter(user=request.user, product=product).delete()
    messages.warning(request, f"'{product.name}' was removed from your wishlist.", extra_tags='delete')
    return redirect(next_url)
