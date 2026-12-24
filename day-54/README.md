# Day 54 — Kalkulator Kebutuhan Keramik Lantai

Proyek harian ke-54: kalkulator kebutuhan keramik di terminal.
Masukkan ukuran ruangan dan ukuran keramik, lalu dapatkan jumlah
keping dan dus yang perlu dibeli (sudah termasuk cadangan potongan
dan pecah), perkiraan semen, pasir, dan nat, serta total biaya bila
harga dan upah pasang diisi. Bisa juga membandingkan semua ukuran
keramik umum untuk ruangan yang sama.

Hanya memakai Python standar, tanpa library tambahan.

## Cara menjalankan

```bash
cd day-54
python3 keramik.py
python3 keramik.py hitung --panjang 4 --lebar 3 --keramik 40x40
python3 keramik.py hitung --panjang 5 --lebar 4 --keramik 60x60 --isi-dus 4 --harga-dus 180000 --upah 50000
python3 keramik.py banding --panjang 4 --lebar 3
python3 keramik.py ukuran
```

Jalankan tanpa argumen untuk mode interaktif (menu angka).

## Opsi `hitung`

- `--panjang` — panjang ruangan dalam meter (wajib).
- `--lebar` — lebar ruangan dalam meter (wajib).
- `--keramik` — ukuran keramik dalam cm, contoh `40x40` atau
  `30x60` (bawaan `40x40`).
- `--isi-dus` — isi keping per dus. Bila tidak diisi, dipakai isi
  umum dari daftar ukuran (cek kemasan, bisa beda antar merek).
- `--cadangan` — cadangan potongan/pecah dalam persen
  (bawaan 10).
- `--harga-dus` — harga satu dus dalam rupiah.
- `--harga-keping` — harga satu keping, bila beli eceran.
- `--upah` — upah pasang per m2 dalam rupiah.

## Catatan

Perkiraan semen, pasir, dan nat adalah angka kasar untuk gambaran
awal belanja bahan, bukan pengganti hitungan tukang. Ketebalan
adukan dan kondisi lantai dasar sangat memengaruhi kebutuhan
sebenarnya.
