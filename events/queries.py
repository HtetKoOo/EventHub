"""Task 3 ORM queries. Run with:  python manage.py shell < events/queries.py"""
from django.db import connection, reset_queries
from django.db.models import Count, F, Q
from events.models import Event

# 1. N+1 fix: active events with category + organizer
reset_queries()
for e in Event.objects.active_with_details():
    print(e.title, "|", e.category.name, "|", e.organizer.email, "|", e.attendee_count)
print("Queries used:", len(connection.queries))

# 2. price < 50.00 OR category slug 'web-dev'
cheap_or_webdev = Event.objects.filter(Q(price__lt=50.00) | Q(category__slug="web-dev"))
print("Cheap or web-dev:", list(cheap_or_webdev.values_list("title", flat=True)))

# 3. registered attendees exceed max_capacity
over = (Event.objects.annotate(num_attendees=Count("attendees"))
        .filter(num_attendees__gt=F("max_capacity")))
print("Over capacity:", list(over.values_list("title", "num_attendees", "max_capacity")))
