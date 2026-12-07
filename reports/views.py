from django.shortcuts import render, redirect, get_object_or_404
from .models import Barang
from django.http import HttpResponse
from django_sso_ui.decorators import with_sso_ui
from django.contrib.auth.models import User
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST

# Create your views here.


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
        Barang.objects.create(
            nama=nama,
            deskripsi=deskripsi,
            lokasi=lokasi,
            jenis_laporan=jenis_laporan,
            kategori=kategori,
            gambar=gambar,
            pemilik=request.user,
        )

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
