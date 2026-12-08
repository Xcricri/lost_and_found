from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    # URL untuk menambah laporan barang
    path("tambah/", views.tambah_laporan, name="tambah_laporan"),
    # URL untuk mengedit laporan barang
    path("edit/<int:id>/", views.edit_laporan, name="edit_laporan"),
    # URL untuk menghapus laporan barang
    path("delete/<int:id>/", views.hapus_laporan, name="hapus_laporan"),
    # URL untuk melihat detail laporan
    path("detail/<int:id>/", views.detail_laporan, name="detail_laporan"),
    # URL untuk mengajukan klaim
    path("klaim/<int:id>/", views.ajukan_klaim, name="ajukan_klaim"),
    # URL untuk melihat riwayat klaim
    path("riwayat-klaim/", views.riwayat_klaim, name="riwayat_klaim"),
    # URL untuk melihat notifikasi
    path("notifikasi/",views.daftar_notifikasi,name="daftar_notifikasi"),
    # URL untuk menandai notifikasi sebagai sudah dibaca
    path("notifikasi/<int:id>/dibaca/",views.tandai_notifikasi_dibaca,name="tandai_notifikasi_dibaca"),
    # URL untuk login
    path("login/", views.login, name="login"),
    # URL untuk logout
    path("logout/", views.logout, name="logout"),
]
