# Day 47 — Pencatat Mood & Jurnal Harian

Proyek harian ke-47: pencatat mood dan jurnal harian di terminal.
Catat suasana hati (skala 1-5), tingkat energi (skala 1-5), dan
catatan singkat setiap hari, lalu lihat daftar dan statistiknya
untuk 7 atau 30 hari terakhir. Data tersimpan lokal di berkas
`mood.json` di folder yang sama dengan program.

Hanya memakai Python standar, tanpa library tambahan, dan bisa
dijalankan di terminal/VSCode.

## Cara menjalankan

```bash
cd day-47
python3 mood.py
python3 mood.py tambah --mood 4 --energi 3 --catatan "Hari yang produktif"
python3 mood.py tambah --tanggal 2026-12-17 --mood 5
python3 mood.py daftar --hari 7
python3 mood.py statistik --hari 30
python3 mood.py hapus --tanggal 2026-12-17
```

Jalankan tanpa argumen untuk mode interaktif (menu angka).

## Cara pakai

- `tambah`: tambah catatan baru. `--mood` wajib diisi (1-5),
  `--energi` (1-5) dan `--catatan` opsional. Tanggal bawaan adalah
  hari ini; pakai `--tanggal YYYY-MM-DD` untuk tanggal lain.
  Mencatat lagi pada tanggal yang sama akan memperbarui catatan
  tanggal itu, bukan membuat entri ganda.
- `daftar`: tampilkan catatan dalam `--hari` hari terakhir
  (bawaan 7 hari), urut dari yang paling lama.
- `statistik`: rata-rata mood dan energi, hari terbaik dan
  terburuk, serta runtutan hari tercatat berturut-turut dalam
  `--hari` hari terakhir (bawaan 30 hari).
- `hapus`: hapus catatan pada tanggal tertentu.

Skala mood: 1 sangat buruk, 2 buruk, 3 biasa saja, 4 baik,
5 sangat baik. Skala energi: 1 sangat lelah sampai 5 sangat bugar.
Berkas `mood.json` dibuat otomatis saat pertama kali mencatat;
hapus berkas itu bila ingin mulai dari awal.
