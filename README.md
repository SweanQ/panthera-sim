# PANTHERA

Sistem informasi manajemen usaha custom apparel untuk mencatat pesanan, pembayaran, revisi desain, dan status produksi. Laravel 12 dan Blade melayani landing publik dan portal staf. Katalog React berada di `frontend/` dan membaca API Laravel.

## Versi untuk demo

- Gunakan [`dev`](https://github.com/SweanQ/panthera-sim/tree/dev) untuk demo lokal. [PR #24](https://github.com/SweanQ/panthera-sim/pull/24) menambahkan branding dan foto Panthera pada landing Blade di `/`.
- [PR #22](https://github.com/SweanQ/panthera-sim/pull/22) menambahkan katalog React dan `GET /api/products`. Portal staf dan dashboard dijalankan melalui Laravel.
- [Panthera RPL Kanban](https://github.com/users/SweanQ/projects/1) mencatat progres issue dan review.

## Menjalankan Laravel di komputer lokal

Siapkan PHP 8.2+, Composer, Node.js 20.19+ atau 22.12+, npm, dan MySQL/MariaDB lokal. Aktifkan `pdo_mysql` untuk MySQL dan `pdo_sqlite` untuk tes otomatis atau demo SQLite.

```powershell
git clone --branch dev https://github.com/SweanQ/panthera-sim.git
cd panthera-sim
composer install
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
    php artisan key:generate
}
```

Jalankan `key:generate` hanya saat pertama menyiapkan `.env` lokal tanpa kunci aplikasi.

Buat basis data demo MySQL kosong, misalnya `panthera_demo`. Atur `DB_CONNECTION=mysql`, `DB_HOST`, `DB_PORT`, `DB_DATABASE`, `DB_USERNAME`, dan `DB_PASSWORD` di `.env` sesuai koneksi lokal. Untuk alternatif SQLite, buat file kosong `database/panthera-demo.sqlite` dan atur `DB_CONNECTION=sqlite` serta `DB_DATABASE` ke path absolut file tersebut. Gunakan basis data demo terpisah karena seeder membuat akun dan data contoh.

```powershell
php artisan migrate --seed
npm ci
npm run build
php artisan serve --host=127.0.0.1 --port=8000
```

Buka `http://127.0.0.1:8000`, lalu pilih **Portal staf** untuk login. Akun admin dan pegawai demo ditentukan di [`DatabaseSeeder.php`](database/seeders/DatabaseSeeder.php). Gunakan akun dan data itu di lingkungan demo lokal saja.

## Skenario demo

| Langkah | Hasil yang diharapkan |
| --- | --- |
| Buka `/` tanpa login. | Landing Blade menampilkan katalog dari basis data serta tautan ke portal staf. |
| Sebagai admin, buka `/orders/create` dan pilih 10 Kaos Custom Sablon Plastisol dengan harga seed Rp85.000 per potong. | Total pesanan Rp850.000. DP Rp425.000 diterima, sedangkan DP di bawahnya ditolak. |
| Tambah revisi empat kali pada pesanan yang sama. | Revisi keempat ditolak dan jumlah revisi tetap tiga. |
| Ubah status produksi, lalu unduh invoice sebagai admin. | Status tampil di dashboard dan invoice dapat dibuka sebagai PDF. |
| Login sebagai pegawai dan buka `/reports`. | HTTP 403. |

## Katalog React dan tes

Biarkan Laravel berjalan di port 8000. Di terminal baru, jalankan `cd frontend`, `npm ci`, lalu `npm run dev` dan buka `http://localhost:5173`. Detail proxy dan build ada di [panduan frontend](frontend/README.md).

Dari root, jalankan `php artisan test`. [`phpunit.xml`](phpunit.xml) mengatur `DB_CONNECTION=sqlite` dan `DB_DATABASE=:memory:`. Pengujian lokal terdokumentasi di [PR #22](https://github.com/SweanQ/panthera-sim/pull/22) dan [PR #24](https://github.com/SweanQ/panthera-sim/pull/24).
