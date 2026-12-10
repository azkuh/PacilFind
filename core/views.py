from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ItemReportForm
from .models import ClaimRequest, ItemReport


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

    pending_claims_count = (
        ClaimRequest.objects.filter(
            item__reporter=request.user, status=ClaimRequest.Status.PENDING
        ).count()
        if request.user.is_authenticated
        else 0
    )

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
            "pending_claims_count": pending_claims_count,
        },
    )


def item_detail(request, pk):
    """Render full details of a single item report and handle claim submission."""
    item = get_object_or_404(ItemReport, pk=pk)
    is_reporter = request.user.is_authenticated and item.reporter == request.user
    user_claim = (
        item.claims.filter(claimant=request.user).first()
        if request.user.is_authenticated
        else None
    )

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("core:login")
        if item.status != ItemReport.Status.OPEN:
            messages.error(request, "Barang ini sudah selesai.")
        elif is_reporter:
            messages.error(request, "Anda tidak dapat mengklaim laporan Anda sendiri.")
        elif user_claim is not None:
            messages.error(request, "Anda sudah mengajukan klaim untuk barang ini.")
        else:
            answer = request.POST.get("verification_answer", "").strip()
            contact = request.POST.get("contact_info", "").strip()
            if not answer or not contact:
                messages.error(request, "Jawaban verifikasi dan kontak wajib diisi.")
            else:
                ClaimRequest.objects.create(
                    item=item,
                    claimant=request.user,
                    verification_answer=answer,
                    contact_info=contact,
                )
                messages.success(request, "Pengajuan klaim berhasil dikirim.")
                return redirect("core:item_detail", pk=pk)

    claims = (
        item.claims.select_related("claimant").order_by("-created_at")
        if is_reporter
        else None
    )
    return render(
        request,
        "core/item_detail.html",
        {
            "item": item,
            "is_reporter": is_reporter,
            "user_claim": user_claim,
            "claims": claims,
        },
    )


@login_required
def claim_action(request, pk, claim_id):
    """Approve or reject a claim request by the item reporter."""
    item = get_object_or_404(ItemReport, pk=pk)
    if request.user != item.reporter:
        messages.error(request, "Anda tidak memiliki izin memverifikasi klaim ini.")
        return redirect("core:item_detail", pk=pk)

    claim = get_object_or_404(ClaimRequest, pk=claim_id, item=item)
    if request.method == "POST" and claim.status == ClaimRequest.Status.PENDING:
        action = request.POST.get("action")
        if action == "approve":
            claim.status = ClaimRequest.Status.APPROVED
            claim.save()
            item.claims.filter(status=ClaimRequest.Status.PENDING).exclude(
                pk=claim.pk
            ).update(status=ClaimRequest.Status.REJECTED)
            item.status = ItemReport.Status.RESOLVED
            item.save()
            messages.success(request, "Klaim disetujui dan barang ditandai selesai.")
        elif action == "reject":
            claim.status = ClaimRequest.Status.REJECTED
            claim.save()
            messages.success(request, "Klaim telah ditolak.")

    return redirect("core:item_detail", pk=pk)


def _handle_report(request, report_type, page_title, page_subtitle, success_message):
    if request.method == "POST":
        form = ItemReportForm(request.POST, request.FILES, report_type=report_type)
        if form.is_valid():
            report = form.save(commit=False)
            report.report_type = report_type
            if request.user.is_authenticated:
                report.reporter = request.user
                report.reporter_name = request.user.username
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


@login_required
def report_found(request):
    """Form lapor barang ditemukan."""
    return _handle_report(
        request,
        report_type=ItemReport.ReportType.FOUND,
        page_title="Saya Menemukan Barang",
        page_subtitle="Lengkapi detail barang temuan dan pertanyaan verifikasi agar pemilik asli bisa mengklaimnya.",
        success_message="Laporan barang ditemukan berhasil disimpan.",
    )


@login_required
def report_lost(request):
    """Form lapor barang hilang."""
    return _handle_report(
        request,
        report_type=ItemReport.ReportType.LOST,
        page_title="Saya Kehilangan Barang",
        page_subtitle="Isi informasi barang yang hilang agar warga Pacil dapat membantu menemukannya.",
        success_message="Laporan barang hilang berhasil disimpan.",
    )


def register_view(request):
    """Registrasi akun sederhana dengan Nama (username) dan Password."""
    error = None
    username = ""
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        if not username or not password:
            error = "Nama dan password wajib diisi."
        elif User.objects.filter(username=username).exists():
            error = "Nama sudah dipakai oleh pengguna lain."
        else:
            user = User.objects.create_user(username=username, password=password)
            login(request, user)
            return redirect("core:index")
    return render(request, "core/register.html", {"error": error, "username": username})


def login_view(request):
    """Login sederhana dengan Nama (username) dan Password."""
    error = None
    username = ""
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect("core:index")
        error = "Nama atau password salah."
    return render(request, "core/login.html", {"error": error, "username": username})


def logout_view(request):
    """Logout pengguna dan arahkan ke beranda."""
    logout(request)
    return redirect("core:index")


@login_required
def my_reports(request):
    """Dashboard Laporan Saya: daftar laporan dibuat dan riwayat klaim diajukan."""
    my_items = (
        ItemReport.objects.filter(reporter=request.user)
        .annotate(
            pending_claims_count=Count(
                "claims", filter=Q(claims__status=ClaimRequest.Status.PENDING)
            ),
            total_claims_count=Count("claims"),
        )
        .order_by("-created_at")
    )
    my_claims = (
        ClaimRequest.objects.filter(claimant=request.user)
        .select_related("item")
        .order_by("-created_at")
    )
    pending_claims_count = sum(i.pending_claims_count for i in my_items)
    return render(
        request,
        "core/my_reports.html",
        {
            "my_items": my_items,
            "my_claims": my_claims,
            "pending_claims_count": pending_claims_count,
        },
    )


@login_required
def toggle_report_status(request, pk):
    """Ubah status laporan OPEN <-> RESOLVED oleh pembuat laporan."""
    item = get_object_or_404(ItemReport, pk=pk, reporter=request.user)
    if request.method == "POST":
        if item.status == ItemReport.Status.OPEN:
            item.status = ItemReport.Status.RESOLVED
        else:
            item.status = ItemReport.Status.OPEN
        item.save()
        messages.success(request, f"Status '{item.title}' diubah menjadi {item.get_status_display()}.")
    return redirect("core:my_reports")


@login_required
def delete_report(request, pk):
    """Hapus laporan oleh pembuat laporan."""
    item = get_object_or_404(ItemReport, pk=pk, reporter=request.user)
    if request.method == "POST":
        title = item.title
        item.delete()
        messages.success(request, f"Laporan '{title}' berhasil dihapus.")
    return redirect("core:my_reports")
