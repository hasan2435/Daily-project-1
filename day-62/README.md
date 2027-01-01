# Day 62 — Kalkulator Kebutuhan Cor Beton

Proyek harian ke-62: kalkulator cor beton di terminal. Hitung
volume cor plat lantai, balok, dan kolom (atau volume langsung),
kebutuhan semen, pasir, kerikil, dan air menurut mutu beton,
jumlah sak semen yang perlu dibeli, perkiraan biaya material,
dan perbandingan dengan beton ready mix.

Hanya memakai Python standar, tanpa library tambahan.

## Cara menjalankan

```bash
cd day-62
python3 beton.py
python3 beton.py hitung --panjang 6 --lebar 4 --tebal-cm 12
python3 beton.py hitung --volume 2.5 --mutu K-250
python3 beton.py hitung --panjang 6 --lebar 4 --tebal-cm 12 --harga-sak 65000 --harga-pasir 250000 --harga-kerikil 300000 --harga-readymix 950000
python3 beton.py balok --panjang 6 --lebar-cm 20 --tinggi-cm 40 --jumlah 4
python3 beton.py kolom --tinggi 3.5 --lebar-cm 30 --jumlah 8
python3 beton.py mutu
```

Jalankan tanpa argumen untuk mode interaktif (menu angka).

## Perintah

- `hitung` — cor plat dari `--panjang` dan `--lebar` (meter) serta
  `--tebal-cm`, atau volume langsung lewat `--volume` (m3).
- `balok` — cor balok dari `--panjang` (meter), `--lebar-cm`, dan
  `--tinggi-cm`.
- `kolom` — cor kolom dari `--tinggi` (meter) dan `--lebar-cm`;
  tambahkan `--dalam-cm` bila penampangnya tidak persegi.
- `mutu` — daftar mutu beton (K-175, K-225, K-250, K-300) dan
  kebutuhan material per 1 m3.

Opsi umum untuk `hitung`, `balok`, dan `kolom`:

- `--jumlah` — jumlah bagian yang sama (bawaan 1).
- `--mutu` — mutu beton (bawaan K-225).
- `--cadangan` — cadangan material dalam persen untuk tumpah dan
  sisa adukan (bawaan 5).
- `--sak` — berat 1 sak semen dalam kg (bawaan 50; isi 40 bila
  sak yang dibeli 40 kg).
- `--harga-sak`, `--harga-pasir` (per m3), `--harga-kerikil`
  (per m3) — untuk perkiraan biaya material.
- `--harga-readymix` — harga ready mix per m3, untuk dibandingkan
  dengan biaya material cor manual.

## Patokan yang dipakai

- Kebutuhan per 1 m3 beton padat memakai angka umum tabel
  campuran yang lazim untuk perencanaan. Contoh K-225: semen
  371 kg, pasir 698 kg, kerikil 1.047 kg, air 215 liter.
- Pasir dan kerikil diubah dari kg ke m3 dengan berat jenis curah
  perkiraan 1.400 kg/m3 (pasir) dan 1.500 kg/m3 (kerikil).
- Volume besi tulangan belum dikurangi, dan bekisting, upah, serta
  alat belum termasuk dalam biaya.

## Catatan

Hasilnya perkiraan untuk perencanaan dan pembelian material,
bukan pengganti perhitungan struktur. Mutu dan campuran
sebenarnya mengikuti arahan perencana struktur dan hasil uji
laboratorium; kebutuhan air berkurang bila pasir dan kerikil
dalam keadaan basah.
