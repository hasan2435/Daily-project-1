# Day 38 — Latihan Berhitung Cepat di Terminal

Proyek harian ke-38: latihan berhitung cepat Bahasa Indonesia di
terminal. Jawab soal tambah, kurang, kali, bagi, atau campuran
secepat dan setepat mungkin; program menghitung jawaban benar,
streak, dan waktu rata-rata per soal, lalu menyimpan skor terbaik
dan riwayat sesi supaya kemajuanmu bisa dipantau dari hari ke hari.

Pembagian selalu habis dibagi dan pengurangan tidak pernah
menghasilkan bilangan negatif, jadi semua soal bisa dijawab dengan
bilangan bulat.

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

## Cara menjalankan

```bash
cd day-38
python3 berhitung.py
```

Jalankan tanpa argumen untuk mode interaktif (menu angka): latihan,
sprint, statistik, riwayat, atau reset data.

Latihan dari sejumlah soal — 10 soal secara default, bisa diubah
sampai 50 soal, dengan operasi dan tingkat kesulitan yang bisa
dipilih:

```bash
python3 berhitung.py latihan
python3 berhitung.py latihan --operasi kali --kesulitan sedang
python3 berhitung.py latihan --operasi tambah --kesulitan sulit --jumlah 20
python3 berhitung.py latihan --jumlah 15 --benih 7
```

Ada tiga tingkat kesulitan: mudah (angka kecil, tambah/kurang 1-20,
kali 2-9), sedang (angka dua digit, tambah/kurang 10-99, kali 3-15),
dan sulit (angka besar, tambah/kurang 100-999, kali 6-25). Opsi
`--benih` memakai soal yang sama setiap kali, cocok untuk latihan
berulang atau membandingkan hasil dengan teman.

Mode sprint — jawab soal sebanyak-banyaknya dalam waktu yang
ditentukan (default 60 detik, boleh 10 sampai 300 detik). Tekan
Enter pada baris kosong untuk berhenti lebih awal:

```bash
python3 berhitung.py sprint
python3 berhitung.py sprint --detik 30
python3 berhitung.py sprint --operasi bagi --kesulitan sedang --detik 120
```

Lihat statistik dan riwayat sesi:

```bash
python3 berhitung.py statistik
python3 berhitung.py riwayat
python3 berhitung.py riwayat --jumlah 5
```

Hapus semua data sesi yang tersimpan:

```bash
python3 berhitung.py reset --ya
```

Lihat daftar perintah:

```bash
python3 berhitung.py --daftar
```

## Catatan

- Operasi `campuran` memilih acak tambah, kurang, kali, atau bagi
  untuk tiap soal.
- Soal pengurangan dibuat supaya hasilnya tidak negatif: operand
  yang lebih besar selalu diletakkan di depan.
- Soal pembagian dibuat dengan memilih hasil dan pembagi dulu, lalu
  mengalikannya — jadi pembagian selalu habis dan jawabannya bilangan
  bulat.
- Baris kosong saat menjawab satu soal dihitung sebagai jawaban
  salah; jawaban yang bukan angka juga dihitung salah.
- Statistik menghitung total sesi, total soal, akurasi gabungan, dan
  skor terbaik per operasi dan kesulitan (akurasi tertinggi; bila
  seri, sesi yang tercepat).
- Riwayat menyimpan maksimal 50 sesi terakhir; sesi yang lebih lama
  dari itu terhapus otomatis saat sesi baru disimpan.
- Data disimpan di `berhitung.json` pada folder tempat program
  dijalankan; berkas data itu milik pengguna, bukan bagian dari
  proyek.
