from django.contrib import admin
from .models import Category, Product, Wishlist


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'is_active', 'created_at')  # type: ignore
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name', 'description')  # type: ignore
    list_filter = ('is_active',)  # type: ignore


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'brand', 'category', 'price', 'discount_price', 'stock', 'is_featured', 'is_active')  # type: ignore
    list_filter = ('brand', 'category', 'is_featured', 'is_active', 'created_at')  # type: ignore
    search_fields = ('name', 'brand', 'description', 'processor')  # type: ignore
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('price', 'discount_price', 'stock', 'is_featured', 'is_active')  # type: ignore


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'created_at')  # type: ignore
    search_fields = ('user__username', 'product__name')  # type: ignore
    list_filter = ('created_at',)  # type: ignore
