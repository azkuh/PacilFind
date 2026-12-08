from django.test import TestCase
from django.urls import reverse


class LandingPageTests(TestCase):
    def test_landing_page_renders_dummy_items(self):
        response = self.client.get(reverse("core:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "PacilFind")
        self.assertContains(response, "Tumbler Corkcicle Hitam")
        self.assertContains(response, "KTM &amp; Berkas KRS")
        self.assertContains(response, "Charger Laptop Type-C")
