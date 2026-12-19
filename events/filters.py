import django_filters
from .models import Event


class EventFilter(django_filters.FilterSet):
    category = django_filters.CharFilter(field_name="category__slug")
    min_price = django_filters.NumberFilter(field_name="price", lookup_expr="gte")
    max_price = django_filters.NumberFilter(field_name="price", lookup_expr="lte")
    start_after = django_filters.DateTimeFilter(field_name="start_date", lookup_expr="gte")
    start_before = django_filters.DateTimeFilter(field_name="start_date", lookup_expr="lte")

    class Meta:
        model = Event
        fields = ["category", "min_price", "max_price", "start_after", "start_before", "is_active"]
