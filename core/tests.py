import io
import tempfile
from datetime import timedelta

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from .models import ClaimRequest, ItemReport


def _make_test_image(name="test.png"):
    buf = io.BytesIO()
    Image.new("RGB", (10, 10), color="blue").save(buf, format="PNG")
    return SimpleUploadedFile(name, buf.getvalue(), content_type="image/png")


class CatalogAndFilterTests(TestCase):
    def setUp(self):
        now = timezone.now()
        self.lost_item = ItemReport.objects.create(
            report_type=ItemReport.ReportType.LOST,
            title="KTM & Berkas KRS",
            category=ItemReport.Category.DOKUMEN,
            description="Terjatuh di kantin",
            location="Kantin Pacil",
            incident_time=now - timedelta(hours=2),
            status=ItemReport.Status.OPEN,
        )
        self.found_item = ItemReport.objects.create(
            report_type=ItemReport.ReportType.FOUND,
            title="Tumbler Corkcicle Hitam",
            category=ItemReport.Category.PRIBADI,
            description="Ada stiker di bawah",
            location="Gedung Baru Lantai 2",
            incident_time=now - timedelta(hours=1),
            status=ItemReport.Status.RESOLVED,
            verification_question="Sebutkan stiker di bawah",
        )

    def test_landing_page_lists_items_newest_first_and_placeholder(self):
        response = self.client.get(reverse("core:index"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(response.context["items"]),
            [self.found_item, self.lost_item],
        )
        self.assertContains(response, "Tidak Ada Foto")
        self.assertContains(response, reverse("core:item_detail", args=[self.found_item.pk]))
        self.assertContains(response, reverse("core:report_found"))
        self.assertContains(response, reverse("core:report_lost"))

    def test_search_by_title_and_location(self):
        res_title = self.client.get(reverse("core:index"), {"q": "Tumbler"})
        self.assertEqual(list(res_title.context["items"]), [self.found_item])

        res_loc = self.client.get(reverse("core:index"), {"q": "Kantin"})
        self.assertEqual(list(res_loc.context["items"]), [self.lost_item])

    def test_filters_by_report_type_category_and_status(self):
        url = reverse("core:index")
        self.assertEqual(
            list(self.client.get(url, {"report_type": "FOUND"}).context["items"]),
            [self.found_item],
        )
        self.assertEqual(
            list(self.client.get(url, {"category": "DOKUMEN"}).context["items"]),
            [self.lost_item],
        )
        self.assertEqual(
            list(self.client.get(url, {"status": "RESOLVED"}).context["items"]),
            [self.found_item],
        )
        # Invalid filter value is ignored rather than erroring
        self.assertEqual(
            len(self.client.get(url, {"report_type": "INVALID"}).context["items"]),
            2,
        )


class ItemDetailTests(TestCase):
    def test_detail_page_shows_correct_wip_button_for_open_items(self):
        found_open = ItemReport.objects.create(
            report_type=ItemReport.ReportType.FOUND,
            title="Charger Type-C",
            category=ItemReport.Category.LAINNYA,
            description="Ditemukan di meja lab",
            location="Lab 1101",
            incident_time=timezone.now(),
            status=ItemReport.Status.OPEN,
            verification_question="Merk charger?",
        )
        lost_open = ItemReport.objects.create(
            report_type=ItemReport.ReportType.LOST,
            title="Jaket Pacil",
            category=ItemReport.Category.PRIBADI,
            description="Hilang di auditorium",
            location="Auditorium",
            incident_time=timezone.now(),
            status=ItemReport.Status.OPEN,
        )

        viewer = User.objects.create_user(username="viewer", password="pw")
        self.client.force_login(viewer)

        res_found = self.client.get(reverse("core:item_detail", args=[found_open.pk]))
        self.assertEqual(res_found.status_code, 200)
        self.assertContains(res_found, "Ajukan Klaim Barang")
        self.assertNotContains(res_found, "Saya Menemukan Barang Ini")

        res_lost = self.client.get(reverse("core:item_detail", args=[lost_open.pk]))
        self.assertEqual(res_lost.status_code, 200)
        self.assertContains(res_lost, "Saya Menemukan Barang Ini")
        self.assertNotContains(res_lost, "Ajukan Klaim Barang")

    def test_detail_page_404_for_missing_item(self):
        response = self.client.get(reverse("core:item_detail", args=[9999]))
        self.assertEqual(response.status_code, 404)


class ItemReportFormTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="Mahasiswa Pacil", password="pw")
        self.client.force_login(self.user)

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


class AuthAndReporterTests(TestCase):
    def test_register_duplicate_login_logout_and_report_user(self):
        # Register auto-logins and redirects home
        res = self.client.post(
            reverse("core:register"),
            {"username": "budi", "password": "secret123"},
            follow=True,
        )
        self.assertRedirects(res, reverse("core:index"))
        self.assertContains(res, "Halo,")
        self.assertContains(res, "budi")
        self.assertTrue(User.objects.filter(username="budi").exists())

        # Report while logged in sets reporter & reporter_name
        self.client.post(
            reverse("core:report_lost"),
            {
                "title": "Flashdisk Biru",
                "category": ItemReport.Category.LAINNYA,
                "location": "Lab 1",
                "incident_time": "2026-12-01T10:00",
                "description": "Tertinggal di PC",
            },
        )
        report = ItemReport.objects.get(title="Flashdisk Biru")
        self.assertEqual(report.reporter.username, "budi")
        self.assertEqual(report.reporter_name, "budi")

        # Logout redirects home and shows Login / Daftar
        res = self.client.get(reverse("core:logout"), follow=True)
        self.assertRedirects(res, reverse("core:index"))
        self.assertContains(res, "Login")
        self.assertContains(res, "Daftar")

        # Duplicate username rejected
        res = self.client.post(
            reverse("core:register"),
            {"username": "budi", "password": "other"},
        )
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "Nama sudah dipakai")

        # Invalid login shows error
        res = self.client.post(
            reverse("core:login"),
            {"username": "budi", "password": "wrong"},
        )
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "Nama atau password salah.")

        # Valid login succeeds
        res = self.client.post(
            reverse("core:login"),
            {"username": "budi", "password": "secret123"},
            follow=True,
        )
        self.assertRedirects(res, reverse("core:index"))
        self.assertContains(res, "budi")


class ClaimAndVerificationTests(TestCase):
    def setUp(self):
        self.reporter = User.objects.create_user(username="penemu", password="pw")
        self.claimant1 = User.objects.create_user(username="pengklaim1", password="pw")
        self.claimant2 = User.objects.create_user(username="pengklaim2", password="pw")
        self.item = ItemReport.objects.create(
            report_type=ItemReport.ReportType.FOUND,
            title="Tumbler Biru",
            category=ItemReport.Category.PRIBADI,
            description="Ada stiker",
            location="Kantin",
            incident_time=timezone.now(),
            verification_question="Apa warna stikernya?",
            reporter=self.reporter,
            reporter_name="penemu",
        )
        self.detail_url = reverse("core:item_detail", args=[self.item.pk])

    def test_claim_submission_guards_and_approval_flow(self):
        # Anonymous user sees login link
        self.assertContains(self.client.get(self.detail_url), reverse("core:login"))

        # Reporter cannot claim own item
        self.client.force_login(self.reporter)
        self.client.post(
            self.detail_url,
            {"verification_answer": "Merah", "contact_info": "@penemu"},
        )
        self.assertEqual(ClaimRequest.objects.count(), 0)

        # Claimant 1 submits claim, duplicate prevented
        self.client.force_login(self.claimant1)
        res = self.client.post(
            self.detail_url,
            {"verification_answer": "Merah", "contact_info": "@klaim1"},
            follow=True,
        )
        self.assertRedirects(res, self.detail_url)
        self.assertEqual(ClaimRequest.objects.count(), 1)
        self.client.post(
            self.detail_url,
            {"verification_answer": "Lagi", "contact_info": "@klaim1"},
        )
        self.assertEqual(ClaimRequest.objects.count(), 1)

        # Claimant 2 submits claim
        self.client.force_login(self.claimant2)
        self.client.post(
            self.detail_url,
            {"verification_answer": "Biru", "contact_info": "@klaim2"},
        )
        self.assertEqual(ClaimRequest.objects.count(), 2)

        # Reporter approves claimant 1 -> claimant 2 rejected, item RESOLVED
        self.client.force_login(self.reporter)
        claim1 = ClaimRequest.objects.get(claimant=self.claimant1)
        claim2 = ClaimRequest.objects.get(claimant=self.claimant2)
        res = self.client.post(
            reverse("core:claim_action", args=[self.item.pk, claim1.pk]),
            {"action": "approve"},
            follow=True,
        )
        self.assertRedirects(res, self.detail_url)
        claim1.refresh_from_db()
        claim2.refresh_from_db()
        self.item.refresh_from_db()
        self.assertEqual(claim1.status, ClaimRequest.Status.APPROVED)
        self.assertEqual(claim2.status, ClaimRequest.Status.REJECTED)
        self.assertEqual(self.item.status, ItemReport.Status.RESOLVED)


class DashboardAndAccessTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="azka", password="pw")

    def test_protected_routes_redirect_anonymous_to_login(self):
        for name in ("core:report_found", "core:report_lost", "core:my_reports"):
            res = self.client.get(reverse(name))
            self.assertEqual(res.status_code, 302)
            self.assertIn("/login/", res.url)

    def test_my_reports_toggle_and_delete(self):
        item = ItemReport.objects.create(
            report_type=ItemReport.ReportType.LOST,
            title="Payung Hitam",
            category=ItemReport.Category.LAINNYA,
            description="Tertinggal di lobi",
            location="Lobi Gedung Baru",
            incident_time=timezone.now(),
            reporter=self.user,
            reporter_name="azka",
        )
        self.client.force_login(self.user)
        res = self.client.get(reverse("core:my_reports"))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "Payung Hitam")

        self.client.post(reverse("core:toggle_report_status", args=[item.pk]))
        item.refresh_from_db()
        self.assertEqual(item.status, ItemReport.Status.RESOLVED)

        self.client.post(reverse("core:delete_report", args=[item.pk]))
        self.assertFalse(ItemReport.objects.filter(pk=item.pk).exists())
