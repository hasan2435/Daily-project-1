# Day 53 — Kalkulator Lari

Proyek harian ke-53: kalkulator lari di terminal. Hitung pace dari
jarak dan waktu, perkirakan waktu tempuh atau jarak dari pace, buat
tabel split per kilometer, prediksi waktu lomba jarak lain (5K, 10K,
half marathon, marathon) dengan rumus Riegel, dan perkirakan kalori
yang terbakar.

Hanya memakai pustaka standar Python, tanpa library tambahan.

## Cara menjalankan

```bash
cd day-53
python3 lari.py
python3 lari.py pace --jarak 10 --waktu 55:00
python3 lari.py waktu --jarak 21.1 --pace 5:30
python3 lari.py jarak --waktu 60:00 --pace 6:00
python3 lari.py split --jarak 10 --pace 5:30
python3 lari.py prediksi --jarak 10 --waktu 55:00
python3 lari.py prediksi --jarak 5 --waktu 25:00 --target 15
python3 lari.py kalori --berat 65 --jarak 10 --waktu 55:00
```

Jalankan tanpa argumen untuk mode interaktif (menu angka).
Format waktu `MM:SS` atau `JJ:MM:SS`, misal `55:00` atau `1:55:30`.

## Catatan

- Pace adalah waktu per kilometer; kecepatan ditampilkan juga dalam
  km/jam.
- Prediksi memakai rumus Riegel `T2 = T1 x (D2/D1)^1,06` dan
  mengasumsikan latihan yang cukup untuk jarak target.
- Kalori diperkirakan kasar sekitar 1 kkal per kg berat badan per
  km; hasil sebenarnya tergantung kecepatan, tanjakan, dan kondisi
  tubuh.
