
from django import template
from reports.models import Barang

register = template.Library()


@register.simple_tag(takes_context=True)
def get_admin_statistics(context):
    # Memeriksa pengguna yang sedang login
    user = context.get("user")

    # Memastikan pengguna memiliki akses admin
    if not user or not user.is_active or not user.is_staff:
        return None

    # Memastikan admin memiliki izin mengakses data Barang
    if not (
        user.has_perm("reports.view_barang")
        or user.has_perm("reports.change_barang")
    ):
        return None

    # Menghitung seluruh laporan
    total_laporan = Barang.objects.count()

    # Menghitung laporan kehilangan
    total_hilang = Barang.objects.filter(
        jenis_laporan="hilang"
    ).count()

    # Menghitung laporan penemuan
    total_ditemukan = Barang.objects.filter(
        jenis_laporan="ditemukan"
    ).count()

    # Menghitung barang yang sudah dikembalikan
    total_dikembalikan = Barang.objects.filter(
        jenis_laporan="ditemukan",
        sudah_dikembalikan=True
    ).count()

    # Mengirim hasil perhitungan ke template HTML
    return {
        "total_laporan": total_laporan,
        "total_hilang": total_hilang,
        "total_ditemukan": total_ditemukan,
        "total_dikembalikan": total_dikembalikan,
    }
