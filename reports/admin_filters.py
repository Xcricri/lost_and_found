from django.contrib import admin
from django.db.models import Exists, OuterRef
from django.db.models.functions import Lower, Trim

from .models import Barang


# Menambahkan informasi kandidat duplikat pada setiap laporan
def tandai_duplikat(queryset):

    # Menyamakan format nama dan lokasi barang
    queryset = queryset.annotate(
        nama_normal=Lower(Trim("nama")),
        lokasi_normal=Lower(Trim("lokasi")),
    )

    # Mencari laporan lain yang memiliki data serupa
    laporan_serupa = Barang.objects.annotate(
        nama_normal=Lower(Trim("nama")),
        lokasi_normal=Lower(Trim("lokasi")),
    ).filter(
        nama_normal=OuterRef("nama_normal"),
        lokasi_normal=OuterRef("lokasi_normal"),
        kategori=OuterRef("kategori"),
        jenis_laporan=OuterRef("jenis_laporan"),
    ).exclude(
        pk=OuterRef("pk")
    )

    # Menandai laporan jika ditemukan laporan lain yang serupa
    return queryset.annotate(
        kandidat_duplikat=Exists(laporan_serupa)
    )


# Filter kandidat duplikat pada halaman admin
class DuplikatFilter(admin.SimpleListFilter):

    title = "Kandidat duplikat"
    parameter_name = "duplikat"

    def lookups(self, request, model_admin):
        return (
            ("ya", "Kandidat duplikat"),
            ("tidak", "Tidak terdeteksi"),
        )

    def queryset(self, request, queryset):

        if self.value() == "ya":
            return queryset.filter(kandidat_duplikat=True)

        if self.value() == "tidak":
            return queryset.filter(kandidat_duplikat=False)

        return queryset
