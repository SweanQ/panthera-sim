# Hasil verifikasi Panthera

Pemeriksaan dilakukan 20 November 2026 dengan database uji terpisah dari data kerja.

- 14 pengujian backend lulus, termasuk batas DP 50%, revisi maksimal 3, akses admin/pegawai, penugasan, pembayaran ganda, kelebihan pembayaran, dan permintaan bersamaan.
- Sintaks Python dan JavaScript lulus pemeriksaan.
- Browser: akun admin dibuat, pesanan dicatat, DP 50% membuka desain, revisi tercatat, desain disetujui, dan pesanan berpindah ke antrean sablon.
- Browser: nilai kas masuk sesuai pembayaran yang dicatat; tampilan tabel pesanan dan kas diperiksa secara visual.
- Responsif: pada viewport 390 piksel, lebar dokumen 375 piksel, tanpa luapan halaman horizontal. Tabel lebar dapat digeser di dalam areanya.
- Endpoint HTTP invoice mengembalikan PDF dengan nama file yang benar. PDF satu halaman dirender dan diperiksa; jumlah, harga, total, pembayaran, dan sisa sesuai. Alat unduhan browser mengalami timeout, sehingga unduhan diverifikasi melalui HTTP terautentikasi.
- Endpoint CSV mengembalikan laporan dengan nominal pembayaran dan nomor pesanan yang benar.
- Pemeriksaan statis desain: 0 FAIL, 0 REFLEX, 0 WARN. Render otomatis Hallmark tidak tersedia karena puppeteer-core tidak terpasang; pemeriksaan visual menggunakan browser aplikasi.

Database kerja tidak berisi akun atau pesanan uji. Akun admin dibuat sendiri saat pertama membuka aplikasi. Pengujian deployment publik, HTTPS, dan akses beberapa perangkat melalui LAN tidak dilakukan.

## Pembaruan halaman pelanggan, 21 November 2026

- Total 18 pengujian lulus: 14 aturan internal dan 4 pengujian alur pelanggan.
- Browser: formulir pelanggan berhasil mengirim permintaan; permintaan muncul di antrean admin; konfirmasi harga membuat pesanan; halaman pelanggan menampilkan tagihan Rp2.040.000 dan DP minimal Rp1.020.000 untuk data uji 24 pcs x Rp85.000.
- Kode akses acak diperlukan untuk status dan invoice; endpoint daftar permintaan hanya dapat dibaca admin. Catatan internal pembayaran tidak dimasukkan ke invoice pelanggan.
- Permintaan ulang dengan kode dan data yang sama tidak membuat duplikat. Data berbeda dengan kode sama ditolak. Konfirmasi admin kedua ditolak. Permintaan dibatasi lima per 15 menit per alamat jaringan.
- Generator invoice diperbarui agar spesifikasi panjang dapat mengalir di luar tabel produk. PDF pelanggan diuji lewat ekstraksi teks dan pemeriksaan nilai.

## Penyesuaian logo, 24 November 2026

Logo pengguna dipasang tanpa perubahan isi PNG. Header memakai arang gelap, tindakan utama memakai emas logo (#f9b50c), dan area kerja terang. Dashboard, halaman masuk, serta halaman pelanggan memakai token visual yang sama.

- 18 pengujian backend lulus memakai database sementara; sintaks Python dan dua file JavaScript lulus.
- Pemeriksaan statis Hallmark pada lima file aktif: 0 FAIL, 0 REFLEX, 0 WARN; satu catatan tombol header dijelaskan sebagai tindakan sekunder netral. Lima tautan HTML yang terekam tetap tersedia. Pemeriksaan ini tidak mencakup seluruh formulir dinamis.
- Pratinjau visual memakai Chrome headless dan protokol Chrome langsung, tanpa Playwright. Halaman pelanggan diperiksa pada 1440, 390, dan 320 piksel; halaman masuk dan dashboard pada 1440 dan 390 piksel. Rincian pesanan dan kas diperiksa pada desktop. Halaman yang diperiksa tidak melebar keluar viewport; tidak ada exception JavaScript yang tertangkap.
- Dashboard pratinjau memakai empat pesanan berlabel contoh di database terpisah dalam folder tmp. Data tersebut tidak dimasukkan ke project kerja atau ZIP.
- Render otomatis Hallmark tidak berjalan karena puppeteer-core tidak terpasang; pemeriksaan visual dilakukan terpisah dengan Chrome.
- Pengujian ini tidak mencakup deployment publik, seluruh alur interaksi browser, atau akses LAN.

## Katalog v5

20 pengujian backend lulus, termasuk rute aset transparan dan GIF tanpa ekstensi loop. Sintaks kedua JavaScript valid. Pemeriksaan logika home melalui Node.js dengan DOM tiruan memastikan kunjungan pertama memilih GIF dan kunjungan berikutnya memilih frame diam; tombol jeda tidak ada. HTTP server aktual mengembalikan 200 untuk aset model 1312. Screenshot Chromium timeout, sehingga layout visual dan efek transisi dashboard belum terverifikasi di browser aktual. Launcher Windows belum diuji pada Windows.
