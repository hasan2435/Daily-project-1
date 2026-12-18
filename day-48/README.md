# Day 48 — Konverter Warna HEX / RGB / HSL / HSV

Proyek harian ke-48: konverter warna di terminal. Python standar saja,
tanpa library tambahan, bisa dijalankan di terminal/VSCode.

## Fitur

- Ubah warna antara format HEX, RGB, HSL, dan HSV.
- Campur dua warna dengan perbandingan (rasio) tertentu.
- Buat gradasi warna antara dua warna.
- Buat palet harmoni: komplementer, analog, triadik, dan monokromatik.
- Hitung rasio kontras dua warna menurut pedoman WCAG, lengkap dengan
  keterangan lulus/tidak untuk teks normal dan teks besar.
- Mode interaktif (menu angka) bila dijalankan tanpa argumen.

Format warna yang diterima: `#1e90ff`, `#f00`, `rgb(30, 144, 255)`,
`hsl(210, 100%, 56%)`, dan `hsv(210, 88%, 100%)`.

## Cara menjalankan

```bash
cd day-48
python3 warna.py
python3 warna.py ubah "#1e90ff"
python3 warna.py ubah "rgb(30, 144, 255)"
python3 warna.py campur "#ff0000" "#0000ff" --rasio 0.5
python3 warna.py gradasi "#000000" "#ffffff" --langkah 5
python3 warna.py palet "#1e90ff" --jenis triadik
python3 warna.py kontras "#ffffff" "#1e90ff"
```

Jalankan tanpa argumen untuk mode interaktif (menu angka).
