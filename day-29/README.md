# Day 29 — Permainan 2048 di Terminal

Proyek harian ke-29: permainan 2048 di terminal. Geser semua ubin
ke satu arah; ubin bernilai sama yang bertabrakan akan bergabung
menjadi satu ubin bernilai dua kali lipat. Tujuannya mencapai ubin
2048 sebelum papan penuh dan tidak ada lagi langkah yang bisa
dilakukan.

Setiap geseran yang mengubah papan memunculkan satu ubin baru
(angka 2 dengan peluang 90%, angka 4 dengan peluang 10%) di kotak
kosong acak. Ubin yang bergabung memberi skor sebesar nilai ubin
hasilnya.

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

## Cara menjalankan

```bash
cd day-29
python3 game_2048.py
```

Jalankan tanpa argumen untuk mode interaktif (menu angka): main baru,
demo komputer bermain sendiri, statistik, riwayat, atau daftar
ukuran papan dan tombol.

Permainan baru dari baris perintah:

```bash
python3 game_2048.py main
python3 game_2048.py main --ukuran 5
python3 game_2048.py main --ukuran 3 --benih 7
```

Demo komputer bermain sendiri (langkah dipilih acak):

```bash
python3 game_2048.py demo
python3 game_2048.py demo --ukuran 4 --benih 42
python3 game_2048.py demo --ukuran 3 --benih 7 --langkah 100
```

Lihat statistik dan riwayat:

```bash
python3 game_2048.py statistik
python3 game_2048.py riwayat
python3 game_2048.py riwayat --jumlah 5
```

Lihat daftar ukuran papan dan tombol:

```bash
python3 game_2048.py --daftar
```

Hapus semua statistik dan riwayat:

```bash
python3 game_2048.py reset --ya
```

## Cara main

Di dalam permainan, ketik satu tombol lalu tekan Enter:

```text
W  geser semua ubin ke atas
A  geser semua ubin ke kiri
S  geser semua ubin ke bawah
D  geser semua ubin ke kanan
U  batalkan satu langkah terakhir (undo)
R  mulai lagi dari awal
Q  keluar
```

Menang bila muncul ubin 2048; setelah menang boleh lanjut main
untuk mengejar skor yang lebih besar. Kalah bila papan penuh dan
tidak ada ubin yang bisa bergabung lagi. Satu ubin hanya boleh
bergabung sekali dalam satu geseran, jadi baris `2 2 2 2` yang
digeser ke kiri menjadi `4 4`, bukan `8`.

Ada tiga ukuran papan:

| Ukuran | Papan |
|--------|-------|
| 3      | 3x3 (cepat) |
| 4      | 4x4 (klasik) |
| 5      | 5x5 (lega) |

## Contoh keluaran

```text
=== 2048 — 4x4 (klasik) ===
+------+------+------+------+
|    2 |    . |    . |    . |
+------+------+------+------+
|    . |    . |    2 |    . |
+------+------+------+------+
|    . |    . |    . |    . |
+------+------+------+------+
|    . |    . |    . |    . |
+------+------+------+------+
Skor: 0  |  Skor terbaik: 0  |  Ubin tertinggi: 2  |  Langkah: 0
Tombol: W/A/S/D geser, U undo, R baru, Q keluar
> a
=== 2048 — 4x4 (klasik) ===
+------+------+------+------+
|    2 |    . |    . |    . |
+------+------+------+------+
|    2 |    . |    . |    2 |
+------+------+------+------+
|    . |    . |    . |    . |
+------+------+------+------+
|    . |    . |    . |    . |
+------+------+------+------+
Skor: 0  |  Skor terbaik: 0  |  Ubin tertinggi: 2  |  Langkah: 1
Tombol: W/A/S/D geser, U undo, R baru, Q keluar
```

Contoh statistik setelah beberapa kali bermain:

```text
=== Statistik 2048 ===
Papan      Main Menang  Win rate  Skor terbaik Ubin tertinggi
---------------------------------------------------------------
3x3 (cepat)     1      0      0.0%           108             16
4x4 (klasik)    2      1     50.0%          2312           2048
5x5 (lega)      0      0         -             0              0
---------------------------------------------------------------
Total: 3 permainan, 1 menang (33.3%).
```

Geseran yang tidak mengubah papan tidak dihitung sebagai langkah
dan tidak memunculkan ubin baru. Opsi `--benih` mengulang papan
yang sama, cocok untuk menantang teman dengan papan yang identik.
Skor terbaik, ubin tertinggi, dan riwayat 20 permainan terakhir
disimpan di `game_2048.json` pada folder tempat program dijalankan;
berkas data itu milik pengguna, bukan bagian dari proyek.
Permainan yang dihentikan di tengah jalan (tombol Q atau Ctrl+C)
tidak dicatat sebagai kalah.
