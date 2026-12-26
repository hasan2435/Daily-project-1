# Day 56 — Kalkulator Ukuran Layar & Rasio Aspek

Proyek harian ke-56: kalkulator ukuran layar di terminal. Hitung
lebar dan tinggi fisik layar dari ukuran diagonal (inci) dan rasio
aspek, kerapatan piksel (PPI) dari resolusi, jarak tonton yang
nyaman, rekomendasi ukuran layar dari jarak duduk, dan sederhanakan
rasio aspek dari resolusi apa pun. Berguna saat memilih TV, monitor,
atau membandingkan layar HP sebelum membeli.

Hanya memakai Python standar, tanpa library tambahan.

## Cara menjalankan

```bash
cd day-56
python3 layar.py
python3 layar.py hitung --inci 55 --rasio 16:9 --resolusi 3840x2160
python3 layar.py hitung --inci 27 --rasio 16:9 --resolusi 2560x1440
python3 layar.py rasio --lebar 1920 --tinggi 1080
python3 layar.py ppi --inci 6.7 --resolusi 2400x1080
python3 layar.py jarak --inci 55
python3 layar.py jarak --jarak 2.5
python3 layar.py ukuran
```

Jalankan tanpa argumen untuk mode interaktif (menu angka).

## Perintah

- `hitung` — lebar, tinggi, luas layar, jarak tonton, dan bila
  resolusi diisi: total piksel, PPI, dan penilaian ketajaman.
  Opsi: `--inci` (wajib), `--rasio` (bawaan `16:9`),
  `--resolusi` (contoh `3840x2160`).
- `rasio` — sederhanakan rasio aspek dari `--lebar` dan `--tinggi`
  piksel, lengkap dengan sebutan umumnya (widescreen, ultrawide,
  dan sebagainya).
- `ppi` — kerapatan piksel dari `--inci` dan `--resolusi`,
  termasuk jarak antar piksel dalam mm.
- `jarak` — isi `--inci` untuk jarak tonton yang nyaman, atau
  `--jarak` (meter) untuk rekomendasi ukuran layar yang pas.
- `ukuran` — tabel ukuran layar yang umum dijual (HP, tablet,
  laptop, monitor, TV) beserta dimensi fisik dan PPI contohnya.

## Patokan yang dipakai

- 1 inci = 2,54 cm; ukuran layar selalu diukur diagonal.
- Lebar dan tinggi dihitung dari diagonal dan rasio aspek dengan
  teorema Pythagoras.
- Jarak tonton nyaman memakai sudut pandang sekitar 30-40 derajat,
  kira-kira 1,2 sampai 1,6 kali diagonal layar 16:9.
- PPI di atas 300 sangat tajam, 110-200 cukup untuk monitor meja,
  dan 70-110 wajar untuk TV yang ditonton dari jauh.

## Catatan

Lebar dan tinggi yang dihitung adalah ukuran area gambar saja,
belum termasuk bingkai (bezel) dan kaki TV/monitor. Tambahkan
beberapa cm di tiap sisi saat mengukur muat tidaknya di meja atau
dinding.
