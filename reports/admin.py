
from django import forms
from django.contrib import admin
from django.utils.html import format_html
from django.db import transaction

from .models import Barang, KlaimBarang
from .admin_filters import DuplikatFilter, tandai_duplikat

class BarangAdminForm(forms.ModelForm):
    # Form untuk mengelola data barang
    class Meta:
        model = Barang
        fields = "__all__"

    # Validasi data sebelum disimpan
    def clean(self):
        cleaned_data = super().clean()

        jenis = cleaned_data.get("jenis_laporan")
        dikembalikan = cleaned_data.get("sudah_dikembalikan")

        if dikembalikan and jenis != "ditemukan":
            self.add_error(
                "sudah_dikembalikan",
                "Hanya barang ditemukan yang dapat ditandai sudah dikembalikan."
            )

        return cleaned_data

# Filter pengembalian
class PengembalianFilter(admin.SimpleListFilter):

    title = "Status pengembalian"
    parameter_name = "pengembalian"

    # Menentukan opsi filter
    def lookups(self, request, model_admin):
        return (
            ("sudah", "Sudah dikembalikan"),
            ("belum", "Belum dikembalikan"),
        )

    # Menerapkan filter berdasarkan opsi yang dipilih
    def queryset(self, request, queryset):

        if self.value() == "sudah":
            return queryset.filter(
                jenis_laporan="ditemukan",
                sudah_dikembalikan=True
            )

        if self.value() == "belum":
            return queryset.filter(
                jenis_laporan="ditemukan",
                sudah_dikembalikan=False
            )

        return queryset


@admin.register(Barang)
class BarangAdmin(admin.ModelAdmin):
    # Admin untuk mengelola data barang
    form = BarangAdminForm

    list_display = (
        "id",
        "nama",
        "jenis_laporan",
        "kategori",
        "lokasi",
        "tanggal_laporan",
        "status_pengembalian",
        "status_duplikat",
    )

    list_display_links = ("id", "nama")

    search_fields = (
        "nama",
        "deskripsi",
        "lokasi",
    )

    list_filter = (
        "jenis_laporan",
        "kategori",
        "tanggal_laporan",
        PengembalianFilter,
        DuplikatFilter,
    )

    ordering = ("-tanggal_laporan", "-id")

    list_per_page = 20

    readonly_fields = (
        "id",
        "tanggal_laporan",
        "preview_gambar",
    )

    fields = (
        "id",
        "nama",
        "jenis_laporan",
        "kategori",
        "lokasi",
        "deskripsi",
        "gambar",
        "preview_gambar",
        "sudah_dikembalikan",
        "tanggal_laporan",
    )

    # Menandai barang sebagai duplikat
    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return tandai_duplikat(queryset)

    # Menampilkan status duplikat
    @admin.display(
        description="Kandidat duplikat",
        boolean=True,
    )

    # Menampilkan status duplikat
    def status_duplikat(self, obj):
        return obj.kandidat_duplikat

    # Menampilkan status pengembalian
    @admin.display(description="Status pengembalian")
    def status_pengembalian(self, obj):

        if obj.jenis_laporan != "ditemukan":
            return "Tidak berlaku"

        if obj.sudah_dikembalikan:
            return "Sudah dikembalikan"

        return "Belum dikembalikan"

    # Menampilkan preview gambar
    @admin.display(description="Preview gambar")
    def preview_gambar(self, obj):

        if obj and obj.gambar:
            return format_html(
                '<img src="{}" style="max-width:300px; '
                'max-height:250px; border-radius:8px;" alt="Foto barang">',
                obj.gambar.url,
            )

        return "Tidak ada gambar"


# Admin klaim barang
@admin.register(KlaimBarang)
class KlaimBarangAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "barang",
        "pengaju",
        "status",
        "tanggal_klaim",
    )

    list_display_links = ("id", "barang")

    list_editable = ("status",)

    list_filter = (
        "status",
        "tanggal_klaim",
    )

    search_fields = (
        "barang__nama",
        "pengaju__username",
        "pengaju__first_name",
        "alasan",
    )

    readonly_fields = (
        "tanggal_klaim",
    )

    fields = (
        "barang",
        "pengaju",
        "alasan",
        "bukti_kepemilikan",
        "status",
        "tanggal_klaim",
    )

    ordering = ("-tanggal_klaim",)

    list_per_page = 20

    # Validasi data sebelum disimpan
    @transaction.atomic
    def save_model(self, request, obj, form, change):

        super().save_model(request, obj, form, change)

        # Jika klaim disetujui, tandai barang sebagai dikembalikan.
        if obj.status == "disetujui":

            barang = obj.barang

            barang.sudah_dikembalikan = True

            barang.status_barang = "dikembalikan"

            barang.save(
                update_fields=[
                    "sudah_dikembalikan",
                    "status_barang",
                ]
            )


# Dashboard statistik
admin.site.index_template = "reports/admin_dashboard.html"
