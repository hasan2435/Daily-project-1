# Day 57 — Kalkulator Kebutuhan Panel Surya & Baterai

Proyek harian ke-57: kalkulator kebutuhan panel surya di terminal.
Perkirakan kapasitas panel surya (Wp) dan baterai (Ah) dari pemakaian
listrik harian, hitung total beban dari daftar peralatan, dan lihat
daya peralatan rumah tangga yang umum. Berguna untuk merancang sistem
panel surya rumahan skala kecil sebelum membeli perangkat.

Hanya memakai Python standar, tanpa library tambahan.

## Cara menjalankan

```bash
cd day-57
python3 panel.py
python3 panel.py hitung --kwh 5
python3 panel.py hitung --kwh 5 --jam-matahari 4.5 --cadangan 1 --tegangan 24
python3 panel.py hitung --kwh 2 --beban-puncak 800 --jenis-baterai lithium
python3 panel.py beban --item "Lampu:10:5:6" --item "Kulkas:100:1:24"
python3 panel.py peralatan
```

Jalankan tanpa argumen untuk mode interaktif (menu angka).

## Perintah

- `hitung` — kebutuhan panel minimum dalam Wp, pilihan jumlah panel
  per ukuran umum (100-550 Wp), kapasitas baterai dalam Wh dan Ah,
  dan bila diisi: saran ukuran inverter dari `--beban-puncak` serta
  perkiraan biaya panel dari `--harga-wp`. Opsi: `--kwh` (wajib),
  `--jam-matahari` (bawaan 4,5), `--cadangan` hari (bawaan 1),
  `--tegangan` baterai (bawaan 24 V), `--jenis-baterai`
  (`timbal` atau `lithium`), dan `--efisiensi` sistem (bawaan 0,8).
- `beban` — total pemakaian harian dari daftar peralatan dengan
  format `--item "Nama:watt:jumlah:jam"` (bisa diulang), lengkap
  dengan beban puncak, panel minimum, dan saran inverter.
- `peralatan` — tabel daya peralatan rumah tangga yang umum sebagai
  patokan awal sebelum menghitung beban.

## Patokan yang dipakai

- Kebutuhan panel (Wp) = pemakaian harian (Wh) dibagi jam matahari
  efektif dan efisiensi sistem. Jam matahari efektif di Indonesia
  umumnya sekitar 4-5 jam/hari, tergantung daerah dan musim.
- Efisiensi sistem bawaan 80% untuk menutup rugi-rugi kabel,
  pengendali muatan, inverter, debu, dan suhu panel.
- Baterai timbal-asam dihitung hanya memakai 50% kapasitasnya
  (kedalaman pakai) agar awet, sedangkan lithium 80%.
- Inverter disarankan minimal beban puncak ditambah margin 25%.

## Catatan

Hasilnya perkiraan awal untuk perencanaan, bukan desain akhir.
Daya peralatan pada perintah `peralatan` adalah perkiraan kasar;
cek label daya di peralatanmu sendiri. Untuk pemasangan sebenarnya,
konsultasikan dengan teknisi agar ukuran kabel, pengaman, rangka,
dan proteksi petir sesuai standar keselamatan.
