from django.contrib import admin
from .models import Category, Event


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "organizer", "price", "max_capacity", "is_active", "start_date")
    list_filter = ("is_active", "category")
    search_fields = ("title", "description")
    list_select_related = ("category", "organizer")
    filter_horizontal = ("attendees",)
