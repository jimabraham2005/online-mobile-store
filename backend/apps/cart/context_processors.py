from cart.models import Cart


def cart_context(request):
    cart = None
    cart_count = 0
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
        if cart:
            cart_count = cart.get_total_quantity

    return {
        'cart_obj': cart,
        'cart_count': cart_count,
    }
