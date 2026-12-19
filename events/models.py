from django.conf import settings
from django.db import models
from django.db.models import Count, F, Q


class EventQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)

    def with_details(self):
        """Fixes N+1: JOIN category & organizer, prefetch attendees in 1 extra query."""
        return (self.select_related("category", "organizer")
                    .prefetch_related("attendees")
                    .annotate(attendee_count=Count("attendees", distinct=True))
                    .order_by("start_date", "id"))

    def cheap_or_webdev(self):
        """price < 50.00 OR category slug == 'web-dev' (Q objects)."""
        return self.filter(Q(price__lt=50.00) | Q(category__slug="web-dev"))

    def over_capacity(self):
        """Registered attendees exceed max_capacity (F expression)."""
        return (self.annotate(num_attendees=Count("attendees", distinct=True))
                    .filter(num_attendees__gt=F("max_capacity")))


class EventManager(models.Manager):
    def get_queryset(self):
        return EventQuerySet(self.model, using=self._db)

    def active_with_details(self):
        return self.get_queryset().active().with_details()

    def cheap_or_webdev(self):
        return self.get_queryset().cheap_or_webdev()

    def over_capacity(self):
        return self.get_queryset().over_capacity()


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="events")
    organizer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                  related_name="organized_events")
    attendees = models.ManyToManyField(settings.AUTH_USER_MODEL, blank=True,
                                       related_name="registered_events")
    location = models.CharField(max_length=255, blank=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    max_capacity = models.PositiveIntegerField(default=100)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = EventManager()

    class Meta:
        ordering = ["start_date"]
        indexes = [models.Index(fields=["is_active", "start_date"])]

    def __str__(self):
        return self.title
