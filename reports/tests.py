from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

User = get_user_model()


class ReportPermissionTests(APITestCase):
    def setUp(self):
        User.objects.create_user(username="res_a", password="pass12345", role="resident")
        User.objects.create_user(username="admin_a", password="pass12345", role="admin")

    def test_resident_cannot_see_report(self):
        self.client.login(username="res_a", password="pass12345")
        response = self.client.get("/api/reports/summary/")
        self.assertEqual(response.status_code, 403)

    def test_admin_can_see_report(self):
        self.client.login(username="admin_a", password="pass12345")
        response = self.client.get("/api/reports/summary/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("total", response.json())
