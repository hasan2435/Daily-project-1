# Day 30 — Permainan Tic-Tac-Toe di Terminal

Proyek harian ke-30: permainan tic-tac-toe di terminal. Papan 3x3,
pemain bergiliran menaruh X atau O di kotak bernomor 1 sampai 9;
yang pertama membuat tiga simbolnya segaris (baris, kolom, atau
diagonal) menang. Bisa main melawan komputer atau berdua dengan
teman di satu terminal.

Lawan komputer punya tiga tingkat kesulitan: mudah (komputer memilih
kotak secara acak), sedang (komputer mengambil kemenangan bila ada,
menggagalkan kemenangan pemain bila terancam, lalu mengutamakan
tengah dan sudut), dan sulit (komputer memakai minimax sehingga
tidak bisa kalah — paling buruk seri — bila bermain sebagai pihak
mana pun).

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

## Cara menjalankan

```bash
cd day-30
python3 tictactoe.py
```

Jalankan tanpa argumen untuk mode interaktif (menu angka): main lawan
komputer, main dua pemain, demo komputer melawan komputer, statistik,
riwayat, atau daftar mode dan kesulitan.

Permainan baru dari baris perintah:

```bash
python3 tictactoe.py main
python3 tictactoe.py main --lawan manusia
python3 tictactoe.py main --kesulitan sulit
python3 tictactoe.py main --sebagai O --mulai komputer
python3 tictactoe.py main --benih 7
```

Demo komputer melawan komputer:

```bash
python3 tictactoe.py demo
python3 tictactoe.py demo --kesulitan sulit --benih 42
python3 tictactoe.py demo --kesulitan mudah --benih 7 --jeda 0
```

Lihat statistik dan riwayat:

```bash
python3 tictactoe.py statistik
python3 tictactoe.py riwayat
python3 tictactoe.py riwayat --jumlah 5
```

Lihat daftar mode dan kesulitan:

```bash
python3 tictactoe.py --daftar
```

Hapus semua statistik dan riwayat:

```bash
python3 tictactoe.py reset --ya
```

## Cara main

Di dalam permainan, ketik nomor kotak 1 sampai 9 lalu tekan Enter:

```text
1 | 2 | 3
--+---+--
4 | 5 | 6
--+---+--
7 | 8 | 9
```

Ketik `R` untuk mulai lagi dari awal, atau `Q` untuk keluar.
Saat main lawan komputer, X jalan lebih dulu secara default; opsi
`--sebagai O` membuatmu main sebagai O, dan `--mulai komputer`
membuat komputer jalan lebih dulu.

Menang bila tiga simbolmu segaris; seri bila papan penuh tanpa
pemenang. Di tingkat sulit, komputer tidak pernah kalah — menahan
seri melawannya sudah pencapaian yang bagus.

## Contoh keluaran

```text
=== Tic-Tac-Toe ===
Kamu X, komputer O (sedang (tahan & serang)).
Ketik nomor kotak 1-9 untuk menaruh simbolmu.
 1 | 2 | 3
---+---+---
 4 | 5 | 6
---+---+---
 7 | 8 | 9
Giliranmu (X).
Kotak 1-9 (R baru, Q keluar): 5
 X | 2 | 3
---+---+---
 4 | X | 6
---+---+---
 7 | 8 | 9
Komputer (O) sedang berpikir...
Komputer menaruh O di kotak 1.
 O | 2 | 3
---+---+---
 4 | X | 6
---+---+---
 7 | 8 | 9
```

Contoh statistik setelah beberapa kali bermain:

```text
=== Statistik Tic-Tac-Toe ===
Mode               Main Menang Kalah Seri  Win rate
----------------------------------------------------
dua pemain            2      1     0    1         -
komputer mudah        3      3     0    0    100.0%
komputer sedang       4      1     1    2     50.0%
komputer sulit        2      0     1    1      0.0%
----------------------------------------------------
Total: 11 permainan, 5 menang, 2 kalah, 4 seri.
```

Opsi `--benih` mengulang urutan acak yang sama, cocok untuk
menantang teman dengan permainan yang identik. Statistik (main,
menang, kalah, seri, dan win rate) serta riwayat 20 permainan
terakhir disimpan di `tictactoe.json` pada folder tempat program
dijalankan; berkas data itu milik pengguna, bukan bagian dari proyek.
Permainan yang dihentikan di tengah jalan (tombol Q atau Ctrl+C)
tidak dicatat sebagai kalah.
