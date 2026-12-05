# Day 35 — Pencatat Jadwal Olahraga di Terminal

Proyek harian ke-35: pencatat jadwal olahraga di terminal. Tambah
latihan dengan kategori ototnya, catat tiap sesi dalam format set
`repetisi x beban`, pantau rekor pribadi (PR) tiap latihan, dan
lihat statistik — total volume, streak hari latihan, dan ringkasan
7 hari terakhir.

Set ditulis dengan format `repetisi x beban`, misalnya `10x20`
berarti 10 repetisi dengan beban 20 kg. Beban 0 berarti latihan
tanpa beban (bodyweight atau kardio), misalnya `12x0` untuk
12 push up. Volume satu sesi dihitung dari jumlah `repetisi x
beban` semua setnya.

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

## Cara menjalankan

```bash
cd day-35
python3 olahraga.py
```

Jalankan tanpa argumen untuk mode interaktif (menu angka): tambah
latihan, catat sesi, daftar latihan, daftar sesi, rekor pribadi,
statistik, pengingat target mingguan, tambah latihan contoh, atau
hapus latihan/sesi.

Tambah latihan baru:

```bash
python3 olahraga.py tambah "Bench Press" --kategori dada --target 3
python3 olahraga.py tambah "Squat" --kategori kaki --target 2 --catatan "Jaga lutut tidak melewati ujung kaki"
```

Tambah lima latihan contoh sekaligus (push up, squat, pull up,
plank, lari pagi):

```bash
python3 olahraga.py contoh
```

Catat sesi latihan:

```bash
python3 olahraga.py catat 1 --set 10x20,8x25,6x30
python3 olahraga.py catat "Bench Press" --set 8x35,6x40 --tanggal 2026-12-04
python3 olahraga.py catat "Push Up" --set 12x0,10x0,8x0
```

Lihat daftar latihan lengkap dengan PR dan total repetisi:

```bash
python3 olahraga.py daftar
python3 olahraga.py daftar --kategori kaki
```

Lihat daftar sesi, lengkap atau yang terbaru saja:

```bash
python3 olahraga.py sesi
python3 olahraga.py sesi --latihan 1
python3 olahraga.py sesi --tanggal 2026-12-05
```

Lihat rekor pribadi (beban terberat dalam satu set):

```bash
python3 olahraga.py pr
python3 olahraga.py pr 1
```

Lihat statistik dan pengingat target mingguan:

```bash
python3 olahraga.py statistik
python3 olahraga.py ingat
```

Hapus latihan beserta semua sesinya, atau hapus satu sesi:

```bash
python3 olahraga.py hapus 1 --ya
python3 olahraga.py hapus-sesi 3 --ya
```

Lihat daftar perintah:

```bash
python3 olahraga.py --daftar
```

## Catatan

- Kategori yang tersedia: dada, punggung, kaki, bahu, lengan,
  perut, kardio, lainnya.
- Target mingguan 0-7 kali per minggu; 0 berarti tanpa target dan
  tidak muncul di pengingat.
- Streak dihitung dari hari latihan beruntun sampai hari ini; bila
  hari ini belum latihan, streak dihitung sampai kemarin.
- Pengingat memakai minggu kalender Senin-Minggu.
- Latihan bisa dipanggil dengan nomor id atau namanya. Bila nama
  yang diketik cocok dengan lebih dari satu latihan, program
  meminta nomor id.
- Data disimpan di `olahraga.json` pada folder tempat program
  dijalankan; berkas data itu milik pengguna, bukan bagian dari
  proyek.
