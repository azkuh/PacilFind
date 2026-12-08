from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import ItemReportForm
from .models import ItemReport

# shortcut: static dummy items in view, replace with ORM queryset later
DUMMY_ITEMS = [
    {
        "type": "Ditemukan",
        "title": "Tumbler Corkcicle Hitam",
        "category": "Barang Pribadi",
        "location": "Gedung Baru Lantai 2",
        "status": "Masih Hilang",
        "is_resolved": False,
    },
    {
        "type": "Hilang",
        "title": "KTM & Berkas KRS",
        "category": "Docs / Berkas Penting",
        "location": "Kantin Pacil",
        "status": "Masih Hilang",
        "is_resolved": False,
    },
    {
        "type": "Ditemukan",
        "title": "Charger Laptop Type-C",
        "category": "Lainnya",
        "location": "Lab 1101",
        "status": "Sudah Ketemu Pemilik",
        "is_resolved": True,
    },
]


def index(request):
    """Render PacilFind landing page."""
    return render(request, "core/index.html", {"items": DUMMY_ITEMS})


def _handle_report(request, report_type, page_title, page_subtitle, success_message):
    if request.method == "POST":
        form = ItemReportForm(request.POST, request.FILES, report_type=report_type)
        if form.is_valid():
            report = form.save(commit=False)
            report.report_type = report_type
            report.save()
            messages.success(request, success_message)
            return redirect("core:index")
    else:
        form = ItemReportForm(report_type=report_type)

    return render(
        request,
        "core/report_form.html",
        {
            "form": form,
            "page_title": page_title,
            "page_subtitle": page_subtitle,
            "is_found": report_type == ItemReport.ReportType.FOUND,
        },
    )


def report_found(request):
    """Form lapor barang ditemukan."""
    return _handle_report(
        request,
        report_type=ItemReport.ReportType.FOUND,
        page_title="Saya Menemukan Barang",
        page_subtitle="Lengkapi detail barang temuan dan pertanyaan verifikasi agar pemilik asli bisa mengklaimnya.",
        success_message="Laporan barang ditemukan berhasil disimpan.",
    )


def report_lost(request):
    """Form lapor barang hilang."""
    return _handle_report(
        request,
        report_type=ItemReport.ReportType.LOST,
        page_title="Saya Kehilangan Barang",
        page_subtitle="Isi informasi barang yang hilang agar warga Pacil dapat membantu menemukannya.",
        success_message="Laporan barang hilang berhasil disimpan.",
    )
