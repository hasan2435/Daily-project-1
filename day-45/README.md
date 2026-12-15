# Day 45 — Kalkulator Ukuran Sepatu Internasional

Proyek harian ke-45: kalkulator ukuran sepatu di terminal. Ubah
ukuran antara EU, US, UK, dan panjang kaki (cm/JP) untuk pria,
wanita, dan anak, cari ukuran dari panjang kaki, atau lihat tabel
ukurannya.

Hanya memakai Python standar, tanpa library tambahan, dan bisa
dijalankan di terminal/VSCode.

## Cara menjalankan

```bash
cd day-45
python3 sepatu.py
python3 sepatu.py ubah --dari eu --nilai 42 --jenis pria
python3 sepatu.py ubah --dari us --nilai 8.5 --jenis wanita
python3 sepatu.py kaki 26.5 --jenis pria
python3 sepatu.py tabel --jenis anak
python3 sepatu.py tabel
```

Jalankan tanpa argumen untuk mode interaktif (menu angka).

## Cara pakai

- `ubah`: ubah satu ukuran ke ukuran lain. Pilihan `--dari` adalah
  `eu`, `us`, `uk`, `cm`, atau `jp`, dan `--jenis` adalah `pria`,
  `wanita`, atau `anak`. Bila nilai tidak ada persis di tabel,
  program menampilkan ukuran terdekat dan memberi catatan.
- `kaki`: cari ukuran dari panjang kaki dalam cm. Program menambah
  ruang jari 0,5 cm secara bawaan; ubah lewat opsi `--ruang`.
  Ukur kaki sore hari sambil berdiri dan ambil kaki yang lebih
  panjang.
- `tabel`: tampilkan tabel ukuran satu jenis, atau semua jenis bila
  `--jenis` dikosongkan.

Angka desimal bisa ditulis dengan titik atau koma di mode
interaktif. Tabel yang dipakai adalah pendekatan umum: ukuran
antar merek bisa berbeda sekitar setengah nomor, jadi hasil
program ini patokan awal sebelum mencoba sepatunya langsung.
