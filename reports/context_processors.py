def jumlah_notifikasi(request):
    if request.user.is_authenticated:
        jumlah = request.user.notifikasi.filter(
            sudah_dibaca=False
        ).count()
    else:
        jumlah = 0

    return {
        'jumlah_notifikasi_belum_dibaca': jumlah
    }