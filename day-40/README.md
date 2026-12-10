# Day 40 — Permainan Mastermind di Terminal

Proyek harian ke-40: permainan Mastermind di terminal. Komputer
menyusun kode rahasia dari warna-warna, dan tugasmu menebaknya
sebelum jumlah tebakan habis. Setiap tebakan dibalas petunjuk:
tanda hitam berarti ada warna yang benar di posisi yang benar,
tanda putih berarti ada warna yang benar tapi di posisi yang
salah. Satu warna boleh muncul lebih dari sekali di kode rahasia,
dan urutan tanda petunjuk tidak menunjukkan posisi — kamulah yang
harus menyimpulkannya dari semua tebakan sebelumnya.

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

## Cara menjalankan

```bash
cd day-40
python3 mastermind.py
```

Jalankan tanpa argumen untuk mode interaktif (menu angka): main,
lihat cara bermain, daftar warna, atau skor terbaik.

Main langsung di tingkat kesulitan tertentu:

```bash
python3 mastermind.py --kesulitan mudah
python3 mastermind.py --kesulitan sedang
python3 mastermind.py --kesulitan sulit
```

Main dengan kode rahasia sendiri (misalnya untuk main berdua,
satu orang menyusun kodenya, satu orang menebak):

```bash
python3 mastermind.py --kode MKBH
python3 mastermind.py --kode MKBHPU
```

Lihat daftar warna dan cara bermain:

```bash
python3 mastermind.py --daftar
python3 mastermind.py --aturan
```

## Tingkat kesulitan

| Tingkat | Lubang | Warna | Tebakan |
|---------|--------|-------|---------|
| Mudah   | 4      | 6     | 10      |
| Sedang  | 5      | 8     | 12      |
| Sulit   | 6      | 8     | 12      |

## Daftar warna

Tebakan ditulis dengan huruf warna, boleh pakai spasi, huruf
kecil juga diterima. Contoh: `MKBH` atau `m k b h`.

- M = merah
- K = kuning
- H = hijau
- B = biru
- P = putih
- O = oranye
- U = ungu
- C = cokelat

Tingkat mudah hanya memakai 6 warna pertama (M, K, H, B, P, O).
Tingkat sedang dan sulit memakai semua 8 warna.

## Cara membaca petunjuk

Setiap tebakan dibalas dengan rangkaian tanda:

- `●` (hitam): satu warna benar DAN posisinya benar.
- `○` (putih): satu warna benar TAPI posisinya salah.
- `-`: tidak ada warna yang cocok sama sekali.

Contoh: kode rahasia `M K B H`, tebakan `M B K P` dibalas `●○○`
— satu merah di posisi benar, dan biru serta kuning benar
warnanya tapi salah posisi. Satu warna tidak pernah dihitung dua
kali: bila kode hanya punya satu biru, tebakan dengan dua biru
paling banyak mendapat satu petunjuk untuk warna biru.

Ketik `keluar` kapan saja untuk berhenti bermain; kode rahasia
akan ditampilkan.

## Skor terbaik

Bila menang, jumlah tebakanmu dicatat sebagai skor terbaik untuk
tingkat kesulitan itu bila lebih sedikit dari skor sebelumnya.
Skor terbaik bisa dilihat dari menu interaktif (pilihan 4).
Tingkat "kode sendiri" (`--kode`) tidak mencatat skor.

## Catatan

- Data skor tersimpan di `mastermind_skor.json` pada folder tempat
  program dijalankan. Berkas data itu milik pengguna, bukan bagian
  dari proyek, jadi jangan ikut diunggah ke repositori.
- Kode rahasia disusun acak setiap ronde; satu warna boleh muncul
  lebih dari sekali.
