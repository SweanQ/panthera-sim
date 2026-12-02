# Perapian Panthera — 24 November 2026

## Perubahan

- Backend monolitik dipisahkan berdasarkan tanggung jawab ke paket `panthera/`; `app.py` tetap menjadi entrypoint dan peluncur Windows tetap tersedia.
- Dokumentasi dan log desain dipindahkan ke `docs/`, aset ke `static/assets/`, dan pengujian ke `tests/`. `base.css` lama tetap tersedia agar rute statis tidak berubah.
- Ringkasan dashboard memakai kartu terpisah; tabel, panel, formulir, dan ringkasan pelanggan memakai border dan radius konsisten. Header diringkas; warna invoice diselaraskan dengan emas Panthera. Logo dan mockup tidak dimodifikasi.
- Input catatan pada pembayaran berulang divalidasi sebelum dibandingkan; kode pelacakan yang tidak sesuai format ditolak sebelum pemanggilan API.
- Tidak ada fitur bisnis baru, perubahan skema, atau deployment publik. Database dalam paket merupakan salinan database unggahan yang kosong; hash SHA-256 sama. Jangan mengganti database instalasi aktif dengan salinan kosong ini.

## Pemeriksaan perapian

- 19 pengujian backend lulus (18 bawaan + 1 regresi untuk catatan pembayaran duplikat), menggunakan database sementara.
- Kompilasi Python dan pemeriksaan sintaks kedua JavaScript lulus.
- HTTP lokal: `/`, `/pesan`, `/style.css`, `/customer.css`, dan kedua URL aset gambar mengembalikan 200.
- Pengujian dilakukan di Linux dengan Python 3.13.5, ReportLab 4.4.9, dan pypdf 5.9.0. Versi dependency asli pada requirements dipertahankan dan belum diuji ulang di sini.
- Chromium headless mengalami timeout ketika mengambil screenshot; pemeriksaan visual, responsivitas aktual, dan interaksi browser belum dapat dikonfirmasi ulang. Playwright tidak digunakan. Peluncur BAT belum dijalankan di Windows dalam sesi ini.
