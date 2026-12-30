# Day 60 — Kalkulator Ongkir & Berat Volumetrik

Proyek harian ke-60: kalkulator ongkos kirim paket di terminal.
Hitung berat volumetrik dari ukuran paket, tentukan berat yang
dikenai biaya (yang terbesar antara berat aktual dan volumetrik,
dibulatkan ke atas), perkirakan ongkir dari tarif per kg, bandingkan
beberapa layanan sekaligus, dan dapatkan saran ukuran kardus minimal
agar tidak boros ongkir.

Hanya memakai Python standar, tanpa library tambahan.

## Cara menjalankan

```bash
cd day-60
python3 ongkir.py
python3 ongkir.py hitung --berat 1.2 --tarif 9000
python3 ongkir.py hitung --berat 1.2 --panjang 40 --lebar 30 --tinggi 20 --tarif 9000
python3 ongkir.py hitung --berat 0.8 --panjang 50 --lebar 40 --tinggi 30 --tarif 12000 --bulat 0.5
python3 ongkir.py banding --berat 2.3 --panjang 40 --lebar 30 --tinggi 20 --tarif "Reguler:9000,Kilat:15000,Hemat:7000"
python3 ongkir.py kemas --panjang 30 --lebar 20 --tinggi 10 --bantalan 2 --berat 1.5
```

Jalankan tanpa argumen untuk mode interaktif (menu angka).

## Perintah

- `hitung` — ongkir satu layanan dari `--berat` kg dan `--tarif`
  per kg. Tambahkan `--panjang`, `--lebar`, `--tinggi` (cm) untuk
  ikut menghitung berat volumetrik. Opsi lain: `--pembagi`
  volumetrik (bawaan 6000), `--bulat` pembulatan berat ke atas
  dalam kg (bawaan 1, bisa 0.5 atau 0.1), dan `--tambahan` biaya
  tetap seperti asuransi atau packing kayu.
- `banding` — bandingkan beberapa tarif sekaligus dengan format
  `--tarif "Nama:tarif,Nama2:tarif2"`, hasilnya diurutkan dari yang
  termurah. Argumen berat dan ukuran sama seperti `hitung`.
- `kemas` — saran ukuran kardus minimal dari ukuran barang plus
  `--bantalan` cm tiap sisi (bawaan 2), beserta berat volumetrik
  kardus tersebut. Tambahkan `--berat` untuk melihat berat kena
  biaya akhirnya.

## Patokan yang dipakai

- Berat volumetrik = panjang x lebar x tinggi (cm) / pembagi.
  Pembagi yang umum dipakai layanan darat/udara adalah 6000,
  sebagian layanan memakai 4000 atau 5000 — sesuaikan dengan
  ketentuan layanan yang dipakai lewat `--pembagi`.
- Berat kena biaya adalah yang terbesar antara berat aktual dan
  berat volumetrik, lalu dibulatkan ke atas (umumnya per 1 kg,
  sebagian layanan per 0,5 kg).
- Tarif per kg berbeda menurut kota asal, tujuan, dan layanan;
  angka pada contoh di atas hanya ilustrasi, bukan tarif resmi
  ekspedisi mana pun.

## Catatan

Hasilnya perkiraan untuk perencanaan. Tarif akhir mengikuti
penimbangan dan pengukuran ulang di gerai serta ketentuan layanan
yang dipilih.
