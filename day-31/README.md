# Day 31 — Permainan Blackjack (21) di Terminal

Proyek harian ke-31: permainan blackjack (kartu 21) di terminal.
Lawan bandar: dapatkan total kartu sedekat mungkin dengan 21
tanpa lewat, dan kalahkan total kartu bandar.

Kartu angka bernilai sesuai angkanya, J/Q/K bernilai 10, dan As
bernilai 11 atau 1 — dipilih yang paling menguntungkan. Blackjack
(As + kartu 10 di dua kartu pertama) dibayar 3:2. Bandar wajib
mengambil kartu sampai total 17 atau lebih, termasuk soft 17,
lalu berhenti.

Pemain bisa hit (ambil kartu), stand (berhenti), atau double
(gandakan taruhan lalu ambil tepat satu kartu). Bila kartu terbuka
bandar adalah As, pemain ditawari asuransi (setengah taruhan) yang
dibayar 2:1 bila bandar punya blackjack. Setiap ronde menampilkan
saran langkah dari strategi dasar.

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

## Cara menjalankan

```bash
cd day-31
python3 blackjack.py
```

Jalankan tanpa argumen untuk mode interaktif (menu angka): main
melawan bandar, ronde cepat, demo komputer main sendiri, statistik,
riwayat, atau daftar perintah dan aturan.

Main dari baris perintah:

```bash
python3 blackjack.py main
python3 blackjack.py main --taruhan 100 --dek 2
python3 blackjack.py main --benih 7
python3 blackjack.py main --taruhan 50 --satu
```

Satu ronde cepat dengan keputusan otomatis (strategi dasar):

```bash
python3 blackjack.py cepat
python3 blackjack.py cepat --taruhan 200 --benih 42
```

Demo komputer main sendiri:

```bash
python3 blackjack.py demo
python3 blackjack.py demo --ronde 50 --taruhan 100 --benih 42
python3 blackjack.py demo --ronde 10 --taruhan 50 --jeda 0.5
```

Lihat statistik dan riwayat:

```bash
python3 blackjack.py statistik
python3 blackjack.py riwayat
python3 blackjack.py riwayat --jumlah 5
```

Lihat daftar perintah dan aturan:

```bash
python3 blackjack.py --daftar
```

Hapus saldo, statistik, dan riwayat:

```bash
python3 blackjack.py reset --ya
```

## Cara main

Di dalam ronde, ketik salah satu:

- `H` — Hit, ambil satu kartu lagi.
- `S` — Stand, berhenti dan giliran pindah ke bandar.
- `D` — Double, gandakan taruhan lalu ambil tepat satu kartu
  (hanya di dua kartu pertama dan bila saldo cukup).
- `Q` — Keluar dari ronde; taruhan ronde itu kembali.

Di awal ronde, masukkan taruhan (tekan Enter untuk 100 chip) atau
`Q` untuk keluar. Bila kartu terbuka bandar adalah As, kamu ditawari
asuransi: jawab `y` untuk memasang setengah taruhan. Asuransi
menang bila bandar ternyata blackjack, dan hangus bila tidak.

Menang bila totalmu lebih besar dari bandar tanpa bust, atau bandar
bust. Seri bila total sama — taruhan kembali. Blackjack dibayar 3:2,
jadi taruhan 100 chip menghasilkan 150 chip.

## Contoh keluaran

```text
=== Blackjack (21) ===
Sepatu: 4 setumpuk kartu. Bandar stand di 17 (termasuk soft 17).
Blackjack dibayar 3:2. Saldo awal: 1.000 chip.
Saldo 1.000 chip. Taruhan (Enter = 100, Q keluar): 100

--- Ronde baru ---
Bandar: ?? 7♠  (terlihat 7)
Kamu  : 10♥ A♦  = 21
BLACKJACK! Kamu menang 150 chip (3:2).
Saldo sekarang: 1.150 chip.
```

Contoh ronde biasa:

```text
--- Ronde baru ---
Bandar: ?? K♣  (terlihat 10)
Kamu  : 9♦ 7♠  = 16
Saran: Stand (berhenti)
Hit, Stand, Double (H/S/D, Q keluar): S

Giliran bandar:
Bandar: 6♥ K♣  = 16
Bandar ambil: 9♠
Bandar: 6♥ K♣ 9♠  = 25
Bandar bust (25)! Kamu menang 100 chip.
Saldo sekarang: 1.250 chip.
```

Contoh statistik setelah beberapa ronde:

```text
=== Statistik Blackjack ===
Saldo sekarang   : 1.250 chip
Saldo tertinggi  : 1.300 chip
Ronde dimainkan : 12
Menang           : 6 (termasuk 1 blackjack)
Kalah            : 5 (termasuk 2 bust)
Seri             : 1
Win rate         : 50.0%
Total taruhan    : 1.200 chip
Total chip menang: 750 chip
Selisih chip     : 250 chip dari modal awal 1.000
```

Opsi `--benih` mengulang urutan kartu yang sama, cocok untuk
mengulang satu ronde yang menarik atau menantang teman dengan
sepatu yang identik. Opsi `--dek` memilih 1, 2, 4 (default), atau
6 setumpuk kartu. Saldo, statistik (main, menang, kalah, seri,
blackjack, bust, dan win rate), dan riwayat 20 ronde terakhir
disimpan di `blackjack.json` pada folder tempat program dijalankan;
berkas data itu milik pengguna, bukan bagian dari proyek. Ronde
yang dibatalkan dengan tombol Q tidak dicatat.
