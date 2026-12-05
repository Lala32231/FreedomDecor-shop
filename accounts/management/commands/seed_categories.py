from django.core.management.base import BaseCommand

from ...models import Category, Size, Tag

# (назва, адреса, тема, малюнок, опис, [підкатегорії: (назва, адреса)])
CATEGORIES = [
    ('Ловці снів', 'lovci-snov', 'theme-dream', 'dream',
     'Нічна колекція: нитки, пір’я та бісер для спокійного сну.',
     [('Класичний', 'klasychnyi'), ('Макраме', 'makrame'), ('Бохо', 'boho')]),
    ('Ловці сонця', 'lovci-sontsya', 'theme-sun', 'sun',
     'Денна колекція: скляні підвіски й промені, що ловлять світло з вікна.',
     [('Об’ємний', 'obiemnyi'), ('Плаский', 'plaskyi')]),
    ('Прикраси', 'prykrasy', 'theme-jewelry', 'jewel',
     'Сережки, кулони та інші маленькі речі ручної роботи на кожен день.',
     [('Сережки', 'serezhky'), ('Моно-сережки', 'mono-serezhky'),
      ('Приколки-пряді', 'prykolky-pryadi'), ('Кулони', 'kulony'),
      ('Пов’язки на волосся', 'povyazky'), ('Тримачі для окулярів', 'trymachi-okulyariv'),
      ('Браслети', 'braslety')]),
    ('Різдвяний декор', 'rizdvyanyi-dekor', 'theme-jewelry', 'tree',
     'Святкові прикраси на ялинку й для дому.',
     [('Прикраси на ялинку', 'na-yalynku'), ('Для дому', 'dlya-domu')]),
    ('Набір «Збери сам»', 'zbery-sam', 'theme-jewelry', 'dream',
     'Усе потрібне, щоб зробити власний виріб.', []),
    ('Мобіль', 'mobil', 'theme-jewelry', 'dream', '', []),
    ('Мобіус', 'mobius', 'theme-jewelry', 'sun', '', []),
    ('Пісня вітру', 'pisnya-vitru', 'theme-jewelry', 'sun', '', []),
]

# (назва, адреса, чи мотив)
TAGS = [
    ('В авто', 'v-avto', True),
    ('Місяць', 'misyats', True),
    ('Дерево життя', 'derevo-zhittya', True),
    ('Макраме', 'makrame-material', False),
    ('Кришталеві', 'kryshtalevi', False),
]

SIZES = ['15 см', '18 см', '25 см', 'Великий']


class Command(BaseCommand):
    help = 'Створює категорії, підкатегорії, мітки й розміри (можна запускати повторно)'

    def handle(self, *args, **options):
        for i, (name, slug, theme, symbol, text, children) in enumerate(CATEGORIES, start=1):
            order = i * 10
            parent, _ = Category.objects.get_or_create(slug=slug, defaults={
                'name': name, 'theme': theme, 'symbol': symbol, 'text': text, 'order': order,
            })
            for j, (child_name, child_slug) in enumerate(children, start=1):
                Category.objects.get_or_create(slug=child_slug, defaults={
                    'name': child_name, 'parent': parent, 'order': order + j,
                })

        for name, slug, is_motif in TAGS:
            Tag.objects.get_or_create(slug=slug, defaults={'name': name, 'is_motif': is_motif})

        for order, name in enumerate(SIZES, start=1):
            Size.objects.get_or_create(name=name, defaults={'order': order})

        self.stdout.write(self.style.SUCCESS('Готово: категорії, мітки й розміри створені'))
