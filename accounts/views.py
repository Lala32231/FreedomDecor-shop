from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .cart import Cart
from .models import Product


def available():
    """Усі товари, які є в наявності."""
    return Product.objects.filter(is_available=True)


# ---------- Сторінки сайту ----------

def home(request):
    products = available().filter(is_new=True)[:4]
    return render(request, 'freedomdecor/home.html', {'new_products': products})


def catalog(request, tree=False):
    products = available()
    if tree:
        products = products.filter(is_tree=True)
    return render(request, 'freedomdecor/catalog.html', {
        'products': products,
        'only_tree': tree,
    })


def category_page(request, template, category, tree):
    products = available().filter(category=category)
    if tree:
        products = products.filter(is_tree=True)
    return render(request, template, {'products': products, 'only_tree': tree})


def dream(request, tree=False):
    return category_page(request, 'freedomdecor/dream.html', 'dream', tree)


def sun(request, tree=False):
    return category_page(request, 'freedomdecor/sun.html', 'sun', tree)


def jewelry(request, tree=False):
    return category_page(request, 'freedomdecor/jewelry.html', 'jewelry', tree)


# ---------- Кошик ----------

def cart_detail(request):
    cart = Cart(request)
    return render(request, 'freedomdecor/cart.html', {
        'items': cart.items(),
        'total': cart.total(),
    })


@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_available=True)
    cart = Cart(request)
    cart.add(product.id)

    # запит із JavaScript (без перезавантаження сторінки) отримує нове число
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'count': cart.count()})

    # звичайна форма: повертаємося туди, звідки додали
    next_url = request.POST.get('next', '')
    if url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect('cart')


@require_POST
def update_cart(request, product_id):
    get_object_or_404(Product, id=product_id)
    try:
        quantity = int(request.POST.get('quantity', 1))
    except ValueError:
        quantity = 1
    Cart(request).update(product_id, quantity)   # 0 або менше = видалити
    return redirect('cart')


@require_POST
def remove_from_cart(request, product_id):
    Cart(request).remove(product_id)
    return redirect('cart')
