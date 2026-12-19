# Day 49 — Angka Terbilang & Romawi

Proyek harian ke-49: pengubah angka di terminal. Python standar saja,
tanpa library tambahan, bisa dijalankan di terminal/VSCode.

## Fitur

- Ubah angka menjadi kata (terbilang) Bahasa Indonesia, seperti yang
  ditulis di kwitansi: `1500000` menjadi "satu juta lima ratus ribu".
- Mendukung angka negatif, desimal (`12,75` menjadi "dua belas koma
  tujuh lima"), dan bilangan besar sampai di bawah 1 sekstiliun.
- Format nominal rupiah lengkap dengan terbilang kwitansi:
  `Rp1.500.000,00` dan `# Satu Juta Lima Ratus Ribu Rupiah #`.
- Konversi angka Romawi dua arah (1–3999), dengan penolakan bentuk
  tidak baku seperti `IIII` atau `IC`.
- Mode interaktif (menu angka) bila dijalankan tanpa argumen.

Format angka yang diterima: `1500000`, `1.500.000` (titik pemisah
ribuan), `12,75` (koma desimal), dan `12.75` (titik desimal).

## Cara menjalankan

```bash
cd day-49
python3 angka.py
python3 angka.py terbilang 1500000
python3 angka.py terbilang 12,75
python3 angka.py rupiah 1500000
python3 angka.py romawi 2026
python3 angka.py dari-romawi MMXXVI
```

Jalankan tanpa argumen untuk mode interaktif (menu angka).
