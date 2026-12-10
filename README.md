# Project Title

Sistem Informasi Barang Hilang Fasilkom

## Description

Sistem Informasi Barang Hilang Fasilkom merupakan aplikasi berbasis web yang dikembangkan untuk membantu mahasiswa Fasilkom dalam melaporkan, mencari, dan mengklaim barang hilang maupun barang yang ditemukan di lingkungan fakultas.

## Features

- Tambah laporan barang hilang & ditemukan
- Pencarian barang
- Pengelolaan laporan
- Notifikasi klaim
- Dashboard administrasi untuk pengelolaan data barang.

## Table of Contents

- [Tech Stack](#tech-stack)
- [Folder structure](#folder-structure)
- [Installation](#installation)
- [Requirements](#requirements)
- [Usage](#usage)
- [Contributing](#contributing)
- [Authors](#authors) 

## Tech Stack

- Python 3.14
- Django 5.2.19
- SQLite
- HTML
- Tailwind CSS
- JavaScript

## Folder structure
Struktur projek lebih lanjut dapat dilihat di [struktur_projek.md](struktur_projek.md)

## Requirements
Depedensi atau library yang dipakai di projek ini dapat dilihat di [requirements.txt](requirements.txt)

## Installation

1. Clone Repository:

```bash
 git clone https://github.com/Xcricri/lost_and_found.git
```

2. Masuk ke project:

```bash
 cd lost_and_found
```

3. Buat venv:

```bash
 python -m venv .venv
```

4. Aktifkan venv dengan command:

```bash
 .venv\scripts\activate
```

jika menggunakan git bash:

```bash
 source .venv/Scripts/activate
```

5. Install Django:

```bash
 python -m pip install Django==5.2.19
```

6. Menginstall seluruh dependency:
```bash
 python -m pip install -r requirements.txt
```


## Usage

1. Jalankan migrasi database:

```bash
python manage.py migrate
```

2. Untuk menjalankan project gunakan command:

```bash
 py manage.py runserver
```

3. lalu akses alamat url:

```bash
 http://127.0.0.1:8000/
```

## Contributing

1. Lakukan Fork pada repository tersebut.
2. Buat branch baru: `git checkout -b feature-name`.
3. Lakukan perubahan pada project.
4. Push branch anda: `git push origin feature-name`.
5. Buat pull request.

## Authors

- Fahcri Muhammad Nur Ilham - 2606748231
- Muhammad Abiem Ardi Saputra - 2606806603
- Tsaqiff Taqiyuddin Harijadi 2606806931