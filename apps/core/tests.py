from django.test import TestCase
from django.urls import reverse


class LandingPageTests(TestCase):
    def test_homepage_renders_foodloop_landing_page(self):
        response = self.client.get(reverse("core:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Good food")
        self.assertContains(response, "another table.")
