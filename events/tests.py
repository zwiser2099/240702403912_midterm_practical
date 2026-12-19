from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Category, Event

User = get_user_model()


class EventHubTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.organizer = User.objects.create_user(
            email="org@example.com",
            password="Password123!",
        )
        self.category = Category.objects.create(
            name="Web Development",
            slug="web-dev",
        )
        self.event = Event.objects.create(
            title="Test Conference",
            category=self.category,
            organizer=self.organizer,
            price=40.00,
            max_capacity=1,
        )
        a1 = User.objects.create_user(email="a1@example.com", password="Password123!")
        a2 = User.objects.create_user(email="a2@example.com", password="Password123!")
        self.event.attendees.add(a1, a2)

    def test_orm_queries(self):
        self.assertEqual(Event.objects.active_with_details().count(), 1)
        self.assertEqual(Event.objects.under_50_or_web_dev().count(), 1)
        self.assertEqual(Event.objects.exceeding_capacity().count(), 1)

    def test_api_status_codes(self):
        self.assertEqual(self.client.get("/api/events/").status_code, 200)
        self.assertEqual(
            self.client.get("/api/events/?is_active=invalid").status_code, 400
        )
        self.assertEqual(self.client.get("/api/events/9999/").status_code, 404)
        self.assertEqual(self.client.post("/api/events/", {}).status_code, 403)