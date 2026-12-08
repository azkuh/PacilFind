from django import forms

from .models import ItemReport

INPUT_CLASS = (
    "w-full rounded-lg border border-slate-300 bg-white px-3.5 py-2.5 text-sm "
    "text-[#0F172A] focus:border-[#1D4ED8] focus:outline-none focus:ring-2 focus:ring-[#1D4ED8]/20"
)


class ItemReportForm(forms.ModelForm):
    """Form laporan barang ditemukan atau hilang."""

    incident_time = forms.DateTimeField(
        label="Waktu Kejadian",
        widget=forms.DateTimeInput(
            attrs={"type": "datetime-local"},
            format="%Y-%m-%dT%H:%M",
        ),
        input_formats=["%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"],
    )

    class Meta:
        model = ItemReport
        fields = [
            "title",
            "category",
            "location",
            "incident_time",
            "description",
            "image",
            "verification_question",
        ]
        labels = {
            "title": "Nama Barang",
            "category": "Kategori",
            "location": "Lokasi di Area Fasilkom UI",
            "description": "Deskripsi Ciri-ciri Barang",
            "image": "Foto Barang",
            "verification_question": "Pertanyaan Verifikasi Pemilik",
        }
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Contoh: Tumbler Corkcicle Hitam"}),
            "location": forms.TextInput(attrs={"placeholder": "Contoh: Gedung Baru Lantai 2 / Kantin Pacil"}),
            "description": forms.Textarea(
                attrs={"rows": 4, "placeholder": "Jelaskan warna, ukuran, atau ciri khusus barang..."}
            ),
        }

    def __init__(self, *args, report_type=ItemReport.ReportType.FOUND, **kwargs):
        super().__init__(*args, **kwargs)
        if report_type == ItemReport.ReportType.FOUND:
            self.fields["image"].required = True
            self.fields["verification_question"].required = True
            self.fields["verification_question"].widget.attrs["placeholder"] = (
                "Sebutkan isi stiker di bawah tumbler / 4 digit terakhir NPM"
            )
        else:
            self.fields.pop("verification_question")
            self.fields["image"].required = False

        for field in self.fields.values():
            if isinstance(field.widget, forms.ClearableFileInput):
                field.widget.attrs.setdefault(
                    "class",
                    "w-full text-sm text-slate-600 file:mr-4 file:rounded-lg file:border-0 "
                    "file:bg-blue-50 file:px-4 file:py-2 file:text-sm file:font-semibold "
                    "file:text-[#1D4ED8] hover:file:bg-blue-100",
                )
            else:
                field.widget.attrs.setdefault("class", INPUT_CLASS)
