
from django import forms
from django.contrib import admin
from django.utils.html import format_html

from .models import Barang
from .admin_filters import DuplikatFilter, tandai_duplikat


# Validasi formulir pengelolaan barang
class BarangAdminForm(forms.ModelForm):

    class Meta:
        model = Barang
        fields = "__all__"

    def clean(self):
        cleaned_data = super().clean()

        jenis = cleaned_data.get("jenis_laporan")
        dikembalikan = cleaned_data.get("sudah_dikembalikan")

        # Barang hilang tidak boleh ditandai sudah dikembalikan
        if dikembalikan and jenis != "ditemukan":
            self.add_error(
                "sudah_dikembalikan",
                "Hanya barang ditemukan yang dapat ditandai sudah dikembalikan."
            )

        return cleaned_data


# Filter status pengembalian barang
class PengembalianFilter(admin.SimpleListFilter):

    title = "Status pengembalian"
    parameter_name = "pengembalian"

    def lookups(self, request, model_admin):
        return (
            ("sudah", "Sudah dikembalikan"),
            ("belum", "Belum dikembalikan"),
        )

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

    form = BarangAdminForm

    # Kolom yang ditampilkan pada daftar laporan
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

    # Pencarian laporan berdasarkan kata kunci
    search_fields = (
        "nama",
        "deskripsi",
        "lokasi",
    )

    # Filter laporan
    list_filter = (
        "jenis_laporan",
        "kategori",
        "tanggal_laporan",
        PengembalianFilter,
        DuplikatFilter,
    )

    # Mengurutkan laporan terbaru
    ordering = ("-tanggal_laporan", "-id")

    list_per_page = 20

    # Field yang tidak dapat diubah secara manual
    readonly_fields = (
        "id",
        "tanggal_laporan",
        "preview_gambar",
    )

    # Susunan informasi pada halaman detail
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

    # Menambahkan informasi duplikat ke queryset
    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return tandai_duplikat(queryset)

    # Menampilkan indikator duplikat
    @admin.display(
        description="Kandidat duplikat",
        boolean=True,
    )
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

    # Menampilkan foto barang pada halaman detail
    @admin.display(description="Preview gambar")
    def preview_gambar(self, obj):

        if obj and obj.gambar:
            return format_html(
                '<img src="{}" style="max-width:300px; '
                'max-height:250px; border-radius:8px;" '
                'alt="Foto barang">',
                obj.gambar.url,
            )

        return "Tidak ada gambar"


# Mempertahankan dashboard statistik sebelumnya
admin.site.index_template = "reports/admin_dashboard.html"
