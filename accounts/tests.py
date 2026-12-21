from django.test import TestCase


class HelpPageTests(TestCase):
    def test_help_page_is_public(self):
        response = self.client.get("/help/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Raise a ticket")
