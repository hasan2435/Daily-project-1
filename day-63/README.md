# Day 63 — Pembuat Jadwal Piket & Rotasi Tugas

Proyek harian ke-63: program terminal untuk membuat jadwal piket yang
adil bagi kelas, kantor, kos, atau tim kecil. Petugas bergiliran
secara merata (selisih jumlah piket antarorang paling banyak satu),
tidak ada yang kebagian dua hari berturut-turut selama jumlah orang
mencukupi, akhir pekan bisa dilewati, dan tugas harian seperti sapu,
pel, atau buang sampah ikut dibagi bergiliran.

Hanya memakai pustaka standar Python, tanpa library tambahan.

## Cara menjalankan

```bash
cd day-63
python3 piket.py
python3 piket.py buat Andi Budi Citra Dedi Eka --hari 10
python3 piket.py buat Andi Budi Citra Dedi --mulai 2027-01-04 --sampai 2027-01-29 --per-hari 2 --lewati-akhir-pekan
python3 piket.py buat --file nama.txt --hari 14 --tugas "Sapu,Pel,Buang sampah" --simpan jadwal.csv
```

Jalankan tanpa argumen untuk mode interaktif.

## Opsi perintah `buat`

- `nama` — nama petugas, pisahkan dengan spasi (minimal 2 orang).
- `--file nama.txt` — baca nama dari berkas teks, satu nama per baris.
- `--hari N` — jumlah hari jadwal dibuat (bawaan 7).
- `--mulai YYYY-MM-DD` — tanggal mulai (bawaan hari ini).
- `--sampai YYYY-MM-DD` — tanggal akhir; menggantikan `--hari`.
- `--per-hari N` — jumlah petugas per hari (bawaan 1).
- `--lewati-akhir-pekan` — Sabtu dan Minggu tidak dijadwalkan.
- `--tugas "Sapu,Pel,..."` — daftar tugas yang dibagi bergiliran.
- `--seed N` — urutan acak awal bisa diulang persis dengan angka yang sama.
- `--simpan berkas.txt` / `--simpan berkas.csv` — simpan jadwal ke berkas.

Di akhir program menampilkan jumlah piket per orang, jadi keadilan
pembagiannya langsung terlihat.
