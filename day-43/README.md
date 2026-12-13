# Day 43 — Kalkulator Cat Dinding

Proyek harian ke-43: kalkulator kebutuhan cat di terminal. Hitung
berapa liter cat yang dibutuhkan untuk mengecat dinding ruangan
(setelah dikurangi pintu dan jendela) atau plafon, berapa kaleng
yang sebaiknya dibeli, dan perkiraan biayanya.

Hanya memakai Python standar, tanpa library tambahan, dan bisa
dijalankan di terminal/VSCode.

## Cara menjalankan

```bash
cd day-43
python3 cat.py
python3 cat.py hitung --panjang 4 --lebar 3 --tinggi 3
python3 cat.py hitung --panjang 4 --lebar 3 --tinggi 3 --lapis 2 --pintu 1 --jendela 2 --plafon --harga 45000
python3 cat.py plafon --panjang 4 --lebar 3 --lapis 2
python3 cat.py kaleng 7.5
```

Jalankan tanpa argumen untuk mode interaktif: program akan menanyakan
ukuran ruangan satu per satu.

## Aturan yang dipakai

- Luas dinding = keliling ruangan x tinggi, dikurangi bukaan
  (pintu standar 0,9 x 2,1 m dan jendela standar 1,2 x 1,0 m).
- Daya sebar bawaan 10 m2 per liter per lapis, bisa diubah lewat
  `--daya-sebar` sesuai keterangan di kaleng cat.
- Cadangan bawaan 10% untuk tumpahan dan sisa, bisa diubah lewat
  `--cadangan`.
- Saran kaleng memakai ukuran umum 20, 5, 2,5, dan 1 liter, dipilih
  kombinasi dengan total volume terkecil yang tetap mencukupi.
- Harga bersifat opsional lewat `--harga` (rupiah per liter).

Hasilnya perkiraan untuk belanja bahan, bukan pengganti pengukuran
langsung di lokasi.
