# Day 51 — Pembagi Kelompok & Pengacak Nama

Proyek harian ke-51: alat pengacak nama di terminal. Bagi peserta
menjadi beberapa kelompok yang seimbang, pilih pemenang undian, atau
buat urutan presentasi — cukup dari daftar nama yang diketik langsung
atau dibaca dari berkas teks. Python standar saja, tanpa library
tambahan.

## Fitur

- **Bagi kelompok**: nama diacak lalu dibagi rata; selisih jumlah
  anggota antar kelompok paling banyak 1 orang.
- **Undian pemenang**: pilih 1 atau beberapa pemenang dari peserta.
- **Urutan presentasi**: acak urutan tampil peserta.
- Nama bisa diberikan sebagai argumen, atau lewat `--file nama.txt`
  (satu nama per baris, baris diawali `#` diabaikan). Nama ganda
  otomatis dibuang.
- Opsi `--seed` membuat hasil acak bisa diulang persis sama, berguna
  kalau hasil pembagian perlu dibuktikan ulang.
- Opsi `--simpan hasil.txt` menyimpan hasil ke berkas teks.
- Mode interaktif menu angka bila dijalankan tanpa argumen.

## Cara menjalankan

```bash
cd day-51
python3 acak.py
python3 acak.py kelompok Andi Budi Citra Dedi Eka Fani --jumlah 2
python3 acak.py kelompok --file nama.txt --jumlah 4 --seed 42
python3 acak.py undian Andi Budi Citra Dedi Eka --pemenang 2
python3 acak.py urutan Andi Budi Citra Dedi Eka
python3 acak.py kelompok Andi Budi Citra Dedi --jumlah 2 --simpan hasil.txt
```

Contoh isi `nama.txt`:

```text
# Daftar peserta kelas A
Andi
Budi
Citra
Dedi
```
