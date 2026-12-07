from django.contrib.auth.models import User
from django.db import models


# Create your models here.
class Barang(models.Model):
    # Nama dengan panjang string  maksimal 100 karakter
    nama = models.CharField(max_length=100)

    # Deskripsi dengan text string
    deskripsi = models.TextField()

    # Lokasi dengan panjang string maksimal 200 karakter
    lokasi = models.CharField(max_length=200)

    # Jenis laporan dengan pilihan "hilang" atau "ditemukan"
    STATUS_CHOICES = [("hilang", "Hilang"), ("ditemukan", "Ditemukan")]
    jenis_laporan = models.CharField(max_length=20, choices=STATUS_CHOICES)

    # Kategori dengan banyak pilihan
    CATEGORY_CHOICES = [
        ("elektronik", "Elektronik"),
        ("tumbler", "Tumbler"),
        ("buku", "Buku"),
        ("dokumen", "Dokumen"),
        ("lainnya", "Lainnya"),
    ]

    kategori = models.CharField(
        max_length=20, choices=CATEGORY_CHOICES, default="lainnya"
    )

    # Gambar
    gambar = models.ImageField(upload_to="gambar_barang/", blank=True, null=True)

    # Status pengembalian barang kepada pemilik
    sudah_dikembalikan = models.BooleanField(default=False)

    # Tanggal laporan dengan mengambil waktu sekarang secara otomatis
    tanggal_laporan = models.DateTimeField(auto_now_add=True)

    # Relasi model Barang dengan model User
    pemilik = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="laporan_barang",
    )
