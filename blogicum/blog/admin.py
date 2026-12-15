from django.contrib import admin

from .models import Category, Location, Post


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'pub_date',
        'author',
        'category',
        'location',
        'is_published',
    )
    search_fields = (
        'title',
        'text',
        'author__username',
        'category__title',
        'location__name',
    )
    list_filter = (
        'is_published',
        'pub_date',
        'category',
        'location',
    )


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'slug',
        'is_published',
        'created_at',
    )
    search_fields = (
        'title',
        'description',
        'slug',
    )
    list_filter = (
        'is_published',
        'created_at',
    )


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'is_published',
        'created_at',
    )
    search_fields = ('name',)
    list_filter = (
        'is_published',
        'created_at',
    )
