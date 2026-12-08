from django.shortcuts import render

# shortcut: static dummy items in view, replace with ORM queryset in Stage 2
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
    """Render static Stage 1 PacilFind landing page."""
    return render(request, "core/index.html", {"items": DUMMY_ITEMS})
