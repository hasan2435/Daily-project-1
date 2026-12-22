# Day 52 — Kalkulator Seduh Kopi

Alat terminal untuk membantu menyeduh kopi dengan takaran yang pas:
hitung rasio kopi : air, lihat resep beberapa metode seduh yang
diskalakan otomatis, perkirakan kandungan kafein, dan jalankan
timer langkah demi langkah.

Hanya memakai pustaka standar Python, tanpa library tambahan.

## Cara menjalankan

```bash
cd day-52
python3 kopi.py
```

Jalankan tanpa argumen untuk mode interaktif (menu angka).

## Contoh perintah

```bash
# Punya 20 gram kopi, rasio 1:15 -> butuh berapa ml air?
python3 kopi.py rasio --kopi 20 --rasio 15

# Mau menyeduh 300 ml air, rasio 1:15 -> butuh berapa gram kopi?
python3 kopi.py rasio --air 300 --rasio 15

# Resep V60 untuk 20 gram kopi
python3 kopi.py metode v60 --kopi 20

# Es kopi susu gula aren untuk 3 porsi
python3 kopi.py metode es-kopi-susu --porsi 3

# Perkiraan kafein dari 20 gram kopi
python3 kopi.py kafein --kopi 20

# Timer seduh V60 (langkah muncul sesuai waktunya)
python3 kopi.py timer v60

# Daftar metode yang tersedia
python3 kopi.py daftar
```

## Metode yang tersedia

| Metode        | Kopi | Air    | Catatan                          |
|---------------|------|--------|----------------------------------|
| `v60`         | 20 g | 300 ml | Pour over, rasio 1:15            |
| `french-press`| 30 g | 450 ml | Rendam 4 menit, gilingan kasar   |
| `aeropress`   | 15 g | 225 ml | Rendam 90 detik lalu tekan       |
| `tubruk`      | 12 g | 180 ml | Gilingan sangat halus + gula     |
| `espresso`    | 18 g | 36 ml  | Hasil 2x berat kopi, 25-30 detik |
| `es-kopi-susu`| 18 g | 60 ml  | + susu 120 ml, gula aren 20 ml   |

## Catatan

- Rasio 1:15 adalah patokan umum seduh manual; 1:12-1:13 lebih
  pekat, 1:16-1:18 lebih ringan. Sesuaikan dengan selera.
- Perkiraan kafein memakai patokan kasar 10 mg per gram kopi.
  Angka sebenarnya tergantung jenis biji, sangrai, dan ekstraksi.
- Timer bisa dihentikan kapan saja dengan Ctrl+C.
