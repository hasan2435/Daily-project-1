#!/usr/bin/env python3
"""Kalkulator kebutuhan panel surya dan baterai di terminal.

Perkirakan kapasitas panel surya (Wp) dan baterai (Ah) dari pemakaian
listrik harian, hitung total beban dari daftar peralatan, dan lihat
daya peralatan rumah tangga yang umum. Berguna untuk merancang sistem
panel surya rumahan skala kecil sebelum membeli perangkat.

Hanya memakai Python standar, tanpa library tambahan.

Contoh:
    python3 panel.py
    python3 panel.py hitung --kwh 5
    python3 panel.py hitung --kwh 5 --jam-matahari 4.5 --cadangan 1 --tegangan 24
    python3 panel.py hitung --kwh 2 --beban-puncak 800 --jenis-baterai lithium
    python3 panel.py beban --item "Lampu:10:5:6" --item "Kulkas:100:1:24"
    python3 panel.py peralatan
"""

import argparse
import math
import sys

# Daya peralatan rumah tangga yang umum, dalam watt.
# Angka ini perkiraan kasar; cek label daya di peralatanmu sendiri.
PERALATAN = [
    ("Lampu LED", 10),
    ("Kipas angin", 50),
    ("TV LED 43 inci", 80),
    ("Kulkas 1 pintu", 100),
    ("Kulkas 2 pintu", 150),
    ("Mesin cuci", 350),
    ("Pompa air", 250),
    ("Rice cooker (memasak)", 400),
    ("Setrika", 350),
    ("Komputer desktop", 250),
    ("Laptop (mengisi daya)", 65),
    ("AC 1/2 PK", 400),
    ("AC 1 PK", 800),
    ("Dispenser air panas", 350),
    ("Router Wi-Fi", 10),
]

# Ukuran panel yang umum dijual, dalam Wp.
UKURAN_PANEL = [100, 200, 300, 400, 550]

# Kedalaman pengosongan (depth of discharge) yang aman per jenis baterai.
# Baterai timbal-asam sebaiknya hanya dipakai separuh kapasitasnya agar
# awet, sedangkan lithium bisa dipakai lebih dalam.
KEDALAMAN = {
    "timbal": 0.5,
    "lithium": 0.8,
}


def fmt(angka, desimal=1):
    """Format angka gaya Indonesia: pemisah ribuan titik, desimal koma."""
    teks = f"{angka:,.{desimal}f}"
    return teks.replace(",", "X").replace(".", ",").replace("X", ".")


def rupiah(angka):
    return "Rp" + fmt(round(angka), 0)


def kebutuhan_panel_wp(kwh_per_hari, jam_matahari, efisiensi):
    """Kapasitas panel minimum dalam Wp.

    Energi harian (Wh) dibagi jam matahari efektif dan efisiensi sistem
    (rugi-rugi kabel, pengendali muatan, inverter, debu, dan suhu).
    """
    return kwh_per_hari * 1000 / (jam_matahari * efisiensi)


def kebutuhan_baterai(kwh_per_hari, hari_cadangan, tegangan, kedalaman):
    """Kapasitas baterai yang dibutuhkan dalam Wh dan Ah."""
    wh = kwh_per_hari * 1000 * hari_cadangan / kedalaman
    return wh, wh / tegangan


def rekomendasi_inverter(beban_puncak):
    """Ukuran inverter yang disarankan: beban puncak ditambah margin 25%."""
    perlu = beban_puncak * 1.25
    ukuran_umum = [300, 500, 800, 1000, 1500, 2000, 3000, 5000]
    for ukuran in ukuran_umum:
        if ukuran >= perlu:
            return ukuran
    return math.ceil(perlu / 1000) * 1000


def tampil_hitung(kwh, jam_matahari, cadangan, tegangan, jenis, efisiensi,
                  beban_puncak=None, harga_wp=None):
    kedalaman = KEDALAMAN[jenis]
    wp = kebutuhan_panel_wp(kwh, jam_matahari, efisiensi)
    wh_baterai, ah_baterai = kebutuhan_baterai(kwh, cadangan, tegangan, kedalaman)

    print(f"Pemakaian listrik      : {fmt(kwh, 2)} kWh/hari")
    print(f"Jam matahari efektif   : {fmt(jam_matahari)} jam/hari")
    print(f"Efisiensi sistem       : {fmt(efisiensi * 100, 0)}%")
    print()
    print(f"Kebutuhan panel surya  : minimal {fmt(wp, 0)} Wp")
    for ukuran in UKURAN_PANEL:
        jumlah = math.ceil(wp / ukuran)
        print(f"  - {jumlah} panel x {ukuran} Wp = {jumlah * ukuran} Wp")
    if harga_wp:
        print(f"Perkiraan biaya panel  : {rupiah(wp * harga_wp)} "
              f"(pada {rupiah(harga_wp)}/Wp, belum termasuk rangka dan kabel)")
    print()
    print(f"Baterai ({jenis}, kedalaman pakai {fmt(kedalaman * 100, 0)}%, "
          f"cadangan {fmt(cadangan)} hari):")
    print(f"  Kapasitas total      : {fmt(wh_baterai, 0)} Wh")
    print(f"  Pada tegangan {fmt(tegangan, 0)} V   : {fmt(ah_baterai, 0)} Ah")
    for ukuran_ah in (50, 100, 200):
        jumlah = math.ceil(ah_baterai / ukuran_ah)
        print(f"  - {jumlah} baterai x {ukuran_ah} Ah/{fmt(tegangan, 0)} V")
    if beban_puncak:
        print()
        print(f"Beban puncak           : {fmt(beban_puncak, 0)} W")
        print(f"Inverter disarankan    : minimal "
              f"{fmt(rekomendasi_inverter(beban_puncak), 0)} W "
              f"(beban puncak + margin 25%)")
    print()
    print("Catatan: hasil ini perkiraan awal. Jam matahari efektif di")
    print("Indonesia umumnya sekitar 4-5 jam/hari, tergantung daerah dan")
    print("musim. Untuk pemasangan sebenarnya, konsultasikan dengan")
    print("teknisi agar ukuran kabel, pengaman, dan rangka sesuai.")


def parse_item(teks):
    """Ubah teks 'Nama:watt:jumlah:jam' menjadi tuple."""
    bagian = teks.rsplit(":", 3)
    if len(bagian) != 4:
        raise ValueError(
            f"format item harus 'Nama:watt:jumlah:jam', bukan '{teks}'")
    nama = bagian[0].strip()
    watt, jumlah, jam = float(bagian[1]), float(bagian[2]), float(bagian[3])
    if watt <= 0 or jumlah <= 0 or jam <= 0 or jam > 24:
        raise ValueError(f"watt, jumlah, dan jam (maks 24) harus positif: '{teks}'")
    return nama, watt, jumlah, jam


def tampil_beban(items, jam_matahari, efisiensi):
    total_wh = 0.0
    beban_puncak = 0.0
    print(f"{'Peralatan':<24} {'Watt':>7} {'Jml':>4} {'Jam':>5} {'Wh/hari':>10}")
    print("-" * 54)
    for nama, watt, jumlah, jam in items:
        wh = watt * jumlah * jam
        total_wh += wh
        beban_puncak += watt * jumlah
        print(f"{nama:<24} {fmt(watt, 0):>7} {fmt(jumlah, 0):>4} "
              f"{fmt(jam):>5} {fmt(wh, 0):>10}")
    print("-" * 54)
    print(f"{'TOTAL':<24} {'':>7} {'':>4} {'':>5} {fmt(total_wh, 0):>10}")
    print()
    kwh = total_wh / 1000
    print(f"Total pemakaian        : {fmt(total_wh, 0)} Wh/hari "
          f"({fmt(kwh, 2)} kWh/hari)")
    print(f"Beban puncak (semua nyala bersamaan): {fmt(beban_puncak, 0)} W")
    wp = kebutuhan_panel_wp(kwh, jam_matahari, efisiensi)
    print(f"Panel surya minimal    : {fmt(wp, 0)} Wp "
          f"(jam matahari {fmt(jam_matahari)} jam, efisiensi {fmt(efisiensi * 100, 0)}%)")
    print(f"Inverter disarankan    : minimal "
          f"{fmt(rekomendasi_inverter(beban_puncak), 0)} W")
    print()
    print("Lanjutkan dengan perintah hitung untuk ukuran baterai, contoh:")
    print(f"  python3 panel.py hitung --kwh {kwh:.2f} "
          f"--beban-puncak {beban_puncak:.0f}")


def tampil_peralatan():
    print("Daya peralatan rumah tangga yang umum (perkiraan kasar):")
    print()
    for nama, watt in PERALATAN:
        print(f"  {nama:<28} {fmt(watt, 0):>5} W")
    print()
    print("Cek label daya di peralatanmu sendiri untuk angka yang pasti,")
    print("lalu hitung totalnya dengan perintah beban.")


def tanya_angka(pesan, bawaan=None):
    while True:
        akhiran = f" [{bawaan}]" if bawaan is not None else ""
        jawaban = input(f"{pesan}{akhiran}: ").strip().replace(",", ".")
        if not jawaban and bawaan is not None:
            return float(bawaan)
        try:
            nilai = float(jawaban)
        except ValueError:
            print("  Masukkan angka, contoh 5 atau 4.5")
            continue
        if nilai <= 0:
            print("  Angka harus lebih dari nol.")
            continue
        return nilai


def mode_interaktif():
    print("Kalkulator Kebutuhan Panel Surya & Baterai")
    print("==========================================")
    while True:
        print()
        print("1. Hitung kebutuhan panel dan baterai")
        print("2. Lihat daya peralatan umum")
        print("0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "0":
            print("Sampai jumpa!")
            return
        if pilihan == "2":
            print()
            tampil_peralatan()
            continue
        if pilihan != "1":
            print("Pilihan tidak dikenal, ketik 1, 2, atau 0.")
            continue
        print()
        kwh = tanya_angka("Pemakaian listrik per hari (kWh)")
        jam = tanya_angka("Jam matahari efektif per hari", 4.5)
        cadangan = tanya_angka("Cadangan baterai (hari)", 1)
        tegangan = tanya_angka("Tegangan baterai (V: 12/24/48)", 24)
        jenis = input("Jenis baterai (timbal/lithium) [timbal]: ").strip().lower()
        if jenis not in KEDALAMAN:
            jenis = "timbal"
        print()
        tampil_hitung(kwh, jam, cadangan, tegangan, jenis, 0.8)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Kalkulator kebutuhan panel surya dan baterai.")
    sub = parser.add_subparsers(dest="perintah")

    p_hitung = sub.add_parser("hitung", help="hitung kebutuhan panel dan baterai")
    p_hitung.add_argument("--kwh", type=float, required=True,
                          help="pemakaian listrik per hari dalam kWh")
    p_hitung.add_argument("--jam-matahari", type=float, default=4.5,
                          help="jam matahari efektif per hari (bawaan 4.5)")
    p_hitung.add_argument("--cadangan", type=float, default=1,
                          help="cadangan baterai dalam hari (bawaan 1)")
    p_hitung.add_argument("--tegangan", type=float, default=24,
                          help="tegangan baterai dalam volt (bawaan 24)")
    p_hitung.add_argument("--jenis-baterai", choices=sorted(KEDALAMAN),
                          default="timbal", help="jenis baterai (bawaan timbal)")
    p_hitung.add_argument("--efisiensi", type=float, default=0.8,
                          help="efisiensi sistem 0-1 (bawaan 0.8)")
    p_hitung.add_argument("--beban-puncak", type=float, default=None,
                          help="beban puncak dalam watt, untuk saran inverter")
    p_hitung.add_argument("--harga-wp", type=float, default=None,
                          help="harga panel per Wp dalam rupiah (opsional)")

    p_beban = sub.add_parser("beban", help="hitung total beban dari peralatan")
    p_beban.add_argument("--item", action="append", required=True,
                         help="'Nama:watt:jumlah:jam', bisa diulang")
    p_beban.add_argument("--jam-matahari", type=float, default=4.5)
    p_beban.add_argument("--efisiensi", type=float, default=0.8)

    sub.add_parser("peralatan", help="daftar daya peralatan umum")

    args = parser.parse_args(argv)

    try:
        if args.perintah is None:
            mode_interaktif()
        elif args.perintah == "hitung":
            if args.kwh <= 0 or args.jam_matahari <= 0 or args.cadangan <= 0 \
                    or args.tegangan <= 0:
                parser.error("kwh, jam-matahari, cadangan, dan tegangan "
                             "harus lebih dari nol")
            if not 0 < args.efisiensi <= 1:
                parser.error("efisiensi harus antara 0 dan 1")
            tampil_hitung(args.kwh, args.jam_matahari, args.cadangan,
                          args.tegangan, args.jenis_baterai, args.efisiensi,
                          args.beban_puncak, args.harga_wp)
        elif args.perintah == "beban":
            items = [parse_item(teks) for teks in args.item]
            tampil_beban(items, args.jam_matahari, args.efisiensi)
        elif args.perintah == "peralatan":
            tampil_peralatan()
    except (ValueError, KeyboardInterrupt, EOFError) as galat:
        if isinstance(galat, ValueError):
            print(f"Kesalahan: {galat}", file=sys.stderr)
            return 1
        print("\nDibatalkan.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
