# Day 59 — Kalkulator Tangki Air & Pompa

Proyek harian ke-59: kalkulator tangki air (tandon) dan pompa di
terminal. Hitung kebutuhan air rumah tangga per hari dan saran
ukuran tangki yang umum dijual, volume tangki silinder atau kotak
dari ukurannya, berapa lama air di tangki bertahan tanpa diisi
ulang, serta waktu pengisian oleh pompa dari debitnya.

Hanya memakai Python standar, tanpa library tambahan.

## Cara menjalankan

```bash
cd day-59
python3 tangki.py
python3 tangki.py hitung --orang 4
python3 tangki.py hitung --orang 6 --liter-per-orang 150 --hari 2
python3 tangki.py volume --bentuk silinder --diameter 90 --tinggi 120
python3 tangki.py volume --bentuk kotak --panjang 100 --lebar 80 --tinggi 100
python3 tangki.py tahan --kapasitas 1000 --orang 4
python3 tangki.py pompa --kapasitas 1000 --debit 25
python3 tangki.py pompa --kapasitas 1000 --target-menit 30
python3 tangki.py ukuran
```

Jalankan tanpa argumen untuk mode interaktif (menu angka).

## Perintah

- `hitung` — kebutuhan air dari `--orang` (wajib),
  `--liter-per-orang` per hari (bawaan 120), cadangan `--hari`
  (bawaan 1), dan `--tambahan` liter per hari untuk siram tanaman,
  cuci kendaraan, dan sejenisnya. Hasilnya disertai saran ukuran
  tangki umum terkecil yang cukup.
- `volume` — volume tangki dari ukurannya dalam cm:
  `--bentuk silinder` dengan `--diameter` dan `--tinggi`, atau
  `--bentuk kotak` dengan `--panjang`, `--lebar`, dan `--tinggi`.
  Tambahkan `--isi-persen` untuk melihat sisa ruang dan perkiraan
  tinggi air saat ini.
- `tahan` — berapa lama air bertahan dari `--kapasitas` liter,
  `--orang`, dan `--liter-per-orang`.
- `pompa` — waktu pengisian dari `--kapasitas` dan `--debit`
  liter/menit, bisa dibatasi `--dari-persen` ke `--ke-persen`
  (bawaan 0 ke 100). Atau isi `--target-menit` untuk tahu debit
  minimum pompa yang dibutuhkan.
- `ukuran` — daftar ukuran tangki yang umum dijual beserta
  perkiraan cukup untuk berapa orang dan berat air saat penuh.

## Patokan yang dipakai

- Pemakaian air rumahan sekitar 100 liter/orang/hari (hemat),
  120 liter (umum), sampai 150-200 liter (boros).
- Ukuran tangki umum: 250 sampai 16.000 liter.
- Volume terpakai biasanya 90-95% dari volume penuh, karena pipa
  keluar tidak di dasar persis dan ada ruang luapan.
- Debit nyata pompa turun bila harus mendorong air ke tangki yang
  tinggi atau lewat pipa panjang/sempit.

## Catatan

Hasilnya perkiraan awal untuk perencanaan. Ukuran dan dimensi
tangki tiap merek bisa berbeda, dan tangki besar yang penuh sangat
berat (1.000 liter air = 1.000 kg), jadi perhitungkan kekuatan
dak atau dudukan sebelum memasang.
