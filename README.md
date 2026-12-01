<<<<<<< HEAD
<p align="center"><a href="https://laravel.com" target="_blank"><img src="https://raw.githubusercontent.com/laravel/art/master/logo-lockup/5%20SVG/2%20CMYK/1%20Full%20Color/laravel-logolockup-cmyk-red.svg" width="400" alt="Laravel Logo"></a></p>

<p align="center">
<a href="https://github.com/laravel/framework/actions"><img src="https://github.com/laravel/framework/workflows/tests/badge.svg" alt="Build Status"></a>
<a href="https://packagist.org/packages/laravel/framework"><img src="https://img.shields.io/packagist/dt/laravel/framework" alt="Total Downloads"></a>
<a href="https://packagist.org/packages/laravel/framework"><img src="https://img.shields.io/packagist/v/laravel/framework" alt="Latest Stable Version"></a>
<a href="https://packagist.org/packages/laravel/framework"><img src="https://img.shields.io/packagist/l/laravel/framework" alt="License"></a>
</p>

## About Laravel

Laravel is a web application framework with expressive, elegant syntax. We believe development must be an enjoyable and creative experience to be truly fulfilling. Laravel takes the pain out of development by easing common tasks used in many web projects, such as:

- [Simple, fast routing engine](https://laravel.com/docs/routing).
- [Powerful dependency injection container](https://laravel.com/docs/container).
- Multiple back-ends for [session](https://laravel.com/docs/session) and [cache](https://laravel.com/docs/cache) storage.
- Expressive, intuitive [database ORM](https://laravel.com/docs/eloquent).
- Database agnostic [schema migrations](https://laravel.com/docs/migrations).
- [Robust background job processing](https://laravel.com/docs/queues).
- [Real-time event broadcasting](https://laravel.com/docs/broadcasting).

Laravel is accessible, powerful, and provides tools required for large, robust applications.

## Learning Laravel

Laravel has the most extensive and thorough [documentation](https://laravel.com/docs) and video tutorial library of all modern web application frameworks, making it a breeze to get started with the framework. You can also check out [Laravel Learn](https://laravel.com/learn), where you will be guided through building a modern Laravel application.

If you don't feel like reading, [Laracasts](https://laracasts.com) can help. Laracasts contains thousands of video tutorials on a range of topics including Laravel, modern PHP, unit testing, and JavaScript. Boost your skills by digging into our comprehensive video library.

## Laravel Sponsors

We would like to extend our thanks to the following sponsors for funding Laravel development. If you are interested in becoming a sponsor, please visit the [Laravel Partners program](https://partners.laravel.com).

### Premium Partners

- **[Vehikl](https://vehikl.com)**
- **[Tighten Co.](https://tighten.co)**
- **[Kirschbaum Development Group](https://kirschbaumdevelopment.com)**
- **[64 Robots](https://64robots.com)**
- **[Curotec](https://www.curotec.com/services/technologies/laravel)**
- **[DevSquad](https://devsquad.com/hire-laravel-developers)**
- **[Redberry](https://redberry.international/laravel-development)**
- **[Active Logic](https://activelogic.com)**

## Contributing

Thank you for considering contributing to the Laravel framework! The contribution guide can be found in the [Laravel documentation](https://laravel.com/docs/contributions).

## Code of Conduct

In order to ensure that the Laravel community is welcoming to all, please review and abide by the [Code of Conduct](https://laravel.com/docs/contributions#code-of-conduct).

## Security Vulnerabilities

If you discover a security vulnerability within Laravel, please send an e-mail to Taylor Otwell via [taylor@laravel.com](mailto:taylor@laravel.com). All security vulnerabilities will be promptly addressed.

## License

The Laravel framework is open-sourced software licensed under the [MIT license](https://opensource.org/licenses/MIT).
=======
# Panthera

Aplikasi internal untuk admin dan pegawai usaha sablon. Backend Python, database SQLite, frontend HTML/CSS/JavaScript, invoice PDF menggunakan ReportLab. Tidak memerlukan Node.js atau layanan berbayar untuk menjalankan aplikasi.

## Menjalankan di Windows

1. Klik dua kali **Jalankan Panthera.bat**. Python 3.10 atau lebih baru harus tersedia. Saat pertama dijalankan, pustaka ReportLab dipasang jika belum ada.
2. Buka http://127.0.0.1:8765. Biarkan terminal tetap terbuka selama aplikasi digunakan. Bila browser terbuka sebelum server siap, muat ulang halaman.
3. Buat akun admin pertama. Tidak ada akun atau password bawaan.
4. Buka menu **Tim** untuk membuat akun pegawai.

Alternatif dari terminal dalam folder ini:

```powershell
python -m pip install -r requirements.txt
python app.py
```

## Alur pemakaian

### Pemesanan pelanggan

Buka `/pesan` pada alamat aplikasi, misalnya http://127.0.0.1:8765/pesan. Pelanggan tidak perlu akun staf. Formulir meminta produk, jumlah, warna, ukuran, desain, target selesai, dan kontak. Harga tidak dikarang atau ditentukan oleh pelanggan; admin mengonfirmasinya melalui menu **Permintaan pelanggan**.

Setelah mengirim, pelanggan mendapat kode akses pribadi dan tombol menyimpan bukti permintaan. Kode tersebut digunakan di **Cek pesanan** untuk melihat harga yang dikonfirmasi, pembayaran, sisa tagihan, progres, jumlah revisi, serta mengunduh invoice PDF. Pemegang kode bisa membaca rincian pesanan tersebut, jadi simpan secara pribadi. Tautan tidak dikirim otomatis melalui WhatsApp atau email.

Admin meninjau permintaan, menetapkan harga per pcs dan target yang disepakati, lalu memilih **Konfirmasi & buat pesanan**. Pesanan langsung masuk ke alur internal dengan tahap menunggu DP; tidak perlu mengetik ulang data pelanggan. Permintaan yang sudah dikonfirmasi tidak bisa dikonversi dua kali.

Halaman pelanggan tetap mengikuti alamat server lokal. Untuk pelanggan di luar jaringan, aplikasi perlu dipasang di server dengan HTTPS; belum dipublikasikan ke internet. Upload berkas desain dan pembayaran daring belum tersedia.

### Operasional internal

- **Pesanan:** admin mencatat pelanggan, produk, jumlah, harga per pcs, spesifikasi, target selesai, dan pegawai. Total serta DP minimal dihitung otomatis. Satu pesanan mewakili satu jenis produk; rincian ukuran/warna dapat ditulis di spesifikasi.
- **Pembayaran:** admin mencatat dana yang benar-benar diterima, metode, dan referensi. Pembayaran boleh dicicil, tetapi pesanan tetap terkunci sampai akumulasi pembayaran minimal 50%. Pembulatan DP ke rupiah berikutnya bila total ganjil. Kelebihan pembayaran ditolak.
- **Desain:** desain awal tidak dihitung sebagai revisi. Setiap permintaan perubahan dicatat sebagai satu revisi, maksimal tiga. Revisi keempat ditolak di server, termasuk saat permintaan bersamaan.
- **Persetujuan:** admin mencatat persetujuan desain akhir dari pelanggan. Revisi ditutup setelah disetujui.
- **Produksi:** pegawai yang ditugaskan atau admin memperbarui tahap secara berurutan: desain, antrean sablon, proses sablon, finishing, siap diambil, selesai. Penugasan bisa diubah admin di rincian pesanan. Tahap selesai membutuhkan pelunasan.
- **Invoice:** tombol **Unduh invoice PDF** menghasilkan file PDF langsung dari data pesanan dan pembayaran terbaru, dengan nomor invoice otomatis. Ini invoice operasional, bukan faktur pajak.
- **Kas masuk:** admin memilih rentang tanggal penerimaan dana (WIB), melihat total per metode, lalu mengekspor CSV. Kas dihitung dari pembayaran yang diterima, bukan dari seluruh nilai pesanan.
- **Jejak aktivitas:** perubahan tahap, revisi, persetujuan, penugasan, dan pembayaran menyimpan nama pencatat dan waktu.

## Hak akses

| Tindakan | Admin | Pegawai |
| --- | --- | --- |
| Melihat pesanan dan invoice | Ya | Ya |
| Mencatat pesanan dan pembayaran | Ya | Tidak |
| Mencatat revisi dan progres | Semua pesanan | Pesanan yang ditugaskan |
| Menyetujui desain pelanggan | Ya | Tidak |
| Mengelola akun dan penugasan | Ya | Tidak |
| Melihat/mengekspor laporan kas | Ya | Tidak |

## Data dan penggunaan lokal

Database dibuat otomatis di `data/panthera.db` saat server pertama kali dijalankan. Tidak ada data contoh di database kerja. Data tetap ada setelah browser atau aplikasi ditutup. Password disimpan sebagai hash scrypt; sesi kedaluwarsa setelah 12 jam; perubahan data memerlukan token CSRF. Validasi bisnis dilakukan oleh server.

Untuk mencadangkan, hentikan server dengan Ctrl+C lalu salin seluruh folder `data` ke lokasi cadangan. Untuk memulihkan, hentikan server lalu ganti folder `data` dengan cadangan yang dipilih. Jangan menggabungkan database secara manual.

Aplikasi secara bawaan hanya menerima koneksi dari komputer ini. Untuk beberapa perangkat dalam jaringan lokal tepercaya, administrator jaringan dapat mengatur `PANTHERA_HOST=0.0.0.0` dan firewall, lalu perangkat lain mengakses IP komputer server pada port 8765. Untuk penggunaan jaringan dengan data nyata, pasang HTTPS dan server WSGI produksi; peluncur bawaan memakai server lokal Python dan belum dikonfigurasi untuk internet publik. Semua perangkat harus menggunakan server dan database yang sama.

Variabel opsional: `PANTHERA_HOST`, `PANTHERA_PORT`, `PANTHERA_DB`. Pengaturan database pengujian terpisah menjaga data kerja tetap bersih.

Pencatatan pembayaran dilakukan manual oleh admin; aplikasi tidak terhubung ke rekening, payment gateway, WhatsApp, atau marketplace. Berkas desain belum diunggah melalui aplikasi. Penghapusan transaksi, koreksi pembayaran/refund, pemulihan password, dan pengeluaran kas belum disediakan.

## Pengujian

```powershell
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

Pengujian menggunakan database sementara terpisah. Mencakup penguncian DP, pembulatan, revisi maksimal, permintaan bersamaan, hak akses, penugasan, tahapan produksi, pelunasan, transaksi ganda, CSV, PDF, CSRF, sesi, dan pembatasan percobaan login.
>>>>>>> 19b8952 (Initial commit)
