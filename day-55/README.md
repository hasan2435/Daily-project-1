# Day 55 — Kalkulator Takaran Beras & Air Masak Nasi

Proyek harian ke-55: kalkulator takaran beras dan air masak nasi
di terminal. Hitung kebutuhan beras dari jumlah orang atau berat
beras yang mau dimasak, lengkap dengan takaran cup rice cooker,
volume air per jenis beras (pulen, pera, merah, cokelat, ketan,
basmati, Jepang), perkiraan nasi matang, biaya per porsi, dan
perkiraan stok beras tahan berapa hari.

Hanya memakai Python standar, tanpa library tambahan.

## Cara menjalankan

```bash
cd day-55
python3 nasi.py
python3 nasi.py hitung --orang 4
python3 nasi.py hitung --orang 10 --porsi 1.5 --jenis pulen --harga-kg 14000
python3 nasi.py hitung --beras 500 --jenis merah
python3 nasi.py stok --stok-kg 25 --orang 4 --kali-sehari 2 --harga-kg 14000
python3 nasi.py jenis
```

Jalankan tanpa argumen untuk mode interaktif (menu angka).

## Opsi `hitung`

- `--orang` — jumlah orang yang makan.
- `--porsi` — porsi per orang (bawaan 1; pakai 1.5 bila porsi besar).
- `--beras` — berat beras mentah dalam gram, sebagai pengganti
  `--orang` bila sudah tahu mau masak berapa gram.
- `--jenis` — jenis beras: `pulen`, `pera`, `merah`, `cokelat`,
  `ketan`, `basmati`, atau `jepang` (bawaan `pulen`).
- `--harga-kg` — harga beras per kg dalam rupiah, untuk hitung
  biaya total dan biaya per porsi.

## Opsi `stok`

- `--stok-kg` — stok beras yang ada dalam kg (wajib).
- `--orang` — jumlah orang (bawaan 1).
- `--porsi` — porsi per orang per kali masak (bawaan 1).
- `--kali-sehari` — masak berapa kali sehari (bawaan 1).
- `--harga-kg` — harga beras per kg untuk hitung biaya harian
  dan bulanan.

## Patokan yang dipakai

- 1 porsi makan orang dewasa = 75 gram beras mentah.
- 1 cup rice cooker = sekitar 180 gram beras.
- 1 gram beras jadi sekitar 2,6 gram nasi matang.
- Rasio air menyesuaikan jenis beras, misalnya pulen 1,2:1 dan
  beras merah 1,8:1.

## Catatan

Takaran ini patokan awal. Hasil akhir tetap dipengaruhi merek
beras, kadar air beras, dan selera (nasi lebih pulen atau lebih
pera). Sesuaikan air sedikit demi sedikit pada masakan berikutnya
bila hasilnya kurang pas.
