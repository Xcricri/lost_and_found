from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from .models import Barang, KlaimBarang, Notifikasi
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

# View halaman utama (Backend Search + Filter Kategori)
def home(request):
    # Inisialisasi filter
    jenis_laporan = request.GET.get("jenis_laporan", "").strip()
    kategori = request.GET.get("kategori", "").strip()
    query = request.GET.get("q", "").strip()

    barang = Barang.objects.all().order_by("-tanggal_laporan")

    # Filter berdasarkan jenis laporan
    if jenis_laporan in ["hilang", "ditemukan"]:
        barang = barang.filter(jenis_laporan=jenis_laporan)

    # Filter berdasarkan kategori
    valid_kategori = [choice[0] for choice in Barang.CATEGORY_CHOICES]
    if kategori in valid_kategori:
        barang = barang.filter(kategori=kategori)

    # Filter berdasarkan query pencarian
    if query:
        barang = barang.filter(
            Q(nama__icontains=query)
            | Q(deskripsi__icontains=query)
            | Q(lokasi__icontains=query)
        )

    # Menambahkan konteks untuk template
    context = {
        "barang": barang,
        "categories": Barang.CATEGORY_CHOICES,
        "selected_jenis": jenis_laporan,
        "selected_kategori": kategori,
        "search_query": query,
        "total_hasil": barang.count(),
    }

    return render(request, "reports/home.html", context)


@login_required
def tambah_laporan(request):

    if request.method == "POST":
        # Proses data dari form
        nama = request.POST.get("nama")
        deskripsi = request.POST.get("deskripsi")
        lokasi = request.POST.get("lokasi")
        jenis_laporan = request.POST.get("jenis_laporan")
        kategori = request.POST.get("kategori") or "lainnya"
        gambar = request.FILES.get("gambar")

        # Buat barang baru
        barang = Barang.objects.create(
            nama=nama,
            deskripsi=deskripsi,
            lokasi=lokasi,
            jenis_laporan=jenis_laporan,
            kategori=kategori,
            gambar=gambar,
            pemilik=request.user,
        )

        # Kirim notifikasi kecocokan barang
        notifikasi_kecocokan_barang(barang)
        return redirect("home")

    return render(
        request,
        "reports/tambah_laporan.html",
        # Menambahkan kategori ke konteks
        {"categories": Barang.CATEGORY_CHOICES},
    )


@login_required
def edit_laporan(request, id):
    # Mencari barang berdasarkan ID
    barang = get_object_or_404(Barang, id=id)

    if request.method == "POST":

        # Proses data dari form
        barang.nama = request.POST.get("nama")
        barang.deskripsi = request.POST.get("deskripsi")
        barang.lokasi = request.POST.get("lokasi")
        barang.jenis_laporan = request.POST.get("jenis_laporan")
        barang.kategori = request.POST.get("kategori") or "lainnya"
        gambar = request.FILES.get("gambar")

        # Perbarui gambar jika ada
        if gambar:
            barang.gambar = gambar

        barang.save()
        return redirect("home")

    return render(
        request,
        "reports/edit_laporan.html",
        {
            "barang": barang,
            # Menambahkan kategori ke konteks
            "categories": Barang.CATEGORY_CHOICES,
        },
    )


@login_required
@require_POST
def hapus_laporan(request, id):
    barang = get_object_or_404(Barang, id=id, pemilik=request.user)
    barang.delete()
    return redirect("home")


def detail_laporan(request, id):
    barang = get_object_or_404(Barang, id=id)
    return render(request, "reports/detail_laporan.html", {"barang": barang})


@login_required
def ajukan_klaim(request, id):
    # Mencari barang berdasarkan ID dan jenis laporan
    barang = get_object_or_404(Barang, id=id, jenis_laporan="ditemukan")

    if request.method == "POST":
        alasan = request.POST.get("alasan")
        # Mengambil bukti kepemilikan
        bukti = request.FILES.get('bukti_kepemilikan')

        # Cek apakah pengguna sudah pernah mengklaim barang ini
        sudah_klaim = KlaimBarang.objects.filter(
            barang=barang, pengaju=request.user
        ).exists()

        # Jika belum pernah mengklaim, buat klaim baru
        if not sudah_klaim:
            KlaimBarang.objects.create(barang=barang, pengaju=request.user, alasan=alasan, bukti_kepemilikan=bukti)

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


@with_sso_ui()
def login(request, sso_profile):
    # Mengambil atribut dari profil SSO
    attributes = sso_profile["attributes"]
    npm = attributes.get("npm")
    nama = attributes.get("nama")

    # Membuat atau mengambil pengguna berdasarkan NPM
    user, created = User.objects.get_or_create(
        username=npm,
        defaults={"first_name": nama},
    )

    auth_login(request, user)
    return redirect("home")


def logout(request):
    auth_logout(request)
    return redirect("home")