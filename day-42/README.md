# Day 42 — Penerjemah Kode Morse

Proyek harian ke-42: penerjemah kode Morse di terminal. Ubah teks
menjadi kode Morse, terjemahkan kode Morse kembali menjadi teks,
lihat daftar kode huruf, angka, dan tanda baca, atau latihan
menebak huruf dari kodenya.

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

## Cara menjalankan

```bash
cd day-42
python3 morse.py
```

Jalankan tanpa argumen untuk mode interaktif (menu angka): teks ke
Morse, Morse ke teks, daftar kode, atau latihan menebak.

Ubah teks menjadi kode Morse:

```bash
python3 morse.py ke "Halo dunia"
python3 morse.py ke SOS
```

Terjemahkan kode Morse menjadi teks (huruf dipisah spasi, kata
dipisah `/`):

```bash
python3 morse.py dari "... --- ..."
python3 morse.py dari ".... .- .-.. --- / -.. ..- -. .. .-"
```

Lihat daftar semua kode:

```bash
python3 morse.py daftar
```

Latihan menebak huruf/angka dari kodenya:

```bash
python3 morse.py latihan
python3 morse.py latihan --jumlah 20
python3 morse.py latihan --jumlah 10 --benih 7
```

Opsi `--benih` membuat urutan soal bisa diulang sama persis.

## Aturan yang dipakai

- Titik (`.`) adalah sinyal pendek, garis (`-`) sinyal panjang.
- Antar huruf dipisah satu spasi, antar kata dipisah ` / `.
- Mendukung huruf A-Z, angka 0-9, dan tanda baca umum
  (`. , ? ' ! / ( ) & : ; = + - _ " @`).
- Karakter atau kode yang tidak dikenal dilaporkan dan dilewati
  (saat menerjemahkan Morse, kode asing ditandai `?`).

## Contoh

```bash
$ python3 morse.py ke "Halo dunia"
.... .- .-.. --- / -.. ..- -. .. .-

$ python3 morse.py dari "... --- ..."
SOS
```

## Catatan

- Program ini tidak menyimpan data apa pun.
