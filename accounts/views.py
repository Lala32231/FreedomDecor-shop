from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .cart import Cart
from .models import Category, Product, Size, Tag


def available():
    """Усі товари, які є в наявності."""
    return Product.objects.filter(is_available=True)


def filter_links(request, param, options):
    """Кнопки-фільтри. Клік вмикає ?param=значення, повторний клік вимикає.
    Інші вибрані фільтри зберігаються. options: список (значення, підпис)."""
    current = request.GET.get(param, '')
    links = []
    for value, label in options:
        query = request.GET.copy()
        active = current == str(value)
        if active:
            query.pop(param, None)
        else:
            query[param] = str(value)
        links.append({'label': label, 'active': active, 'url': '?' + query.urlencode()})
    return links


def home(request):
    new_products = (available().filter(is_new=True)
                    .select_related('category__parent').prefetch_related('tags')[:4])
    return render(request, 'freedomdecor/home.html', {
        'new_products': new_products,
        'motifs': Tag.objects.filter(is_motif=True),
    })


def catalog(request):
    """Єдиний каталог. Параметри в адресі: ?cat=категорія&tag=мітка&size=розмір"""
    category = Category.objects.filter(slug=request.GET.get('cat', '')).first()
    root = category.root if category else None
    base = reverse('catalog')

    products = available()
    if category:
        # товари категорії й усіх її підкатегорій
        products = products.filter(Q(category=category) | Q(category__parent=category))

    # ряд 1: головні категорії
    cat_links = [{'label': 'Усі', 'url': base, 'active': category is None}]
    cat_links += [
        {'label': c.name, 'url': f'{base}?cat={c.slug}', 'active': c == root}
        for c in Category.objects.filter(parent__isnull=True)
    ]

    # ряд 2: підкатегорії вибраної категорії
    sub_links = []
    if root and root.children.exists():
        sub_links = [{'label': 'Усі', 'url': f'{base}?cat={root.slug}', 'active': category == root}]
        sub_links += [
            {'label': c.name, 'url': f'{base}?cat={c.slug}', 'active': c == category}
            for c in root.children.all()
        ]

    # ряди 3 і 4: мітки й розміри (тільки ті, що є в цих товарах)
    tags = Tag.objects.filter(product__in=products).distinct()
    sizes = Size.objects.filter(product__in=products).distinct()
    tag_links = filter_links(request, 'tag', [(t.slug, t.name) for t in tags])
    size_links = filter_links(request, 'size', [(s.id, s.name) for s in sizes])

    tag = request.GET.get('tag')
    size = request.GET.get('size')
    if tag:
        products = products.filter(tags__slug=tag)
    if size and size.isdigit():
        products = products.filter(size_id=size)

    products = products.select_related('category__parent', 'size').prefetch_related('tags')
    return render(request, 'freedomdecor/catalog.html', {
        'products': products,
        'category': category,
        'root': root,
        'cat_links': cat_links,
        'sub_links': sub_links,
        'tag_links': tag_links,
        'size_links': size_links,
    })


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
