from django.db import models


class Category(models.Model):
    """Категорія. Якщо вказана «Батьківська категорія», це підкатегорія."""

    THEME_CHOICES = [
        ('', 'Синя (як головна)'),
        ('theme-dream', 'Ніч (темна)'),
        ('theme-sun', 'День (сонячна)'),
        ('theme-jewelry', 'Нейтральна'),
    ]
    SYMBOL_CHOICES = [
        ('dream', 'Ловець снів'),
        ('sun', 'Ловець сонця'),
        ('jewel', 'Прикраса'),
        ('tree', 'Дерево життя'),
    ]

    name = models.CharField('Назва', max_length=80)
    slug = models.SlugField('Адреса (латиницею)', unique=True)
    parent = models.ForeignKey(
        'self', verbose_name='Батьківська категорія', null=True, blank=True,
        on_delete=models.CASCADE, related_name='children',
        help_text='Залиште порожнім для головної категорії',
    )
    text = models.TextField('Опис', blank=True)
    theme = models.CharField(
        'Кольорова тема', max_length=20, choices=THEME_CHOICES,
        blank=True, default='theme-jewelry',
        help_text='Тільки для головних категорій, підкатегорії беруть тему батька',
    )
    symbol = models.CharField(
        'Малюнок', max_length=10, choices=SYMBOL_CHOICES, default='jewel',
        help_text='Показується на картках, поки немає фото',
    )
    order = models.PositiveIntegerField('Порядок', default=0)

    class Meta:
        ordering = ['order', 'name']
        verbose_name = 'Категорія'
        verbose_name_plural = 'Категорії'

    def __str__(self):
        return f'{self.parent.name} → {self.name}' if self.parent else self.name

    @property
    def root(self):
        """Головна категорія (для підкатегорії це її батько)."""
        return self.parent or self

    @property
    def band_class(self):
        """css-клас кольорової смуги."""
        return {
            'theme-dream': 'dream',
            'theme-sun': 'sun-c',
            'theme-jewelry': 'jewelry',
        }.get(self.theme, 'blue')


class Size(models.Model):
    name = models.CharField('Розмір', max_length=40)
    order = models.PositiveIntegerField('Порядок', default=0)

    class Meta:
        ordering = ['order', 'name']
        verbose_name = 'Розмір'
        verbose_name_plural = 'Розміри'

    def __str__(self):
        return self.name


class Tag(models.Model):
    """Мітка для будь-яких товарів: В авто, Місяць, Дерево життя, Макраме..."""

    name = models.CharField('Назва', max_length=60)
    slug = models.SlugField('Адреса (латиницею)', unique=True)
    is_motif = models.BooleanField(
        'Мотив (показувати на головній)', default=True,
        help_text='Для міток на кшталт «Місяць», «Дерево життя»',
    )

    class Meta:
        ordering = ['name']
        verbose_name = 'Мітка'
        verbose_name_plural = 'Мітки'

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField('Назва', max_length=120)
    category = models.ForeignKey(
        Category, verbose_name='Категорія', on_delete=models.PROTECT,
        related_name='products',
        help_text='Оберіть найточнішу: підкатегорію, якщо вона є',
    )
    size = models.ForeignKey(
        Size, verbose_name='Розмір', null=True, blank=True, on_delete=models.SET_NULL,
    )
    tags = models.ManyToManyField(
        Tag, verbose_name='Мітки', blank=True,
        help_text='В авто, Місяць, Дерево життя тощо. Можна кілька',
    )
    short_description = models.CharField(
        'Короткий опис', max_length=120, blank=True,
        help_text='Наприклад: Ловець снів, 25 см',
    )
    price = models.DecimalField('Ціна, грн', max_digits=8, decimal_places=0)
    image = models.ImageField(
        'Фото', upload_to='products/', blank=True,
        help_text='Якщо фото немає, на картці буде малюнок',
    )
    is_new = models.BooleanField('Новинка (показати на головній)', default=False)
    is_available = models.BooleanField('Є в наявності', default=True)
    created = models.DateTimeField('Додано', auto_now_add=True)

    class Meta:
        ordering = ['-created']
        verbose_name = 'Товар'
        verbose_name_plural = 'Товари'

    def __str__(self):
        return self.name

    @property
    def root(self):
        return self.category.root

    @property
    def pic_class(self):
        """Колір фону картинки на картці."""
        return {'theme-dream': 'dream', 'theme-sun': 'sun'}.get(self.root.theme, 'jewelry')

    @property
    def symbol(self):
        """Який малюнок показати, поки немає фото."""
        if any(tag.slug == 'derevo-zhittya' for tag in self.tags.all()):
            return 'tree'
        return self.root.symbol
