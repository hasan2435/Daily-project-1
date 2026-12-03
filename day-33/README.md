# Day 33 — Pencatat Jadwal Minum Obat di Terminal

Proyek harian ke-33: pencatat jadwal minum obat di terminal. Catat
obat beserta dosis dan jam minumnya — boleh lebih dari satu jam
sehari — lalu program mengingatkan obat mana yang sudah waktunya
diminum hari ini, mana yang sudah diminum, dan mana yang terlewat.
Cocok untuk obat yang diminum berkali-kali sehari, obat dengan
durasi tertentu (misalnya antibiotik 7 hari), atau obat jangka
panjang tanpa batas waktu.

Status tiap jadwal dihitung dari jamnya: sudah diminum bila sudah
dicatat, waktunya sekarang bila sudah tiba, segera diminum bila
kurang dari 1 jam lagi, terlewat bila jamnya sudah lewat dan belum
dicatat, dan nanti bila jamnya masih jauh. Statistik kepatuhan
menghitung berapa persen jadwal 7 hari terakhir yang berhasil
diminum.

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

## Cara menjalankan

```bash
cd day-33
python3 obat.py
```

Jalankan tanpa argumen untuk mode interaktif (menu angka): tambah
obat, daftar obat, jadwal hari ini, pengingat, tandai sudah diminum,
riwayat, statistik kepatuhan, nonaktifkan obat, atau hapus obat.

Tambah obat baru:

```bash
python3 obat.py tambah "Amoxicillin" --dosis "500 mg" --jam 08:00,14:00,20:00 --durasi 7 --catatan "sesudah makan"
python3 obat.py tambah "Vitamin C" --dosis "1000 mg" --jam 09:00
python3 obat.py tambah "Paracetamol" --dosis "500 mg" --jam 08:00,20:00 --mulai 2026-12-03 --durasi 3
```

Lihat daftar obat beserta sisa hari pengobatannya:

```bash
python3 obat.py daftar
python3 obat.py daftar --status aktif
python3 obat.py daftar --status nonaktif
```

Lihat jadwal minum obat hari ini atau tanggal tertentu:

```bash
python3 obat.py jadwal
python3 obat.py jadwal --tanggal 2026-12-05
```

Lihat pengingat — obat yang belum diminum dan sudah waktunya:

```bash
python3 obat.py ingat
```

Tandai obat sudah diminum:

```bash
python3 obat.py minum 1 --jam 08:00
python3 obat.py minum Amoxicillin --jam 14:00
python3 obat.py minum 1
```

Perintah `minum` tanpa `--jam` menandai semua jadwal obat itu yang
jamnya sudah tiba hari ini. Obat bisa dipanggil dengan nomor id atau
namanya.

Lihat riwayat dan statistik kepatuhan 7 hari terakhir:

```bash
python3 obat.py riwayat
python3 obat.py riwayat Amoxicillin
python3 obat.py riwayat --batas 10
python3 obat.py statistik
```

Nonaktifkan obat yang pengobatannya sudah selesai, atau hapus obat:

```bash
python3 obat.py selesai 2
python3 obat.py hapus 2 --ya
```

Lihat daftar perintah:

```bash
python3 obat.py --daftar
```

## Catatan

- Obat dengan `--durasi 0` (bawaan) dianggap tanpa batas waktu dan
  terus muncul di jadwal harian sampai dinonaktifkan.
- Bila tanggal mulai tidak diisi, dianggap mulai hari ini.
- Data disimpan di `obat.json` pada folder tempat program dijalankan;
  berkas data itu milik pengguna, bukan bagian dari proyek.
