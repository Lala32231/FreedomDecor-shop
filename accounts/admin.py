from django.contrib import admin

from .models import Category, Product, Size, Tag


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'parent', 'theme', 'order')
    list_editable = ('order',)
    list_filter = ('parent',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Size)
class SizeAdmin(admin.ModelAdmin):
    list_display = ('name', 'order')
    list_editable = ('order',)


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_motif')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'size', 'price', 'is_new', 'is_available')
    list_editable = ('price', 'is_new', 'is_available')
    list_filter = ('category', 'size', 'tags', 'is_new', 'is_available')
    search_fields = ('name', 'short_description')
    filter_horizontal = ('tags',)
