from .cart import Cart
from .models import Category


def cart(request):
    """Дані для всіх сторінок: число в кошику й головні категорії для меню."""
    return {
        'cart_count': Cart(request).count(),
        'nav_categories': Category.objects.filter(parent__isnull=True),
    }
