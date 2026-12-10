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

    STATUS_BARANG_CHOICES = [
        ("tersedia", "Tersedia"),
        ("dikembalikan", "Dikembalikan"),
    ]

    # Status barang
    status_barang = models.CharField(
        max_length=20, choices=STATUS_BARANG_CHOICES, default="tersedia"
    )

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


class KlaimBarang(models.Model):

    # Status klaim
    STATUS_CHOICES = [
        ("menunggu_verifikasi", "Menunggu Verifikasi"),
        ("disetujui", "Disetujui"),
        ("ditolak", "Ditolak"),
    ]

    # Barang yang diklaim
    barang = models.ForeignKey(Barang, on_delete=models.CASCADE, related_name="klaim")

    # Pengaju klaim
    pengaju = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="klaim_barang"
    )

    # Alasan klaim
    alasan = models.TextField()

    # Status klaim
    status = models.CharField(
        max_length=30, choices=STATUS_CHOICES, default="menunggu_verifikasi"
    )

    # Tanggal klaim
    tanggal_klaim = models.DateTimeField(auto_now_add=True)

    # Bukti kepemilikan
    bukti_kepemilikan = models.ImageField(
        upload_to='bukti_klaim/',
        blank=True,
        null=True
    )

    # Representasi string dari model
    def __str__(self):
        return f"Klaim {self.barang.nama} oleh {self.pengaju.username}"


class Notifikasi(models.Model):
    # Penerima notifikasi
    penerima = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifikasi'
    )

    # Barang yang hilang
    barang_hilang = models.ForeignKey(
        Barang,
        on_delete=models.CASCADE,
        related_name='notifikasi_hilang'
    )

    # Barang yang ditemukan
    barang_ditemukan = models.ForeignKey(
        Barang,
        on_delete=models.CASCADE,
        related_name='notifikasi_ditemukan'
    )

    # Status notifikasi
    sudah_dibaca = models.BooleanField(default=False)

    # Tanggal notifikasi dibuat
    tanggal_dibuat = models.DateTimeField(auto_now_add=True)

    # Class Meta untuk menentukan constraint
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['penerima', 'barang_hilang', 'barang_ditemukan'],
                name='unik_notifikasi_kecocokan'
            )
        ]

    # Representasi string dari model
    def __str__(self):
        return f"Notifikasi untuk {self.penerima.username}"