# Day 46 — Kalkulator Kebutuhan Air Minum Harian

Proyek harian ke-46: kalkulator kebutuhan air minum di terminal.
Hitung perkiraan kebutuhan cairan harian dari berat badan, tingkat
aktivitas, durasi olahraga, dan iklim, lalu buat jadwal minum per
gelas dari jam bangun sampai jam tidur.

Hanya memakai Python standar, tanpa library tambahan, dan bisa
dijalankan di terminal/VSCode.

## Cara menjalankan

```bash
cd day-46
python3 minum.py
python3 minum.py hitung --berat 70
python3 minum.py hitung --berat 70 --aktivitas sedang --olahraga 60 --iklim panas --jadwal
python3 minum.py jadwal --total 2800 --bangun 06:00 --tidur 22:00
python3 minum.py tabel --aktivitas sedang
```

Jalankan tanpa argumen untuk mode interaktif (menu angka).

## Cara pakai

- `hitung`: hitung kebutuhan cairan harian. Patokan dasarnya
  35 ml per kg berat badan, ditambah penyesuaian aktivitas
  (sedang +350 ml, berat +700 ml), olahraga (+600 ml per jam),
  iklim panas (+500 ml), hamil (+300 ml), dan menyusui (+700 ml).
  Tambahkan `--jadwal` untuk langsung melihat jadwal minumnya,
  dengan `--bangun` dan `--tidur` dalam format JJ:MM.
- `jadwal`: bagi total cairan harian menjadi jadwal gelas yang
  merata dari jam bangun sampai jam tidur. Isi satu gelas bawaan
  250 ml, ubah lewat opsi `--gelas`.
- `tabel`: tampilkan kebutuhan menurut berat badan 40-100 kg untuk
  tingkat aktivitas dan iklim tertentu.

Angka desimal bisa ditulis dengan titik atau koma di mode
interaktif. Hasil program ini perkiraan umum untuk orang dewasa
sehat, bukan saran medis: sebagian cairan juga datang dari makanan
dan minuman lain, dan kebutuhan tiap orang bisa berbeda. Bila punya
kondisi kesehatan tertentu, ikuti anjuran tenaga kesehatan.
