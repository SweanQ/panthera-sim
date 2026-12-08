# PANTHERA

**Sistem informasi manajemen usaha custom apparel** untuk mencatat pesanan, pembayaran, revisi desain, dan status produksi, serta menampilkan katalog publik. Aplikasi yang sudah terintegrasi menggunakan Laravel 12 dan Blade.

## Versi untuk diperiksa

- [`dev`](https://github.com/SweanQ/panthera-sim/tree/dev): baseline Laravel/Blade untuk demo. Lihat [PR #1](https://github.com/SweanQ/panthera-sim/pull/1) untuk modul inti dan [PR #2](https://github.com/SweanQ/panthera-sim/pull/2) untuk katalog Blade.
- [PR #22](https://github.com/SweanQ/panthera-sim/pull/22): katalog React yang membaca `GET /api/products`. PR ini tidak menggantikan dashboard Laravel. Periksa status GitHub untuk mengetahui apakah perubahan sudah digabung.
- [Panthera RPL Kanban](https://github.com/users/SweanQ/projects/1): kemajuan issue dan status review.

## Menjalankan Laravel di komputer lokal

Siapkan PHP 8.2 atau lebih baru, Composer, Node.js yang mendukung Vite 7 (20.19+ atau 22.12+), npm, dan MySQL/MariaDB lokal. Aktifkan `pdo_mysql` untuk aplikasi dan `pdo_sqlite` untuk tes otomatis.

```powershell
git clone --branch dev https://github.com/SweanQ/panthera-sim.git
cd panthera-sim
composer install
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
    php artisan key:generate
}
```

Buat basis data demo yang kosong, misalnya `panthera_demo`. Isi `DB_CONNECTION=mysql`, `DB_HOST`, `DB_PORT`, `DB_DATABASE`, `DB_USERNAME`, dan `DB_PASSWORD` di `.env` sesuai server lokal. Jalankan langkah berikut hanya pada basis data demo; seeder membuat akun dan data contoh. Jangan gunakan atau bagikan `.env` atau data pelanggan asli.

```powershell
php artisan migrate --seed
npm ci
npm run build
php artisan serve --host=127.0.0.1 --port=8000
```

Buka `http://127.0.0.1:8000`. Gunakan akun admin dan pegawai dari seeder lokal untuk demo; jangan gunakan akun contoh pada deployment publik. Jika sudah punya `.env` dengan kunci aplikasi, lewati `key:generate`.

## Skenario demo dan verifikasi

| Langkah | Hasil yang diharapkan |
| --- | --- |
| Buka `/` tanpa login. | Katalog Blade membaca produk dari basis data. |
| Login admin, buka `/orders/create`, buat pesanan Rp850.000 dengan DP Rp425.000. | Pesanan tampil di `/dashboard`; DP di bawah Rp425.000 ditolak. |
| Tambah revisi empat kali pada pesanan yang sama. | Jumlah revisi tidak melewati tiga kali. |
| Ubah status produksi dan unduh invoice dari pesanan melalui akun yang sesuai. | Status terlihat di dashboard; invoice dapat dibuka sebagai PDF. |
| Login sebagai pegawai dan buka `/reports`. | Akses laporan keuangan ditolak dengan HTTP 403. |

Jalankan `php artisan test` dari root untuk tes Laravel/Pest. Konfigurasi tes memakai SQLite in-memory. Hasil uji branch integrasi React tercatat di PR #22: 29 tes dan 80 asersi, build React dan Blade, serta uji browser dengan MariaDB lokal. Hasil tersebut bukan UAT klien atau bukti deployment produksi.

Untuk mencoba React, gunakan branch yang tercantum pada PR #22. Jalankan backend Laravel di port 8000, lalu ikuti [panduan frontend pada branch integrasi](https://github.com/SweanQ/panthera-sim/blob/feature/issue-11-react-catalog/frontend/README.md).
