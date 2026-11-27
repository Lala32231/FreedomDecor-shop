from .models import Product


class Cart:
    """Кошик у сесії: словник {id_товару: кількість}. Реєстрація не потрібна."""

    MAX_QUANTITY = 99

    def __init__(self, request):
        self.session = request.session
        self.data = self.session.setdefault('cart', {})

    def save(self):
        self.session.modified = True

    def add(self, product_id, quantity=1):
        key = str(product_id)
        self.data[key] = min(self.data.get(key, 0) + quantity, self.MAX_QUANTITY)
        self.save()

    def update(self, product_id, quantity):
        key = str(product_id)
        if quantity <= 0:
            self.data.pop(key, None)
        else:
            self.data[key] = min(quantity, self.MAX_QUANTITY)
        self.save()

    def remove(self, product_id):
        self.data.pop(str(product_id), None)
        self.save()

    def clear(self):
        self.session['cart'] = {}
        self.save()

    def count(self):
        """Скільки штук усього (число в шапці)."""
        return sum(self.data.values())

    def items(self):
        """Список позицій: товар, кількість, сума за позицію."""
        products = Product.objects.filter(id__in=self.data.keys(), is_available=True)
        result = []
        for product in products:
            quantity = self.data[str(product.id)]
            result.append({
                'product': product,
                'quantity': quantity,
                'subtotal': product.price * quantity,
            })
        return result

    def total(self):
        return sum(item['subtotal'] for item in self.items())
