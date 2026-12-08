import io
import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import ItemReport


def _make_test_image(name="test.png"):
    buf = io.BytesIO()
    Image.new("RGB", (10, 10), color="blue").save(buf, format="PNG")
    return SimpleUploadedFile(name, buf.getvalue(), content_type="image/png")


class LandingPageTests(TestCase):
    def test_landing_page_renders_dummy_items_and_cta_links(self):
        response = self.client.get(reverse("core:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "PacilFind")
        self.assertContains(response, "Tumbler Corkcicle Hitam")
        self.assertContains(response, "KTM &amp; Berkas KRS")
        self.assertContains(response, "Charger Laptop Type-C")
        self.assertContains(response, reverse("core:report_found"))
        self.assertContains(response, reverse("core:report_lost"))


class ItemReportFormTests(TestCase):
    def test_report_found_requires_image_and_verification_question(self):
        url = reverse("core:report_found")
        self.assertContains(self.client.get(url), "verification_question")

        response = self.client.post(
            url,
            {
                "title": "Tumbler Hitam",
                "category": ItemReport.Category.PRIBADI,
                "location": "Gedung Baru Lt 2",
                "incident_time": "2026-11-29T10:30",
                "description": "Ada stiker kucing",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(ItemReport.objects.count(), 0)

    def test_report_found_saves_record_and_image(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with override_settings(MEDIA_ROOT=tmpdir):
                response = self.client.post(
                    reverse("core:report_found"),
                    {
                        "title": "Tumbler Hitam",
                        "category": ItemReport.Category.PRIBADI,
                        "location": "Gedung Baru Lt 2",
                        "incident_time": "2026-11-29T10:30",
                        "description": "Ada stiker di bawah",
                        "image": _make_test_image(),
                        "verification_question": "Sebutkan isi stiker di bawah tumbler",
                    },
                    follow=True,
                )
                self.assertRedirects(response, reverse("core:index"))
                self.assertContains(response, "Laporan barang ditemukan berhasil disimpan.")
                report = ItemReport.objects.get()
                self.assertEqual(report.report_type, ItemReport.ReportType.FOUND)
                self.assertEqual(report.status, ItemReport.Status.OPEN)
                self.assertEqual(report.reporter_name, "Mahasiswa Pacil")
                self.assertTrue(report.image.name.startswith("items/"))

    def test_report_lost_allows_optional_image_and_hides_verification(self):
        url = reverse("core:report_lost")
        self.assertNotContains(self.client.get(url), "verification_question")

        response = self.client.post(
            url,
            {
                "title": "KTM Fasilkom",
                "category": ItemReport.Category.DOKUMEN,
                "location": "Kantin Pacil",
                "incident_time": "2026-11-29T12:00",
                "description": "Hilang di meja pojok",
            },
            follow=True,
        )
        self.assertRedirects(response, reverse("core:index"))
        self.assertContains(response, "Laporan barang hilang berhasil disimpan.")
        report = ItemReport.objects.get()
        self.assertEqual(report.report_type, ItemReport.ReportType.LOST)
        self.assertFalse(report.image)
        self.assertIsNone(report.verification_question)
