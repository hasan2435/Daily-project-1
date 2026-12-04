# Day 34 — Pencatat Resep Masakan di Terminal

Proyek harian ke-34: pencatat resep masakan di terminal. Catat resep
beserta bahan dan langkahnya, cari resep berdasarkan nama atau bahan
yang ada di dapur, ubah takaran bahan sesuai jumlah porsi, dan buat
daftar belanja gabungan dari beberapa resep sekaligus.

Bahan ditulis dengan format `Nama:jumlah:satuan`, misalnya
`Nasi putih:400:gram` atau `Garam::secukupnya` bila jumlahnya tidak
perlu ditakar. Saat porsi diubah, semua jumlah bahan diskalakan
otomatis — masak untuk 4 orang dari resep 2 porsi berarti semua
bahan dikali 2. Daftar belanja menggabungkan bahan yang sama dari
beberapa resep: bila dua resep sama-sama memakai bawang putih,
jumlahnya dijumlahkan, kecuali satuannya berbeda.

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

## Cara menjalankan

```bash
cd day-34
python3 resep.py
```

Jalankan tanpa argumen untuk mode interaktif (menu angka): tambah
resep, daftar resep, lihat detail, cari resep, skala bahan ke jumlah
porsi lain, daftar belanja, resep acak, favorit, statistik, tambah
resep contoh, atau hapus resep.

Tambah resep baru:

```bash
python3 resep.py tambah "Nasi Goreng" --kategori "makan malam" --porsi 2 --waktu 20 --bahan "Nasi putih:400:gram,Bawang merah:5:siung,Telur:2:butir" --langkah "Tumis bawang sampai harum|Masukkan telur, orak-arik|Masukkan nasi, aduk rata"
python3 resep.py tambah "Tumis Kangkung" --kategori "makan siang" --porsi 2 --waktu 15 --bahan "Kangkung:2:ikat,Bawang putih:4:siung,Cabai merah:3:buah" --langkah "Petik kangkung, cuci bersih|Tumis bawang dan cabai|Masukkan kangkung, aduk cepat"
```

Tambah tiga resep contoh sekaligus (nasi goreng, sayur sop ayam,
es teh manis):

```bash
python3 resep.py contoh
```

Lihat daftar resep, lengkap atau yang favorit saja:

```bash
python3 resep.py daftar
python3 resep.py daftar --kategori "makan malam"
python3 resep.py daftar --favorit
```

Lihat detail resep lengkap dengan bahan dan langkah:

```bash
python3 resep.py detail 1
python3 resep.py detail "Nasi Goreng"
```

Cari resep berdasarkan nama atau bahan:

```bash
python3 resep.py cari ayam
python3 resep.py cari bawang --bahan
```

Skala bahan ke jumlah porsi lain:

```bash
python3 resep.py skala 1 --porsi 4
```

Buat daftar belanja gabungan dari beberapa resep:

```bash
python3 resep.py belanja 1 2
```

Tandai favorit, pilih resep acak, atau lihat statistik:

```bash
python3 resep.py favorit 1
python3 resep.py acak
python3 resep.py acak --kategori minuman
python3 resep.py statistik
```

Hapus resep:

```bash
python3 resep.py hapus 2 --ya
```

Lihat daftar perintah:

```bash
python3 resep.py --daftar
```

## Catatan

- Kategori yang tersedia: sarapan, makan siang, makan malam,
  camilan, minuman, dessert, lainnya.
- Bila porsi atau waktu tidak diisi saat menambah resep, dianggap
  4 porsi dan 30 menit.
- Bahan dengan jumlah `secukupnya` tidak ikut diskalakan saat porsi
  diubah dan tidak dijumlahkan di daftar belanja.
- Resep bisa dipanggil dengan nomor id atau namanya. Bila nama yang
  diketik cocok dengan lebih dari satu resep, program meminta nama
  lengkap atau nomor id.
- Data disimpan di `resep.json` pada folder tempat program dijalankan;
  berkas data itu milik pengguna, bukan bagian dari proyek.
