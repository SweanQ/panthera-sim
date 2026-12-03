# Panthera Catalog v5 — mulai di sini

Ekstrak ZIP ke folder baru. Jika sudah ada data transaksi, hentikan server lama terlebih dahulu, lalu salin folder `data` lama ke folder proyek ini sebelum menjalankan. ZIP ini sengaja tidak menyertakan database kerja. Server akan membuat database kosong jika tidak ada.

Klik dua kali `Jalankan Panthera.bat`. Launcher v5 memakai port **8767** supaya tidak tertukar dengan server lama di 8766; browser dibuka hanya setelah server berhasil bind. Alternatif PowerShell:

```powershell
python -m pip install -r requirements.txt
$env:PANTHERA_PORT = "8767"
python app.py --open-browser
```

Halaman pelanggan: http://127.0.0.1:8767/pesan (tanpa hash untuk beranda). Admin: http://127.0.0.1:8767/. Tanpa variabel port, `python app.py` default 8767. Footer pelanggan menampilkan `Katalog v5`.

Beranda memakai GIF Nongkrong non-looping, tiga ilustrasi model full-body transparan, serta frame statis untuk reduced motion. Seluruh foto asli tetap disimpan di `static/assets/`, termasuk foto model 1312 terbaru. Empat desain memiliki halaman detail dan pengisian awal formulir. Harga belum ditetapkan; mockup kaos polos hanya dipakai untuk pilihan warna dan inspirasi.

## Dokumentasi versi sebelumnya

# Panthera

Aplikasi internal untuk admin dan pegawai usaha sablon. Backend Python, database SQLite, frontend HTML/CSS/JavaScript, invoice PDF menggunakan ReportLab. Tidak memerlukan Node.js atau layanan berbayar untuk menjalankan aplikasi.

## Menjalankan di Windows

1. Klik dua kali **Jalankan Panthera.bat**. Python 3.10 atau lebih baru harus tersedia. Saat pertama dijalankan, pustaka ReportLab dipasang jika belum ada.
2. Buka http://127.0.0.1:8767. Biarkan terminal tetap terbuka selama aplikasi digunakan. Bila browser terbuka sebelum server siap, muat ulang halaman.
3. Buat akun admin pertama. Tidak ada akun atau password bawaan.
4. Buka menu **Tim** untuk membuat akun pegawai.

Alternatif dari terminal dalam folder ini:

```powershell
python -m pip install -r requirements.txt
python app.py
```

## Alur pemakaian

### Pemesanan pelanggan

Buka `/pesan` pada alamat aplikasi, misalnya http://127.0.0.1:8767/pesan. Pelanggan tidak perlu akun staf. Formulir meminta produk, jumlah, warna, ukuran, desain, target selesai, dan kontak. Harga tidak dikarang atau ditentukan oleh pelanggan; admin mengonfirmasinya melalui menu **Permintaan pelanggan**.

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

Aplikasi secara bawaan hanya menerima koneksi dari komputer ini. Untuk beberapa perangkat dalam jaringan lokal tepercaya, administrator jaringan dapat mengatur `PANTHERA_HOST=0.0.0.0` dan firewall, lalu perangkat lain mengakses IP komputer server pada port 8767. Untuk penggunaan jaringan dengan data nyata, pasang HTTPS dan server WSGI produksi; peluncur bawaan memakai server lokal Python dan belum dikonfigurasi untuk internet publik. Semua perangkat harus menggunakan server dan database yang sama.

Variabel opsional: `PANTHERA_HOST`, `PANTHERA_PORT`, `PANTHERA_DB`. Pengaturan database pengujian terpisah menjaga data kerja tetap bersih.

Pencatatan pembayaran dilakukan manual oleh admin; aplikasi tidak terhubung ke rekening, payment gateway, WhatsApp, atau marketplace. Berkas desain belum diunggah melalui aplikasi. Penghapusan transaksi, koreksi pembayaran/refund, pemulihan password, dan pengeluaran kas belum disediakan.

## Pengujian

```powershell
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

Pengujian menggunakan database sementara terpisah. Mencakup penguncian DP, pembulatan, revisi maksimal, permintaan bersamaan, hak akses, penugasan, tahapan produksi, pelunasan, transaksi ganda, CSV, PDF, CSRF, sesi, dan pembatasan percobaan login.

## Struktur proyek setelah perapian

- `app.py`: peluncur server dan entrypoint WSGI.
- `panthera/`: konfigurasi, koneksi database, validasi, routing, akun, pesanan, pelanggan, kas, dan invoice.
- `static/`: HTML, CSS, JavaScript dan aset gambar. `base.css` dipertahankan untuk kompatibilitas rute lama; tidak diimpor oleh halaman aktif.
- `tests/`: pengujian otomatis dengan database sementara.
- `docs/`: dokumentasi produk, desain, riwayat verifikasi, dan log desain lama.
- `data/`: SQLite lokal. Jangan commit atau membagikan database kerja.

Tidak ada perubahan skema atau migrasi database. Untuk memperbarui instalasi yang sudah dipakai, hentikan server, cadangkan folder `data`, lalu salin folder data asli ke instalasi baru. Jangan menimpa database kerja dengan database kosong dari paket.

Riwayat pemeriksaan sebelum perapian ada di `docs/VERIFIKASI.md`; pemeriksaan perapian ada di `docs/PERAPIAN.md`.

## Showcase dan halaman login baru

Halaman `/pesan` kini membuka Beranda publik. Navigasi menyediakan `#koleksi`, `#inspirasi`, `#pesan` (formulir), dan `#lacak` (cek pesanan). Pilihan detail warna di koleksi dapat mengisi produk dan warna pada formulir. Tiga contoh warna berasal dari potongan mockup yang sudah ada, bukan foto portofolio atau daftar stok. Inspirasi menunjukkan ilustrasi posisi sablon. Harga dan spesifikasi tetap dikonfirmasi admin.

Halaman `/` menampilkan login staf dengan layout layar penuh, branding gelap, form terang, serta tombol lihat/sembunyikan password. Aturan akses, endpoint API, dan skema database tidak berubah. Perubahan ini tidak menambah pembayaran daring, pengelolaan katalog melalui admin, maupun upload desain.

Verifikasi pembaruan: 19 pengujian backend lulus, sintaks JavaScript lulus, dan sembilan rute halaman, CSS, JavaScript, serta aset diperiksa dengan respons HTTP 200 menggunakan database sementara. Chromium headless mengalami timeout; pemeriksaan visual, interaksi browser dan responsivitas belum terverifikasi ulang. Tidak menggunakan Playwright.

## Navigasi ringkas dan showcase Nongkrong

Lihat `docs/NAVIGASI.md`. Logo pelanggan menuju beranda, setiap kartu koleksi punya satu tautan, dan detail Nongkrong menampilkan depan/belakang bersama serta foto pemakaian.


## Katalog v4 — foto model

Pada layar desktop minimal 1500 piksel CSS, foto model tampak depan dan belakang mengapit hero GIF. Pada layar yang lebih sempit, keduanya berada berdampingan di bawah hero. Detail koleksi Nongkrong menampilkan kedua foto. Seluruh katalog lama dan aturan bisnis dipertahankan. Foto depan disalin dari aset pengguna; foto belakang menggunakan file yang identik dengan unggahan terbaru. Pada versi v4 port launcher adalah 8766; versi v5 memakai 8767.

## Katalog v5 (24 November 2026)

- Hero menampilkan tiga ilustrasi model full-body transparan (Nongkrong depan/belakang dan 1312 depan). Aset dibuat dengan AI berdasarkan foto yang diberikan, sehingga detail grafis dan bagian kaki dapat berbeda dari foto asli. Seluruh foto asli tetap tersedia; foto model 1312 ditambahkan pada detail produk.
- Layar lebar menampilkan model di sisi kiri/kanan, layar lebih sempit menempatkan ketiganya di bawah hero. Gradasi emas lembut dan bayangan menyatukan model dengan latar.
- GIF tanpa ekstensi loop; tampil sekali pada kunjungan pertama ke beranda dalam satu dokumen. Navigasi kembali ke beranda menampilkan frame akhir; refresh browser dapat memutar ulang sekali. Preferensi reduced motion menampilkan frame akhir langsung. Tombol putar/jeda dihapus.
- Dashboard admin menggunakan transisi fade/slide 220 ms setelah konten berhasil dimuat; preferensi reduced motion dihormati.
- Port bawaan dan launcher: 8767. ZIP berisi file proyek langsung (tidak bertingkat), tanpa database kerja. Cadangkan data lama dan salin folder data sebelum menjalankan jika ingin meneruskan transaksi.
