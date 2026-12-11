# Day 41 — Kalkulator Saham Sederhana

Proyek harian ke-41: kalkulator saham sederhana di terminal. Hitung
harga rata-rata dari beberapa kali pembelian (average), untung atau
rugi sebuah transaksi yang sudah termasuk fee broker, harga jual
yang dibutuhkan untuk mencapai target untung persen, jumlah lot
yang bisa dibeli dari modal yang tersedia, modal yang dibutuhkan
untuk membeli sejumlah lot, dan fee broker untuk satu transaksi.

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

## Cara menjalankan

```bash
cd day-41
python3 saham.py
```

Jalankan tanpa argumen untuk mode interaktif (menu angka): harga
rata-rata, untung/rugi, target harga jual, lot dari modal, modal
untuk sejumlah lot, fee broker, atau ringkasan cepat.

Hitung harga rata-rata dari beberapa kali pembelian:

```bash
python3 saham.py rata 10@1000 5@1200 5@900
python3 saham.py rata 10@1000 5@1200 --harga-saat-ini 1150
```

Format pembelian adalah `LOT@HARGA`, contoh `10@1000` berarti
beli 10 lot pada harga Rp1.000 per lembar.

Hitung untung atau rugi satu transaksi (sudah termasuk fee):

```bash
python3 saham.py untung --beli 1000 --jual 1200 --lot 10
python3 saham.py untung --beli 1000 --jual 1200 --lot 10 --fee-beli 0.19 --fee-jual 0.29
```

Cari harga jual yang dibutuhkan untuk target untung persen:

```bash
python3 saham.py target 1000 10
python3 saham.py target 1000 10 --lot 5
```

Hitung jumlah lot maksimal dari modal, dan modal untuk sejumlah lot:

```bash
python3 saham.py lot 5000000 1000
python3 saham.py modal 10 1000
```

Hitung fee broker satu transaksi (default jenis beli):

```bash
python3 saham.py fee 10000000
python3 saham.py fee 10000000 --jual
```

Ringkasan cepat — untung/rugi plus harga jual untuk untung 5%, 10%,
dan 20%:

```bash
python3 saham.py cepat --beli 1000 --jual 1200 --lot 10
```

Lihat daftar semua perintah:

```bash
python3 saham.py --daftar
```

## Aturan yang dipakai

- 1 lot = 100 lembar saham.
- Fee beli default 0,15% dan fee jual default 0,25% dari nilai
  transaksi. Fee bisa diubah dengan opsi `--fee-beli` dan
  `--fee-jual` (dalam persen).
- Fee broker dikenakan PPN 11%, sudah termasuk dalam perhitungan.

## Contoh

Beli 10 lot @ Rp1.000, lalu 5 lot @ Rp1.200:

```bash
$ python3 saham.py rata 10@1000 5@1200
Harga rata-rata: Rp1.067 per lembar
```

Beli 10 lot @ Rp1.000, jual @ Rp1.200:

```bash
$ python3 saham.py untung --beli 1000 --jual 1200 --lot 10
Modal keluar : Rp1.001.665
Uang masuk   : Rp1.196.670
Laba / rugi  : Rp195.005 (19,47%)
```

## Catatan

- Program ini hanya alat hitung, bukan saran investasi. Harga
  saham bisa naik dan turun; selalu periksa lagi sebelum
  bertransaksi.
- Fee tiap sekuritas bisa berbeda — ubah lewat opsi `--fee-beli`
  dan `--fee-jual` sesuai fee sekuritasmu.
- Program ini tidak menyimpan data apa pun.
