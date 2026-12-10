from django.contrib.auth.models import User
from django.db import models


class ItemReport(models.Model):
    """Laporan barang ditemukan atau barang hilang di area Fasilkom UI."""

    class ReportType(models.TextChoices):
        FOUND = "FOUND", "Barang Ditemukan"
        LOST = "LOST", "Barang Hilang"

    class Category(models.TextChoices):
        PRIBADI = "PRIBADI", "Barang Pribadi"
        DOKUMEN = "DOKUMEN", "Docs / Berkas Penting"
        LAINNYA = "LAINNYA", "Lainnya"

    class Status(models.TextChoices):
        OPEN = "OPEN", "Masih Hilang"
        RESOLVED = "RESOLVED", "Sudah Ketemu Pemilik"

    report_type = models.CharField(max_length=10, choices=ReportType.choices)
    title = models.CharField(max_length=150)
    category = models.CharField(max_length=20, choices=Category.choices)
    description = models.TextField()
    location = models.CharField(max_length=150)
    incident_time = models.DateTimeField()
    image = models.ImageField(upload_to="items/", blank=True, null=True)
    verification_question = models.CharField(max_length=255, blank=True, null=True)
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.OPEN
    )
    reporter = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    reporter_name = models.CharField(max_length=100, default="Mahasiswa Pacil")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.get_report_type_display()}] {self.title}"
