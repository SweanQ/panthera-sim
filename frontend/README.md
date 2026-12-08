# Panthera Frontend

Katalog React + Vite menggunakan Laravel 12 di root repositori sebagai backend.

## Menjalankan katalog

Siapkan koneksi MySQL Laravel di file lokal `.env`. Jalankan `php artisan migrate` pada database proyek. Untuk database pengembangan baru, jalankan `php artisan db:seed` agar tersedia produk contoh. Mulai Laravel dari root repositori.

```sh
php artisan serve --host=127.0.0.1 --port=8000
```

Di terminal terpisah, gunakan Node.js 20.19+ atau 22.12+ dan jalankan:

```sh
cd frontend
npm ci
npm run dev
```

Buka http://localhost:5173. Vite meneruskan `/api/products` ke Laravel di `http://127.0.0.1:8000`. Untuk alamat Laravel yang berbeda, atur variabel lingkungan `PANTHERA_API_TARGET` sebelum menjalankan Vite. Di PowerShell, contohnya `$env:PANTHERA_API_TARGET = 'http://127.0.0.1:8011'`.

## Build dan preview

```sh
npm run build
npm run preview
```

Laravel perlu tetap berjalan selama preview. Saat hasil build dipasang pada server produksi, konfigurasi server perlu meneruskan `/api/*` pada origin yang sama ke Laravel.

## Data dan aset

Kartu katalog menampilkan nama, bahan, dan harga dasar dari respons `GET /api/products`. Logo dan foto contoh pada bagian pembuka berasal dari aset Panthera dalam `src/assets`. Skema produk saat ini belum menyimpan gambar per produk.
