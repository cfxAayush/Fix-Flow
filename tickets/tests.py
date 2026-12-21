from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import Category, Ticket

User = get_user_model()


class TicketPermissionTests(APITestCase):
    def setUp(self):
        self.resident_a = User.objects.create_user(
            username="res_a", password="pass12345", role="resident"
        )
        self.resident_b = User.objects.create_user(
            username="res_b", password="pass12345", role="resident"
        )
        self.category = Category.objects.create(name="Plumbing")
        self.ticket = Ticket.objects.create(
            title="Tap leak",
            description="Kitchen tap",
            category=self.category,
            created_by=self.resident_a,
        )

    def test_resident_cannot_see_other_residents_ticket(self):
        self.client.login(username="res_b", password="pass12345")
        response = self.client.get(f"/api/tickets/{self.ticket.id}/")
        self.assertEqual(response.status_code, 404)


class TicketWorkflowTests(APITestCase):
    def setUp(self):
        self.resident = User.objects.create_user(
            username="res_a", password="pass12345", role="resident"
        )
        self.staff = User.objects.create_user(
            username="staff_a", password="pass12345", role="staff"
        )
        self.category = Category.objects.create(name="Plumbing")
        self.ticket = Ticket.objects.create(
            title="Tap leak",
            description="Kitchen tap",
            category=self.category,
            created_by=self.resident,
            assigned_to=self.staff,
            status=Ticket.Status.IN_PROGRESS,
        )

    def change_status(self, payload):
        self.client.login(username="staff_a", password="pass12345")
        return self.client.post(
            f"/api/tickets/{self.ticket.id}/status/", payload, format="json"
        )

    def test_resolve_requires_note(self):
        response = self.change_status({"status": "resolved"})

        self.assertEqual(response.status_code, 400)
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, Ticket.Status.IN_PROGRESS)

    def test_resolve_with_note_works(self):
        response = self.change_status(
            {"status": "resolved", "resolution_note": "Washer replaced"}
        )

        self.assertEqual(response.status_code, 200)
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, Ticket.Status.RESOLVED)
        self.assertIsNotNone(self.ticket.resolved_at)

    def test_status_cannot_skip_steps(self):
        self.ticket.status = Ticket.Status.ASSIGNED
        self.ticket.save()

        response = self.change_status(
            {"status": "resolved", "resolution_note": "Skipping"}
        )

        self.assertEqual(response.status_code, 400)
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, Ticket.Status.ASSIGNED)


class TicketRatingTests(APITestCase):
    def setUp(self):
        self.resident = User.objects.create_user(
            username="res_a", password="pass12345", role="resident"
        )
        self.category = Category.objects.create(name="Plumbing")
        self.ticket = Ticket.objects.create(
            title="Tap leak",
            description="Kitchen tap",
            category=self.category,
            created_by=self.resident,
            status=Ticket.Status.RESOLVED,
        )
        self.client.login(username="res_a", password="pass12345")

    def rate(self, score):
        return self.client.post(
            f"/api/tickets/{self.ticket.id}/rate/", {"score": score}, format="json"
        )

    def test_ticket_can_be_rated_only_once(self):
        self.assertEqual(self.rate(5).status_code, 201)
        self.assertEqual(self.rate(4).status_code, 400)

    def test_unresolved_ticket_cannot_be_rated(self):
        self.ticket.status = Ticket.Status.OPEN
        self.ticket.save()

        self.assertEqual(self.rate(5).status_code, 400)


class AnnouncementPermissionTests(APITestCase):
    def setUp(self):
        User.objects.create_user(username="res_a", password="pass12345", role="resident")
        User.objects.create_user(username="staff_a", password="pass12345", role="staff")
        self.payload = {"title": "Water cut", "body": "10 AM to 12 PM"}

    def test_resident_cannot_post_announcement(self):
        self.client.login(username="res_a", password="pass12345")
        response = self.client.post("/api/announcements/", self.payload, format="json")
        self.assertEqual(response.status_code, 403)

    def test_staff_can_post_announcement(self):
        self.client.login(username="staff_a", password="pass12345")
        response = self.client.post("/api/announcements/", self.payload, format="json")
        self.assertEqual(response.status_code, 201)
