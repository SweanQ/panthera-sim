# Tampilan Panthera

Identitas: logo PNG putih dan emas dari pengguna, 24 November 2026. Logo tetap memakai file asli; CSS mengatur area tampil agar ruang transparan di tepi tidak mengecilkan lambang. Jangan mengganti atau menggambar ulang bentuk logonya.

## Pengguna dan tugas

Admin mencatat pesanan, mengonfirmasi harga, menerima pembayaran, dan memantau kas. Pegawai memperbarui revisi dan produksi sesuai penugasan. Pelanggan mengirim detail pesanan dan mengecek perkembangannya dengan kode akses. Pemetaan ini berasal dari kode aplikasi, bukan hasil wawancara pengguna.

## Warna

| Peran | Nilai | Pemakaian |
| --- | --- | --- |
| Emas logo | #f9b50c | Tombol utama dan tab aktif |
| Arang | #1c2022 | Header serta bidang di belakang logo putih |
| Teks | #202324 | Isi, judul, dan angka |
| Teks sekunder | #5e6669 | Keterangan pada latar terang |
| Halaman | #f5f6f7 | Dasar area kerja |
| Permukaan | #ffffff | Formulir dan tabel |
| Peringatan | #785000 / #fff0c4 | Pesanan menunggu DP |
| Berhasil | #246044 / #e5f2e9 | Status selesai dan tahap yang sudah dilewati |
| Kesalahan | #a82b32 / #fff0f0 | Pesan kesalahan |

Seluruh warna dan font berada dalam static/tokens.css. Warna status selalu disertai teks. Emas tidak dipakai sebagai teks kecil pada latar putih; tautan memakai emas gelap.

## Tipografi dan ruang

Segoe UI dengan fallback Arial untuk aplikasi lokal Windows. Isi 16px, label 14px, judul dashboard sekitar 33px. Angka uang memakai tabular numerals. Lebar konten dibatasi 1280px. Jarak mengikuti skala 4, 8, 12, 16, 24, 40, 64px.

## Komponen

Tombol utama: emas dengan teks arang. Tombol pendukung: putih dengan garis abu-abu. Tinggi minimal 44px, fokus terlihat, status nonaktif meredup, status pemrosesan memakai aria-busy. Formulir mempertahankan label di atas isian dan pesan kesalahan di dekat tindakan. Tabel memakai garis horizontal; di layar kecil kolom identitas tetap menempel saat digeser. Navigasi tugas memakai tab yang dapat digeser. Tidak ada animasi masuk halaman.

## Responsif

Pada lebar 900px, panel rincian menjadi satu kolom dan ringkasan dashboard menjadi dua kolom. Pada 700px formulir pelanggan dan ringkasannya bertumpuk. Pada 600px formulir internal dan halaman masuk menjadi satu kolom. Preferensi pengurangan gerak menonaktifkan transisi.

## Aset dan batas klaim

Logo pengguna: static/assets/logo-panthera.png. Gambar baju tetap mockup sementara dan tetap diberi keterangan. Harga, jumlah pesanan, pembayaran, dan progres berasal dari data aplikasi. Tidak ada testimonial atau angka usaha tambahan.

## Panduan yang digunakan

- Impeccable: https://github.com/pbakaus/impeccable
- Hallmark: skill lokal versi 2.0.0; fokus pada layar aplikasi dan pemeriksaan statis.
- Design system dan user research: https://github.com/anthropics/knowledge-work-plugins/tree/main/design/skills
- Struktur dokumentasi sistem visual: https://github.com/VoltAgent/awesome-design-md
- Penulisan: anti-ai-slop-writing lokal; sumber anti-slop-writing-id tidak berhasil diunduh.

Validasi tidak memakai Playwright, sesuai permintaan pengguna.

## Perapian lanjutan

Ringkasan angka memakai kartu terpisah; tabel, formulir dan panel memiliki batas visual yang konsisten. Header desktop dipadatkan menjadi minimal 88px. Ringkasan pelanggan memakai panel putih dan tetap bertumpuk pada layar kecil. Pemeriksaan perapian tercatat di `../PERAPIAN.md`.
