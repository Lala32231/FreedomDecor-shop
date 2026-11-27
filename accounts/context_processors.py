from .cart import Cart


def cart(request):
    """Додає cart_count в усі шаблони (для числа в шапці)."""
    return {'cart_count': Cart(request).count()}
