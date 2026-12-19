from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from .models import Category, Event

User = get_user_model()


class EventHubTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="org@eventhub.com", password="Pass1234!")
        self.other = User.objects.create_user(email="other@eventhub.com", password="Pass1234!")
        self.web = Category.objects.create(name="Web Development", slug="web-dev")
        self.ai = Category.objects.create(name="AI", slug="ai")
        now = timezone.now()
        self.e1 = Event.objects.create(title="Django Summit", category=self.web, organizer=self.user,
                                       start_date=now, end_date=now + timedelta(hours=3),
                                       price=120, max_capacity=1)
        self.e2 = Event.objects.create(title="AI Meetup", category=self.ai, organizer=self.user,
                                       start_date=now, end_date=now + timedelta(hours=2), price=20)
        self.e3 = Event.objects.create(title="ML Gala", category=self.ai, organizer=self.other,
                                       start_date=now, end_date=now + timedelta(hours=2), price=300)
        self.e1.attendees.add(self.user, self.other)          # 2 > capacity 1
        self.token = Token.objects.create(user=self.user)

    def auth(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")

    # ---- Task 2 ----
    def test_email_login(self):
        r = self.client.post("/api/auth/register/", {"email": "new@x.com", "password": "Secret123!"})
        self.assertEqual(r.status_code, 201)
        r = self.client.post("/api/auth/login/", {"username": "new@x.com", "password": "Secret123!"})
        self.assertEqual(r.status_code, 200)
        self.assertIn("token", r.data)

    # ---- Task 3 ----
    def test_no_n_plus_one(self):
        with CaptureQueriesContext(connection) as ctx:
            for e in Event.objects.active_with_details():
                _ = (e.category.name, e.organizer.email, list(e.attendees.all()))
        self.assertEqual(len(ctx), 2)   # 1 JOIN query + 1 prefetch

    def test_q_and_f(self):
        self.assertEqual(set(Event.objects.cheap_or_webdev()), {self.e1, self.e2})
        self.assertEqual(list(Event.objects.over_capacity()), [self.e1])

    # ---- Task 4 / 5 ----
    def test_crud_status_codes(self):
        self.assertEqual(self.client.get("/api/events/").status_code, 200)
        self.assertEqual(self.client.get("/api/events/9999/").status_code, 404)
        self.assertEqual(self.client.post("/api/events/", {}).status_code, 401)
        self.auth()
        payload = {"title": "New", "category_id": self.web.id, "price": "10.00",
                   "start_date": "2027-01-01T09:00:00Z", "end_date": "2027-01-01T12:00:00Z"}
        r = self.client.post("/api/events/", payload)
        self.assertEqual(r.status_code, 201)
        eid = r.data["id"]
        self.assertEqual(self.client.post("/api/events/", {"title": ""}).status_code, 400)
        self.assertEqual(self.client.patch(f"/api/events/{eid}/", {"price": "15.00"}).status_code, 200)
        self.assertEqual(self.client.patch(f"/api/events/{self.e3.id}/", {"price": "1"}).status_code, 403)
        self.assertEqual(self.client.delete(f"/api/events/{eid}/").status_code, 204)

    def test_filtering(self):
        r = self.client.get("/api/events/?category=web-dev")
        self.assertEqual(r.data["count"], 1)
        r = self.client.get("/api/events/?max_price=50")
        self.assertEqual(r.data["count"], 1)
        self.assertEqual(len(self.client.get("/api/events/over-capacity/").data), 1)
