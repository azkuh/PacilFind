from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ItemReportForm
from .models import ItemReport


def index(request):
    """Render PacilFind landing page with search and filters."""
    items = ItemReport.objects.order_by("-created_at")

    q = request.GET.get("q", "").strip()
    report_type = request.GET.get("report_type", "").strip()
    category = request.GET.get("category", "").strip()
    status = request.GET.get("status", "").strip()

    if q:
        items = items.filter(Q(title__icontains=q) | Q(location__icontains=q))
    if report_type in ItemReport.ReportType.values:
        items = items.filter(report_type=report_type)
    else:
        report_type = ""
    if category in ItemReport.Category.values:
        items = items.filter(category=category)
    else:
        category = ""
    if status in ItemReport.Status.values:
        items = items.filter(status=status)
    else:
        status = ""

    return render(
        request,
        "core/index.html",
        {
            "items": items,
            "q": q,
            "selected_report_type": report_type,
            "selected_category": category,
            "selected_status": status,
            "report_type_choices": ItemReport.ReportType.choices,
            "category_choices": ItemReport.Category.choices,
            "status_choices": ItemReport.Status.choices,
        },
    )


def item_detail(request, pk):
    """Render full details of a single item report."""
    item = get_object_or_404(ItemReport, pk=pk)
    return render(request, "core/item_detail.html", {"item": item})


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
