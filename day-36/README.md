# Day 36 — Pencatat Langganan Bulanan di Terminal

Proyek harian ke-36: pencatat langganan berbayar di terminal. Catat
semua langganan — streaming, musik, game, internet, dan lainnya —
lalu pantau total biaya per bulan dan per tahun, tanggal tagih
berikutnya, dan dapatkan pengingat sebelum tagihan jatuh tempo.

Biaya langganan tahunan disetarakan ke bulanan dengan membaginya
dengan 12, supaya total bulanan bisa dibandingkan secara adil
dengan langganan bulanan. Begitu juga sebaliknya: biaya bulanan
dikalikan 12 untuk total tahunan.

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

## Cara menjalankan

```bash
cd day-36
python3 langganan.py
```

Jalankan tanpa argumen untuk mode interaktif (menu angka): tambah
langganan, daftar langganan, total biaya, pengingat tagihan, catat
pembayaran, statistik, nonaktifkan/aktifkan langganan, tambah
langganan contoh, atau hapus langganan.

Tambah langganan baru:

```bash
python3 langganan.py tambah "Netflix" --kategori streaming --biaya 54000 --siklus bulanan --tagih 2026-12-10
python3 langganan.py tambah "Canva Pro" --kategori produktivitas --biaya 769000 --siklus tahunan --tagih 2027-01-05 --catatan "Dibayar setahun sekali"
```

Tambah enam langganan contoh sekaligus (Netflix, Spotify, Google
One, Canva Pro, IndiHome, PlayStation Plus) dengan tanggal tagih
beberapa hari ke depan:

```bash
python3 langganan.py contoh
```

Lihat daftar langganan lengkap dengan biaya setara per bulan dan
tanggal tagih berikutnya:

```bash
python3 langganan.py daftar
python3 langganan.py daftar --kategori musik
python3 langganan.py daftar --aktif
```

Lihat total biaya langganan aktif per bulan dan per tahun, lengkap
dengan rincian per kategori:

```bash
python3 langganan.py total
```

Lihat pengingat tagihan yang jatuh tempo dalam 7 hari ke depan,
termasuk yang sudah lewat tanggal tagihnya:

```bash
python3 langganan.py ingat
python3 langganan.py ingat --hari 14
```

Catat pembayaran; tanggal tagih berikutnya maju otomatis 1 bulan
(siklus bulanan) atau 12 bulan (siklus tahunan):

```bash
python3 langganan.py bayar 1
python3 langganan.py bayar "Netflix" --tanggal 2026-12-06
```

Lihat statistik langganan:

```bash
python3 langganan.py statistik
```

Nonaktifkan langganan yang sedang tidak dipakai tanpa menghapusnya,
lalu aktifkan lagi kapan saja:

```bash
python3 langganan.py nonaktif 1
python3 langganan.py aktifkan 1
```

Hapus langganan beserta riwayat pembayarannya:

```bash
python3 langganan.py hapus 1 --ya
```

Lihat daftar perintah:

```bash
python3 langganan.py --daftar
```

## Catatan

- Kategori yang tersedia: streaming, musik, game, produktivitas,
  internet, penyimpanan, berita, lainnya.
- Siklus tagihan ada dua: bulanan (tagih tiap 1 bulan) dan tahunan
  (tagih tiap 12 bulan).
- Tanggal tagih berikutnya yang jatuh pada tanggal yang tidak ada
  di bulan tujuan dijepit ke akhir bulan itu, misal 31 Januari
  + 1 bulan menjadi 28 Februari.
- Bila tanggal tagih sudah lewat saat pembayaran dicatat, tanggal
  tagih dimajukan berulang kali sampai jatuh di masa depan.
- Total biaya hanya menghitung langganan yang aktif; langganan
  nonaktif tidak masuk total dan tidak muncul di pengingat.
- Langganan bisa dipanggil dengan nomor id atau namanya. Bila nama
  yang diketik cocok dengan lebih dari satu langganan, program
  meminta nomor id.
- Data disimpan di `langganan.json` pada folder tempat program
  dijalankan; berkas data itu milik pengguna, bukan bagian dari
  proyek.
