from django.shortcuts import render, redirect, get_object_or_404
from .models import Barang, KlaimBarang, Notifikasi
from django.http import HttpResponse
from django_sso_ui.decorators import with_sso_ui
from django.contrib.auth.models import User
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST

# Create your views here.

def kecocokan_barang(barang_baru):
    # Cari laporan dengan jenis yang berlawanan
    if barang_baru.jenis_laporan == 'hilang':
        jenis_lawan = 'ditemukan'
    else:
        jenis_lawan = 'hilang'

    # Cari kandidat barang yang cocok
    kandidat = Barang.objects.filter(
        jenis_laporan=jenis_lawan,
        kategori=barang_baru.kategori,
        status_barang='tersedia'
    ).exclude(
        id=barang_baru.id
    )

    hasil = []

    for barang in kandidat:
        # Cek apakah nama dan lokasi cocok
        nama_cocok = (
            barang.nama.lower() in barang_baru.nama.lower()
            or barang_baru.nama.lower() in barang.nama.lower()
        )
        lokasi_cocok = (
            barang.lokasi.lower() in barang_baru.lokasi.lower()
            or barang_baru.lokasi.lower() in barang.lokasi.lower()
        )

        # Jika nama dan lokasi cocok tambah ke list barang
        if nama_cocok and lokasi_cocok:
            hasil.append(barang)

    return hasil


def notifikasi_kecocokan_barang(barang_baru):
    # Cari barang yang cocok
    hasil = kecocokan_barang(barang_baru)

    # Kirim notifikasi kepada pemilik laporan yang cocok
    for barang in hasil:

        # Tentukan mana laporan hilang dan ditemukan
        if barang_baru.jenis_laporan == 'hilang':
            barang_hilang = barang_baru
            barang_ditemukan = barang
        else:
            barang_hilang = barang
            barang_ditemukan = barang_baru

        # Pemilik laporan hilang
        pemilik_hilang = barang_hilang.pemilik

        # Pemilik laporan ditemukan
        pemilik_ditemukan = barang_ditemukan.pemilik

        # Kirim notifikasi kepada pemilik laporan hilang
        if pemilik_hilang:
            Notifikasi.objects.get_or_create(
                penerima=pemilik_hilang,
                barang_hilang=barang_hilang,
                barang_ditemukan=barang_ditemukan
            )

        # Kirim notifikasi kepada pemilik laporan ditemukan
        if pemilik_ditemukan and pemilik_ditemukan != pemilik_hilang:
            Notifikasi.objects.get_or_create(
                penerima=pemilik_ditemukan,
                barang_hilang=barang_hilang,
                barang_ditemukan=barang_ditemukan
            )



# View untuk menampilkan halaman utama
def home(request):
    # Mengambil jenis laporan dari query parameter
    jenis_laporan = request.GET.get("jenis_laporan")

    if jenis_laporan:
        # Mengambil data barang berdasarkan status
        barang = Barang.objects.filter(jenis_laporan=jenis_laporan)
    else:
        # Mengambil semua data barang
        barang = Barang.objects.all()

    # Mengirim data barang ke template
    context = {"barang": barang}

    # Render template dengan data
    return render(request, "reports/home.html", context)


# View untuk menambah laporan barang
@login_required
def tambah_laporan(request):
    if request.method == "POST":
        # Kode untuk menambah barang

        # Mengambil nama barang
        nama = request.POST.get("nama")
        # Mengambil deskripsi barang
        deskripsi = request.POST.get("deskripsi")
        # Mengambil lokasi barang
        lokasi = request.POST.get("lokasi")
        # Mengambil jenis laporan barang
        jenis_laporan = request.POST.get("jenis_laporan")
        # Mengambil kategori barang
        kategori = request.POST.get("kategori")
        # Mengambil gambar barang
        gambar = request.FILES.get("gambar")

        # Membuat data barang baru lalu menyimpannya
        barang_baru = Barang.objects.create(
            nama=nama,
            deskripsi=deskripsi,
            lokasi=lokasi,
            jenis_laporan=jenis_laporan,
            kategori=kategori,
            gambar=gambar,
            pemilik=request.user,
        )

        notifikasi_kecocokan_barang(barang_baru)

        # Mengarahkan ke halaman utama
        return redirect("home")
        pass

    # Render template
    return render(request, "reports/tambah_laporan.html")


# Menambahkan autentikasi untuk menghapus laporan
@login_required
# View untuk mengedit laporan
def edit_laporan(request, id):
    barang = get_object_or_404(Barang, id=id)

    if request.method == "POST": 
        # Kode untuk mengedit barang

        # Mengambil nama barang
        nama = request.POST.get("nama")
        # Mengambil deskripsi barang
        deskripsi = request.POST.get("deskripsi")
        # Mengambil lokasi barang
        lokasi = request.POST.get("lokasi")
        # Mengambil jenis laporan barang
        jenis_laporan = request.POST.get("jenis_laporan")
        # Mengambil kategori barang
        kategori = request.POST.get("kategori")
        # Mengambil gambar barang
        gambar = request.FILES.get("gambar")

        # Memperbarui data barang
        barang.nama = nama
        barang.deskripsi = deskripsi
        barang.lokasi = lokasi
        barang.jenis_laporan = jenis_laporan
        barang.kategori = kategori

        # Jika user memakai gambar baru ganti gambar lama, jika tidak maka tetap pakai gambar lama
        if gambar:
            barang.gambar = gambar

        barang.save()

        # Mengarahkan ke halaman utama
        return redirect("home")
        pass

    # Render template
    return render(
        request,
        "reports/edit_laporan.html",
        # Menampilkan data barang lama
        {"barang": barang},
    )


# View untuk menghapus laporan
# Memerlukan login untuk menghapus laporan
@login_required
# Memastikan hanya user yang memiliki laporan dapat menghapusnya
@require_POST
def hapus_laporan(request, id):
    # Mengambil data barang berdasarkan ID dan pemilik
    barang = get_object_or_404(Barang, id=id, pemilik=request.user)

    barang.delete()

    return redirect("home")


# Views untuk melihat detail laporan
def detail_laporan(request, id):
    # Mengambil data barang berdasarkan ID
    barang = get_object_or_404(Barang, id=id)
    # Menampilkan detail laporan
    return render(request, "reports/detail_laporan.html", {"barang": barang})


@login_required
def ajukan_klaim(request, id):
    # Mencari barang berdasarkan ID dan jenis laporan
    barang = get_object_or_404(Barang, id=id, jenis_laporan="ditemukan")

    if request.method == "POST":
        alasan = request.POST.get("alasan")

        # Cek apakah pengguna sudah pernah mengklaim barang ini
        sudah_klaim = KlaimBarang.objects.filter(
            barang=barang, pengaju=request.user
        ).exists()

        # Jika belum pernah mengklaim, buat klaim baru
        if not sudah_klaim:
            KlaimBarang.objects.create(barang=barang, pengaju=request.user, alasan=alasan, bukti_kepemilikan=bukti)

        # Mengambil bukti kepemilikan
        bukti = request.FILES.get('bukti_kepemilikan')

        # Mengarahkan ke halaman detail laporan
        return redirect("detail_laporan", id=barang.id)

    return redirect("detail_laporan", id=barang.id)


@login_required
# Menampilkan riwayat klaim pengguna
def riwayat_klaim(request):
    # Mengambil daftar klaim yang diajukan oleh pengguna
    daftar_klaim = (
        KlaimBarang.objects.filter(pengaju=request.user)
        .select_related("barang")
        .order_by("-tanggal_klaim")
    )

    return render(request, "reports/riwayat_klaim.html", {"daftar_klaim": daftar_klaim})


# View untuk login
# Menambahkan autentikasi untuk login
@with_sso_ui()
def login(request, sso_profile):

    # Mengambil atribut dari profil SSO
    attributes = sso_profile["attributes"]

    # Mengambil NPM dan nama dari atribut
    npm = attributes.get("npm")
    nama = attributes.get("nama")

    # Membuat atau mengambil user
    user, created = User.objects.get_or_create(
        username=npm,
        defaults={
            "first_name": nama,
        },
    )

    auth_login(request, user)

    return redirect("home")


# View untuk logout
def logout(request):
    auth_logout(request)
    return redirect("home")


@login_required
def daftar_notifikasi(request):
    # Mengambil daftar notifikasi untuk pengguna
    notifikasi = Notifikasi.objects.filter(
        penerima=request.user
    ).select_related(
        'barang_hilang',
        'barang_ditemukan'
    ).order_by('-tanggal_dibuat')

    # Menghitung jumlah notifikasi yang belum dibaca
    jumlah_belum_dibaca = notifikasi.filter(
        sudah_dibaca=False
    ).count()

    # Mengembalikan daftar notifikasi dan jumlah yang belum dibaca
    return render(
        request,
        'reports/notifikasi.html',
        {
            'daftar_notifikasi': notifikasi,
            'jumlah_belum_dibaca': jumlah_belum_dibaca
        }
    )


@login_required
@require_POST
def tandai_notifikasi_dibaca(request, id):
    # Tandai notifikasi sebagai sudah dibaca
    notifikasi = get_object_or_404(
        Notifikasi,
        id=id,
        penerima=request.user
    )

    # Mengubah status notifikasi menjadi sudah dibaca
    notifikasi.sudah_dibaca = True
    notifikasi.save()

    return redirect('daftar_notifikasi')