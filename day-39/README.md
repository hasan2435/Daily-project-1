# Day 39 — Pencatat Film & Serial di Terminal

Proyek harian ke-39: pencatat film dan serial Bahasa Indonesia di
terminal. Catat film dan serial yang ingin ditonton, sedang
ditonton, atau sudah ditonton; beri rating 1-10 dan ulasan singkat,
cari berdasarkan judul atau genre, dan pantau statistik tontonan
serta progres target tontonan bulanan.

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

## Cara menjalankan

```bash
cd day-39
python3 film.py
```

Jalankan tanpa argumen untuk mode interaktif (menu angka): tambah,
daftar, cari, tandai sudah ditonton, beri rating, ubah, hapus,
statistik, atau atur target bulanan.

Tambah film atau serial baru:

```bash
python3 film.py tambah --judul "Dune" --jenis film --genre fiksi-ilmiah --tahun 2021
python3 film.py tambah --judul "Breaking Bad" --jenis serial --genre drama --tahun 2008
python3 film.py tambah --judul "The Godfather" --jenis film --genre drama --tahun 1972 --status sudah
```

Lihat daftar, dengan filter dan pengurutan:

```bash
python3 film.py daftar
python3 film.py daftar --status sudah --urut rating
python3 film.py daftar --jenis serial --urut judul
python3 film.py daftar --genre drama --urut tahun
```

Cari berdasarkan judul atau genre:

```bash
python3 film.py cari dune
python3 film.py cari drama
```

Tandai sudah ditonton, lengkap dengan rating dan ulasan:

```bash
python3 film.py tonton 1 --rating 9 --ulasan "Visualnya megah"
python3 film.py tonton 2 --tanggal 2026-12-05
```

Beri atau ubah rating dan ulasan (otomatis menandai sudah ditonton
bila statusnya masih ingin atau sedang ditonton):

```bash
python3 film.py rating 3 9.5 --ulasan "Klasik, wajib tonton"
python3 film.py rating 1 8
```

Ubah data entri secara interaktif, atau hapus satu entri:

```bash
python3 film.py ubah 2
python3 film.py hapus 4
python3 film.py hapus 4 --ya
```

Lihat statistik dan atur target tontonan bulanan (default 4 judul
per bulan):

```bash
python3 film.py statistik
python3 film.py statistik --bulan 2026-11
python3 film.py target 6
```

Hapus semua data yang tersimpan:

```bash
python3 film.py reset --ya
```

Lihat daftar perintah:

```bash
python3 film.py --daftar
```

## Catatan

- Status hanya ada tiga: `ingin` (ingin ditonton), `sedang`
  (sedang ditonton), dan `sudah` (sudah ditonton).
- Rating memakai skala 0-10 dan boleh memakai koma atau titik
  desimal, contoh `9,5` atau `9.5`; rating di luar 0-10 ditolak.
- Tahun rilis yang diterima adalah 1888 sampai dua tahun setelah
  tahun berjalan; tahun di luar rentang itu disimpan tanpa tahun.
- Tanggal tonton memakai format YYYY-MM-DD dan otomatis diisi
  tanggal hari ini bila tidak disebutkan saat menandai sudah
  ditonton atau memberi rating.
- Statistik menghitung total judul, jumlah per status, rata-rata
  rating, tiga genre teratas, tiga judul dengan rating tertinggi,
  dan progres target bulan berjalan dalam bentuk bar persen.
- Data disimpan di `film.json` pada folder tempat program
  dijalankan; berkas data itu milik pengguna, bukan bagian dari
  proyek.
