# Day 50 — Pencatat Stok Barang

Proyek harian ke-50: pencatat stok/inventaris sederhana untuk toko
kecil, berjalan di terminal. Python standar saja, tanpa library
tambahan. Data tersimpan di `stok.json` di samping skrip.

## Fitur

- Tambah barang: nama, stok awal, harga beli, harga jual, stok
  minimum, dan satuan (pcs, kg, dus, dst.).
- Catat barang masuk dan keluar; stok tidak bisa minus, dan setiap
  perubahan tercatat di riwayat barang.
- Peringatan stok rendah/habis berdasarkan stok minimum.
- Daftar dan pencarian barang berdasarkan kata kunci nama.
- Laporan persediaan: total jenis, total unit, nilai stok harga beli
  dan harga jual, potensi laba kotor, dan daftar yang perlu restok.
- Ekspor daftar barang ke CSV.
- Mode interaktif menu angka bila dijalankan tanpa argumen.

## Cara menjalankan

```bash
cd day-50
python3 stok.py
python3 stok.py tambah "Kopi Sachet" --stok 100 --beli 1200 --jual 2000 --minimum 20
python3 stok.py tambah "Gula Pasir" --stok 15 --beli 14000 --jual 17000 --minimum 5 --satuan kg
python3 stok.py masuk "Kopi Sachet" 50
python3 stok.py keluar "Kopi Sachet" 3
python3 stok.py daftar
python3 stok.py rendah
python3 stok.py cari kopi
python3 stok.py laporan
python3 stok.py ekspor stok.csv
python3 stok.py hapus "Gula Pasir"
```

Berkas data bisa diganti dengan opsi `--data`, misalnya
`python3 stok.py --data gudang.json daftar`.
