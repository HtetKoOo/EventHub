from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from events.models import Category, Event

User = get_user_model()


class Command(BaseCommand):
    help = "Seed sample categories, users and events"

    def handle(self, *args, **options):
        org, _ = User.objects.get_or_create(email="organizer@eventhub.com")
        org.set_password("Pass1234!"); org.save()
        users = []
        for i in range(1, 4):
            u, _ = User.objects.get_or_create(email=f"attendee{i}@eventhub.com")
            u.set_password("Pass1234!"); u.save(); users.append(u)

        web, _ = Category.objects.get_or_create(slug="web-dev", defaults={"name": "Web Development"})
        ai, _ = Category.objects.get_or_create(slug="ai-ml", defaults={"name": "AI & Machine Learning"})
        mob, _ = Category.objects.get_or_create(slug="mobile", defaults={"name": "Mobile"})

        now = timezone.now()
        data = [
            ("DjangoCon Asia", web, 120, 200),
            ("React Native Day", mob, 35, 50),
            ("AI Summit Bangkok", ai, 250, 2),     # will be over capacity
            ("Free Python Webinar", ai, 0, 500),
        ]
        for i, (title, cat, price, cap) in enumerate(data):
            e, _ = Event.objects.get_or_create(title=title, defaults=dict(
                category=cat, organizer=org, price=price, max_capacity=cap,
                location="Bangkok", start_date=now + timedelta(days=10 + i),
                end_date=now + timedelta(days=10 + i, hours=4)))
            if title == "AI Summit Bangkok":
                e.attendees.add(*users)
        self.stdout.write(self.style.SUCCESS("Seed data created."))
