# Day 44 — Kalkulator Konsumsi BBM

Proyek harian ke-44: kalkulator konsumsi bahan bakar kendaraan di
terminal. Hitung konsumsi dari jarak dan liter yang terpakai,
perkiraan liter dan biaya sebuah perjalanan (termasuk patungan
penumpang), jarak tempuh dari isi tangki, dan bandingkan dua
kendaraan mana yang lebih hemat.

Hanya memakai Python standar, tanpa library tambahan, dan bisa
dijalankan di terminal/VSCode.

## Cara menjalankan

```bash
cd day-44
python3 bbm.py
python3 bbm.py konsumsi --jarak 320 --liter 25 --harga 10000
python3 bbm.py perjalanan --jarak 150 --konsumsi 12.8 --harga 10000 --penumpang 3
python3 bbm.py tangki --kapasitas 36 --konsumsi 12.8 --sisa 25 --harga 10000
python3 bbm.py banding --jarak 500 --harga 10000 --a 12 --b 15
```

Jalankan tanpa argumen untuk mode interaktif (menu angka).

## Yang dihitung

- `konsumsi`: km per liter dan liter per 100 km dari jarak tempuh
  dan BBM terpakai, plus total biaya dan biaya per km bila harga
  diisi. Cara ukur paling akurat: isi penuh, catat odometer, pakai
  kendaraan, lalu isi penuh lagi — liter pengisian kedua adalah
  BBM yang terpakai untuk jarak di antara dua pengisian itu.
- `perjalanan`: liter yang dibutuhkan dari jarak dan konsumsi
  kendaraan, perkiraan biaya, dan patungan per penumpang.
- `tangki`: jarak yang bisa ditempuh dari sisa BBM sekarang, jarak
  satu tangki penuh, dan biaya isi sampai penuh.
- `banding`: liter dan biaya dua kendaraan untuk jarak yang sama,
  lalu mana yang lebih hemat dan selisihnya.

Angka desimal bisa ditulis dengan titik atau koma di mode
interaktif. Hasilnya perkiraan: konsumsi nyata berubah mengikuti
kondisi jalan, beban, dan gaya berkendara.
