from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from .models import Barang
from django_sso_ui.decorators import with_sso_ui
from django.contrib.auth.models import User
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST


# View halaman utama (Backend Search + Filter Kategori)
def home(request):
    jenis_laporan = request.GET.get("jenis_laporan", "").strip()
    kategori = request.GET.get("kategori", "").strip()
    query = request.GET.get("q", "").strip()

    barang = Barang.objects.all().order_by("-tanggal_laporan")

    if jenis_laporan in ["hilang", "ditemukan"]:
        barang = barang.filter(jenis_laporan=jenis_laporan)

    valid_kategori = [choice[0] for choice in Barang.CATEGORY_CHOICES]
    if kategori in valid_kategori:
        barang = barang.filter(kategori=kategori)

    if query:
        barang = barang.filter(
            Q(nama__icontains=query)
            | Q(deskripsi__icontains=query)
            | Q(lokasi__icontains=query)
        )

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
        nama = request.POST.get("nama")
        deskripsi = request.POST.get("deskripsi")
        lokasi = request.POST.get("lokasi")
        jenis_laporan = request.POST.get("jenis_laporan")
        kategori = request.POST.get("kategori") or "lainnya"
        gambar = request.FILES.get("gambar")

        Barang.objects.create(
            nama=nama,
            deskripsi=deskripsi,
            lokasi=lokasi,
            jenis_laporan=jenis_laporan,
            kategori=kategori,
            gambar=gambar,
            pemilik=request.user,
        )

        return redirect("home")

    return render(
        request,
        "reports/tambah_laporan.html",
        {"categories": Barang.CATEGORY_CHOICES},
    )


@login_required
def edit_laporan(request, id):
    barang = get_object_or_404(Barang, id=id)

    if request.method == "POST":
        barang.nama = request.POST.get("nama")
        barang.deskripsi = request.POST.get("deskripsi")
        barang.lokasi = request.POST.get("lokasi")
        barang.jenis_laporan = request.POST.get("jenis_laporan")
        barang.kategori = request.POST.get("kategori") or "lainnya"
        gambar = request.FILES.get("gambar")

        if gambar:
            barang.gambar = gambar

        barang.save()
        return redirect("home")

    return render(
        request,
        "reports/edit_laporan.html",
        {
            "barang": barang,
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


@with_sso_ui()
def login(request, sso_profile):
    attributes = sso_profile["attributes"]
    npm = attributes.get("npm")
    nama = attributes.get("nama")

    user, created = User.objects.get_or_create(
        username=npm,
        defaults={"first_name": nama},
    )

    auth_login(request, user)
    return redirect("home")


def logout(request):
    auth_logout(request)
    return redirect("home")