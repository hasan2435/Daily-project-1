# Day 37 — Tes Kecepatan Mengetik di Terminal

Proyek harian ke-37: tes kecepatan mengetik Bahasa Indonesia di
terminal. Ketik ulang teks yang ditampilkan secepat dan setepat
mungkin; program menghitung kata per menit (WPM), akurasi, dan
menunjukkan kesalahan ketik, lalu menyimpan skor terbaik dan
riwayat tes supaya kemajuanmu bisa dipantau dari hari ke hari.

WPM memakai rumus baku tes mengetik: satu kata dianggap 5 karakter,
dihitung dari karakter yang diketik dengan benar. Akurasi adalah
persentase karakter target yang diketik dengan benar; karakter yang
diketik lebih panjang dari teks target dihitung sebagai kesalahan.

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

## Cara menjalankan

```bash
cd day-37
python3 mengetik.py
```

Jalankan tanpa argumen untuk mode interaktif (menu angka): tes teks,
tes kata acak, sprint 60 detik, statistik, riwayat, atau reset data.

Tes mengetik dari satu teks, dengan tiga tingkat kesulitan — mudah
(kalimat pendek, kata sehari-hari), sedang (kalimat lebih panjang),
dan sulit (kalimat panjang dengan angka dan tanda baca):

```bash
python3 mengetik.py main --kesulitan mudah
python3 mengetik.py main --kesulitan sedang
python3 mengetik.py main --kesulitan sulit --benih 7
```

Waktu mulai dihitung begitu kamu menekan Enter sesudah teks
ditampilkan, dan berhenti begitu kamu menekan Enter sesudah selesai
mengetik. Opsi `--benih` memakai teks yang sama setiap kali, cocok
untuk latihan berulang atau membandingkan hasil dengan teman.

Tes dari kata acak — 10 kata secara default, bisa diubah sampai
50 kata:

```bash
python3 mengetik.py kata
python3 mengetik.py kata --jumlah 15
python3 mengetik.py kata --jumlah 25 --benih 42
```

Mode sprint — ketik kata acak sebanyak-banyaknya dalam waktu yang
ditentukan (default 60 detik, boleh 10 sampai 300 detik). Satu baris
berisi 8 kata; tekan Enter pada baris kosong untuk berhenti lebih
awal:

```bash
python3 mengetik.py sprint
python3 mengetik.py sprint --detik 30
python3 mengetik.py sprint --detik 120 --benih 3
```

Lihat statistik dan riwayat tes:

```bash
python3 mengetik.py statistik
python3 mengetik.py riwayat
python3 mengetik.py riwayat --jumlah 5
```

Hapus semua data tes yang tersimpan:

```bash
python3 mengetik.py reset --ya
```

Lihat daftar perintah:

```bash
python3 mengetik.py --daftar
```

## Catatan

- Skor WPM dihitung dari karakter benar, bukan dari semua karakter
  yang diketik: mengetik asal-asalan dengan cepat tidak menaikkan
  WPM bila banyak yang salah.
- Akurasi dihitung per karakter dari teks target; huruf besar-kecil,
  spasi, koma, titik, dan angka semuanya dihitung.
- Hasil tes menampilkan sampai 5 kesalahan ketik pertama beserta
  posisi dan huruf yang seharusnya diketik, supaya kamu tahu pola
  kesalahanmu (misalnya sering tertukar huruf yang berdekatan di
  keyboard).
- Statistik menghitung WPM terbaik dan rata-rata, akurasi terbaik
  dan rata-rata, serta tes terakhir dari semua tes yang tersimpan.
- Riwayat menyimpan maksimal 50 tes terakhir; tes yang lebih lama
  dari itu terhapus otomatis saat tes baru disimpan.
- Data disimpan di `mengetik.json` pada folder tempat program
  dijalankan; berkas data itu milik pengguna, bukan bagian dari
  proyek.
