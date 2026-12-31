# Day 61 — Kalkulator Benih, Jarak Tanam & Pupuk

Proyek harian ke-61: kalkulator kebun di terminal. Hitung jumlah
tanaman dari ukuran lahan dan jarak tanam, kebutuhan benih beserta
cadangannya, kebutuhan pupuk dari dosis per tanaman, dan perkiraan
hasil panen beserta harga impasnya.

Hanya memakai Python standar, tanpa library tambahan.

## Cara menjalankan

```bash
cd day-61
python3 kebun.py
python3 kebun.py tanaman --panjang 10 --lebar 5 --jarak-baris 60 --jarak-tanam 50
python3 kebun.py tanaman --panjang 10 --lebar 5 --jenis cabai
python3 kebun.py tanaman --panjang 20 --lebar 10 --jenis jagung --benih-per-lubang 2 --cadangan 15
python3 kebun.py pupuk --tanaman 160 --dosis 10 --kali 3 --harga-per-kg 12000 --kemasan 25
python3 kebun.py panen --tanaman 160 --hasil 0.8 --harga-per-kg 25000 --biaya 500000
python3 kebun.py jenis
```

Jalankan tanpa argumen untuk mode interaktif (menu angka).

## Perintah

- `tanaman` — jumlah lubang tanam dari `--panjang` dan `--lebar`
  lahan (meter) serta jarak tanam dalam cm. Jarak bisa diisi lewat
  `--jarak-baris` dan `--jarak-tanam`, atau memakai patokan umum
  lewat `--jenis` (cabai, tomat, terong, jagung, kangkung, bayam,
  sawi, timun, buncis, kacang-panjang). Opsi lain:
  `--benih-per-lubang` (bawaan 1), `--cadangan` persen benih
  tambahan (bawaan 10), dan `--gram-per-1000` berat 1000 biji
  untuk mengubah kebutuhan benih menjadi gram.
- `pupuk` — total pupuk dari `--tanaman`, `--dosis` gram per
  tanaman, dan `--kali` aplikasi. Tambahkan `--harga-per-kg`
  untuk perkiraan biaya dan `--kemasan` (kg) untuk tahu berapa
  kemasan yang perlu dibeli beserta sisanya.
- `panen` — total panen dari `--tanaman` dan `--hasil` kg per
  tanaman. Tambahkan `--harga-per-kg` dan `--biaya` untuk
  pendapatan kotor, selisih laba/rugi, dan harga impas per kg.
- `jenis` — daftar jarak tanam umum yang dipakai `--jenis`.

## Patokan yang dipakai

- Jumlah baris = panjang lahan dibagi jarak antarbaris, jumlah
  tanaman per baris = lebar lahan dibagi jarak antartanaman,
  keduanya dibulatkan ke bawah. Tepi lahan (galengan, jalan,
  saluran air) belum dikurangi, jadi kurangi dulu ukuran lahan
  bila ada bagian yang tidak ditanami.
- Jarak tanam per jenis adalah angka umum untuk perencanaan.
  Kebutuhan sebenarnya bergantung varietas, musim, dan kesuburan
  tanah — ikuti anjuran pada kemasan benih dan penyuluh setempat.
- Cadangan benih menutup benih yang tidak tumbuh dan kebutuhan
  sulam; 10-20% adalah kisaran yang lazim dipakai.

## Catatan

Hasilnya perkiraan untuk perencanaan tanam, bukan jaminan hasil
panen. Dosis pupuk dan hasil per tanaman sangat bergantung pada
kondisi lahan dan perawatan.
