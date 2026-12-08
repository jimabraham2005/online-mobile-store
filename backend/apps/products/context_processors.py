from products.models import Category, Product, Wishlist


def categories_context(request):
    categories = Category.objects.filter(is_active=True).order_by('name')
    brands = [b[0] for b in Product.BRAND_CHOICES]
    wishlist_count = 0
    user_wishlist_ids = set()

    if request.user.is_authenticated:
        wishlist_qs = Wishlist.objects.filter(user=request.user)
        wishlist_count = wishlist_qs.count()
        user_wishlist_ids = set(wishlist_qs.values_list('product_id', flat=True))

    active_brand_filters = [b.strip() for b in request.GET.getlist('brand') if b.strip()]

    return {
        'nav_categories': categories,
        'nav_brands': brands,
        'active_brand_filters': active_brand_filters,
        'wishlist_count': wishlist_count,
        'user_wishlist_ids': user_wishlist_ids,
    }
