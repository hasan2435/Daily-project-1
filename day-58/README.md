# Day 58 — Kalkulator Porsi Makanan Acara

Proyek harian ke-58: kalkulator porsi makanan acara di terminal.
Perkirakan kebutuhan bahan untuk nasi kotak, prasmanan, snack box,
dan tumpeng mini dari jumlah tamu, lengkap dengan cadangan porsi,
daftar belanja yang dibulatkan ke kemasan umum (kg beras, ekor ayam,
dus air mineral, galon), dan hitungan anggaran dari dana yang ada.

Hanya memakai Python standar, tanpa library tambahan.

## Cara menjalankan

```bash
cd day-58
python3 katering.py
python3 katering.py hitung --tamu 100 --menu nasi-kotak
python3 katering.py hitung --tamu 250 --menu prasmanan --cadangan 15
python3 katering.py hitung --tamu 80 --menu snack-box --harga-per-porsi 12000
python3 katering.py budget --dana 5000000 --harga-per-porsi 25000
python3 katering.py menu
```

Jalankan tanpa argumen untuk mode interaktif (menu angka).

## Perintah

- `hitung` — kebutuhan bahan dan daftar belanja dari `--tamu`
  (wajib), `--menu` (`nasi-kotak`, `prasmanan`, `snack-box`, atau
  `tumpeng-mini`; bawaan `nasi-kotak`), `--cadangan` persen
  (bawaan 10), dan `--harga-per-porsi` rupiah bila ingin sekalian
  melihat total anggaran.
- `budget` — dari `--dana` dan `--harga-per-porsi`, hitung porsi
  terbanyak yang bisa dibeli, sisa dana, dan jumlah tamu yang aman
  diundang bila tetap menyiapkan cadangan.
- `menu` — daftar menu beserta takaran bahan per porsi.

## Patokan yang dipakai

- Beras mentah sekitar 90-110 gram per porsi, tergantung jenis menu.
- Satu ekor ayam utuh diperkirakan jadi 10 potong.
- Air mineral kemasan dihitung per dus isi 48, minuman prasmanan
  per galon 19 liter.
- Cadangan bawaan 10% untuk tamu tak terduga; naikkan jadi 15-20%
  untuk acara terbuka seperti pengajian atau hajatan kampung.

## Catatan

Hasilnya perkiraan awal untuk perencanaan dan belanja, bukan takaran
pasti. Sesuaikan dengan kebiasaan makan tamu, menu tambahan, dan
harga bahan di daerahmu. Untuk acara besar, konsultasikan juga
dengan juru masak atau penyedia katering yang akan menangani.
