# Day 32 — Pencatat Tanaman di Terminal

Proyek harian ke-32: pencatat tanaman hias di terminal. Catat
tanaman beserta jadwal perawatannya — kapan terakhir disiram dan
dipupuk — lalu program mengingatkan tanaman mana yang sudah
waktunya disiram atau dipupuk hari ini, termasuk yang sudah telat
berapa hari.

Tanaman bisa dipanggil dengan nomor id atau namanya. Status siram
dihitung dari tanggal terakhir disiram ditambah interval siram:
sehat bila masih lebih dari 2 hari lagi, segera disiram bila
tinggal 1-2 hari, siram hari ini bila jatuh tempo, dan telat
disiram bila sudah lewat tanggalnya. Status pupuk dihitung dengan
cara yang sama dari tanggal terakhir dipupuk.

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

## Cara menjalankan

```bash
cd day-32
python3 tanaman.py
```

Jalankan tanpa argumen untuk mode interaktif (menu angka): tambah
tanaman, daftar tanaman, catat siram/pupuk, jadwal perawatan,
pengingat hari ini, detail tanaman, statistik, riwayat, atau saran
interval siram.

Tambah tanaman baru:

```bash
python3 tanaman.py tambah "Monstera" --jenis "Monstera deliciosa" --lokasi "Ruang tamu" --siram 7 --pupuk 30
python3 tanaman.py tambah "Kaktus" --jenis kaktus --lokasi "Teras" --siram 14
python3 tanaman.py tambah "Calathea" --jenis calathea --lokasi "Kamar" --siram 4 --pupuk 30 --terakhir-siram 2026-12-01
```

Lihat daftar tanaman beserta statusnya:

```bash
python3 tanaman.py daftar
python3 tanaman.py daftar --status perlu
python3 tanaman.py daftar --status telat
python3 tanaman.py daftar --urut siram
```

Catat siram dan pupuk:

```bash
python3 tanaman.py siram 1
python3 tanaman.py siram Monstera
python3 tanaman.py pupuk 1
python3 tanaman.py pupuk Monstera --tanggal 2026-12-01
```

Lihat jadwal dan pengingat:

```bash
python3 tanaman.py jadwal
python3 tanaman.py jadwal --hari 14
python3 tanaman.py ingat
```

Lihat detail, statistik, dan riwayat:

```bash
python3 tanaman.py detail 1
python3 tanaman.py statistik
python3 tanaman.py riwayat
python3 tanaman.py riwayat --jumlah 5
```

Ubah data dan hapus tanaman:

```bash
python3 tanaman.py edit 1 --siram 5 --lokasi "Teras"
python3 tanaman.py hapus 1 --ya
```

Saran interval siram untuk jenis yang dikenal:

```bash
python3 tanaman.py saran monstera
python3 tanaman.py saran kaktus
```

Hapus semua data tanaman:

```bash
python3 tanaman.py reset --ya
```

Lihat daftar perintah:

```bash
python3 tanaman.py --daftar
```

## Catatan

- Interval siram dan pupuk dihitung dalam hari. Interval pupuk 0
  berarti tanaman tidak dijadwalkan dipupuk.
- Bila tanggal terakhir disiram tidak diisi, dianggap baru saja
  disiram hari ini; bila tanggal terakhir dipupuk tidak diisi,
  tanaman dianggap belum pernah dipupuk.
- Saran interval siram tersedia untuk 19 jenis tanaman populer
  (kaktus, monstera, calathea, anggrek, dan lain-lain) — hanya
  saran awal, sesuaikan dengan cahaya, pot, dan media tanam
  di rumah masing-masing.
- Data disimpan di `tanaman.json` pada folder tempat program
  dijalankan; berkas data itu milik pengguna, bukan bagian dari
  proyek.
