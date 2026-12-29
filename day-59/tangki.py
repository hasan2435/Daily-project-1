#!/usr/bin/env python3
"""Kalkulator Tangki Air & Pompa di terminal.

Hitung kebutuhan air rumah tangga per hari, saran ukuran tangki
(tandon) yang umum dijual, volume tangki silinder/kotak dari
ukurannya, berapa lama air tangki bertahan, dan waktu pengisian
oleh pompa dari debitnya.

Hanya memakai Python standar, tanpa library tambahan.

Contoh:
    python3 tangki.py
    python3 tangki.py hitung --orang 4
    python3 tangki.py hitung --orang 6 --liter-per-orang 150 --hari 2
    python3 tangki.py volume --bentuk silinder --diameter 90 --tinggi 120
    python3 tangki.py volume --bentuk kotak --panjang 100 --lebar 80 --tinggi 100
    python3 tangki.py tahan --kapasitas 1000 --orang 4
    python3 tangki.py pompa --kapasitas 1000 --debit 25
    python3 tangki.py pompa --kapasitas 1000 --target-menit 30
    python3 tangki.py ukuran
"""

import argparse
import math
import sys

# Ukuran tangki air (liter) yang umum dijual di Indonesia.
UKURAN_UMUM = [250, 300, 500, 550, 650, 800, 1000, 1100, 1200,
               1500, 2000, 2200, 3000, 4000, 5000, 8000, 10000, 16000]

LITER_PER_ORANG_BAWAAN = 120  # perkiraan pemakaian rumahan per hari


def fmt(angka, desimal=0):
    """Format angka ala Indonesia: ribuan pakai titik, desimal koma."""
    teks = f"{angka:,.{desimal}f}"
    return teks.replace(",", "X").replace(".", ",").replace("X", ".")


def saran_ukuran(kebutuhan_liter):
    """Ukuran tangki umum terkecil yang menampung kebutuhan."""
    for ukuran in UKURAN_UMUM:
        if ukuran >= kebutuhan_liter:
            return ukuran
    return None


def hitung_kebutuhan(orang, liter_per_orang, hari, tambahan):
    per_hari = orang * liter_per_orang + tambahan
    total = per_hari * hari
    print("=== Kebutuhan Air Rumah Tangga ===")
    print(f"Penghuni            : {orang} orang")
    print(f"Pemakaian per orang : {fmt(liter_per_orang)} liter/hari")
    if tambahan:
        print(f"Tambahan lain       : {fmt(tambahan)} liter/hari "
              "(siram tanaman, cuci kendaraan, dll.)")
    print(f"Kebutuhan per hari  : {fmt(per_hari)} liter")
    print(f"Cadangan diinginkan : {fmt(hari, 1).rstrip('0').rstrip(',')} hari")
    print(f"Total kapasitas     : {fmt(total)} liter")
    saran = saran_ukuran(total)
    if saran:
        print(f"Saran ukuran tangki : {fmt(saran)} liter "
              f"(isi terpakai sekitar {fmt(total / saran * 100)}% saat penuh)")
        if saran > total * 1.5:
            lebih_kecil = [u for u in UKURAN_UMUM if u < saran]
            if lebih_kecil:
                kecil = lebih_kecil[-1]
                print(f"  Alternatif {fmt(kecil)} liter cukup untuk "
                      f"{fmt(kecil / per_hari, 1)} hari pemakaian.")
    else:
        print("Kebutuhan melebihi ukuran tangki rumahan terbesar "
              f"({fmt(UKURAN_UMUM[-1])} liter); pertimbangkan beberapa "
              "tangki atau tangki beton.")
    print()
    print("Patokan: 100 liter/orang/hari = hemat, 120 = umum, "
          "150-200 = boros (shower lama, taman luas).")
    return per_hari


def hitung_volume(bentuk, diameter, panjang, lebar, tinggi, isi_persen):
    if tinggi <= 0:
        raise ValueError("tinggi harus lebih dari 0 cm")
    if bentuk == "silinder":
        if diameter <= 0:
            raise ValueError("diameter harus lebih dari 0 cm")
        jari = diameter / 2
        volume_cm3 = math.pi * jari * jari * tinggi
        luas_alas = math.pi * jari * jari
        keterangan = (f"silinder diameter {fmt(diameter)} cm, "
                      f"tinggi {fmt(tinggi)} cm")
    else:
        if panjang <= 0 or lebar <= 0:
            raise ValueError("panjang dan lebar harus lebih dari 0 cm")
        volume_cm3 = panjang * lebar * tinggi
        luas_alas = panjang * lebar
        keterangan = (f"kotak {fmt(panjang)} x {fmt(lebar)} x "
                      f"{fmt(tinggi)} cm")
    liter = volume_cm3 / 1000
    print("=== Volume Tangki ===")
    print(f"Bentuk        : {keterangan}")
    print(f"Luas alas     : {fmt(luas_alas / 10000, 2)} m2")
    print(f"Volume penuh  : {fmt(liter)} liter ({fmt(liter / 1000, 2)} m3)")
    if isi_persen is not None:
        if not 0 <= isi_persen <= 100:
            raise ValueError("isi-persen harus antara 0 sampai 100")
        terisi = liter * isi_persen / 100
        print(f"Terisi {fmt(isi_persen)}%     : {fmt(terisi)} liter, "
              f"sisa ruang {fmt(liter - terisi)} liter")
        print(f"Tinggi air    : sekitar {fmt(tinggi * isi_persen / 100, 1)} cm "
              "dari dasar (bila dinding tegak lurus)")
    print()
    print("Catatan: volume terpakai biasanya 90-95% dari volume penuh,")
    print("karena pipa keluar tidak di dasar persis dan ada ruang luapan.")
    return liter


def hitung_tahan(kapasitas, orang, liter_per_orang, tambahan):
    if kapasitas <= 0 or orang <= 0 or liter_per_orang <= 0:
        raise ValueError("kapasitas, orang, dan liter-per-orang harus > 0")
    per_hari = orang * liter_per_orang + tambahan
    hari = kapasitas / per_hari
    print("=== Lama Air Tangki Bertahan ===")
    print(f"Kapasitas tangki : {fmt(kapasitas)} liter")
    print(f"Pemakaian        : {fmt(per_hari)} liter/hari "
          f"({orang} orang x {fmt(liter_per_orang)} liter"
          + (f" + tambahan {fmt(tambahan)} liter" if tambahan else "") + ")")
    print(f"Bertahan         : {fmt(hari, 1)} hari "
          f"(sekitar {fmt(hari * 24, 1)} jam) bila tidak diisi ulang")
    if hari < 1:
        print("Tangki kurang dari kebutuhan sehari; pompa akan sering menyala.")
    elif hari > 3:
        print("Cadangan lebih dari 3 hari; pastikan air tetap berganti agar "
              "tidak mengendap terlalu lama.")
    return hari


def hitung_pompa(kapasitas, debit, dari_persen, ke_persen, target_menit):
    if kapasitas <= 0:
        raise ValueError("kapasitas harus lebih dari 0 liter")
    if not (0 <= dari_persen < ke_persen <= 100):
        raise ValueError("dari-persen harus lebih kecil dari ke-persen (0-100)")
    volume_isi = kapasitas * (ke_persen - dari_persen) / 100
    print("=== Pengisian Tangki oleh Pompa ===")
    print(f"Kapasitas tangki : {fmt(kapasitas)} liter")
    print(f"Diisi dari {fmt(dari_persen)}% ke {fmt(ke_persen)}% : "
          f"{fmt(volume_isi)} liter")
    if debit:
        if debit <= 0:
            raise ValueError("debit harus lebih dari 0 liter/menit")
        menit = volume_isi / debit
        print(f"Debit pompa      : {fmt(debit, 1)} liter/menit")
        print(f"Waktu pengisian  : {fmt(menit, 1)} menit")
    if target_menit:
        if target_menit <= 0:
            raise ValueError("target-menit harus lebih dari 0")
        perlu = volume_isi / target_menit
        print(f"Target waktu     : {fmt(target_menit, 1)} menit")
        print(f"Debit minimum    : {fmt(perlu, 1)} liter/menit")
    if not debit and not target_menit:
        print("Isi --debit (liter/menit) untuk waktu pengisian, atau")
        print("--target-menit untuk debit minimum yang dibutuhkan.")
    print()
    print("Catatan: debit nyata pompa turun bila harus mendorong air ke")
    print("tangki yang tinggi (head) atau lewat pipa panjang/sempit,")
    print("jadi waktu nyata bisa lebih lama dari hitungan ini.")


def tampil_ukuran(liter_per_orang):
    print("=== Ukuran Tangki yang Umum Dijual ===")
    print(f"{'Kapasitas':>12}  {'Cukup untuk (1 hari)':>22}  {'Berat air penuh':>16}")
    for ukuran in UKURAN_UMUM:
        orang = ukuran / liter_per_orang
        print(f"{fmt(ukuran):>9} L  {fmt(orang, 1):>17} orang  "
              f"{fmt(ukuran):>13} kg")
    print()
    print(f"Patokan pemakaian {fmt(liter_per_orang)} liter/orang/hari. "
          "Berat air saja, belum termasuk berat tangki;")
    print("perhitungkan kekuatan dak/dudukan sebelum memilih ukuran besar.")


def tanya_angka(pesan, bawaan=None, bulat=False):
    while True:
        akhiran = f" [{bawaan}]" if bawaan is not None else ""
        jawaban = input(f"{pesan}{akhiran}: ").strip().replace(",", ".")
        if not jawaban and bawaan is not None:
            return bawaan
        try:
            nilai = int(jawaban) if bulat else float(jawaban)
        except ValueError:
            print("  Masukkan angka yang benar.")
            continue
        if nilai <= 0:
            print("  Angka harus lebih dari 0.")
            continue
        return nilai


def mode_interaktif():
    print("Kalkulator Tangki Air & Pompa")
    print("=" * 40)
    while True:
        print()
        print("1. Hitung kebutuhan & saran ukuran tangki")
        print("2. Hitung volume tangki dari ukurannya")
        print("3. Berapa lama air tangki bertahan")
        print("4. Waktu pengisian oleh pompa")
        print("5. Daftar ukuran tangki umum")
        print("0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        print()
        try:
            if pilihan == "1":
                orang = tanya_angka("Jumlah penghuni (orang)", 4, bulat=True)
                liter = tanya_angka("Pemakaian per orang (liter/hari)",
                                    LITER_PER_ORANG_BAWAAN)
                hari = tanya_angka("Cadangan berapa hari", 1)
                tambahan = tanya_angka("Tambahan lain per hari (liter)", 0.0) \
                    if input("Ada pemakaian tambahan? (y/n): ").strip().lower() == "y" else 0
                hitung_kebutuhan(orang, liter, hari, tambahan)
            elif pilihan == "2":
                bentuk = input("Bentuk tangki (silinder/kotak) [silinder]: ") \
                    .strip().lower() or "silinder"
                if bentuk not in ("silinder", "kotak"):
                    print("Bentuk harus 'silinder' atau 'kotak'.")
                    continue
                diameter = panjang = lebar = 0
                if bentuk == "silinder":
                    diameter = tanya_angka("Diameter tangki (cm)")
                else:
                    panjang = tanya_angka("Panjang tangki (cm)")
                    lebar = tanya_angka("Lebar tangki (cm)")
                tinggi = tanya_angka("Tinggi tangki (cm)")
                hitung_volume(bentuk, diameter, panjang, lebar, tinggi, None)
            elif pilihan == "3":
                kapasitas = tanya_angka("Kapasitas tangki (liter)", 1000)
                orang = tanya_angka("Jumlah penghuni (orang)", 4, bulat=True)
                liter = tanya_angka("Pemakaian per orang (liter/hari)",
                                    LITER_PER_ORANG_BAWAAN)
                hitung_tahan(kapasitas, orang, liter, 0)
            elif pilihan == "4":
                kapasitas = tanya_angka("Kapasitas tangki (liter)", 1000)
                debit = tanya_angka("Debit pompa (liter/menit)", 25)
                hitung_pompa(kapasitas, debit, 0, 100, None)
            elif pilihan == "5":
                tampil_ukuran(LITER_PER_ORANG_BAWAAN)
            elif pilihan == "0":
                print("Sampai jumpa!")
                return
            else:
                print("Pilihan tidak dikenal, ketik angka 0-5.")
        except (EOFError, KeyboardInterrupt):
            print("\nSampai jumpa!")
            return


def buat_parser():
    parser = argparse.ArgumentParser(
        description="Kalkulator tangki air & pompa di terminal.")
    sub = parser.add_subparsers(dest="perintah")

    p = sub.add_parser("hitung", help="kebutuhan air & saran ukuran tangki")
    p.add_argument("--orang", type=int, required=True,
                   help="jumlah penghuni")
    p.add_argument("--liter-per-orang", type=float,
                   default=LITER_PER_ORANG_BAWAAN,
                   help="pemakaian per orang per hari (bawaan 120)")
    p.add_argument("--hari", type=float, default=1,
                   help="cadangan berapa hari (bawaan 1)")
    p.add_argument("--tambahan", type=float, default=0,
                   help="pemakaian tambahan per hari dalam liter")

    p = sub.add_parser("volume", help="volume tangki dari ukurannya (cm)")
    p.add_argument("--bentuk", choices=["silinder", "kotak"],
                   default="silinder")
    p.add_argument("--diameter", type=float, default=0,
                   help="diameter tangki silinder (cm)")
    p.add_argument("--panjang", type=float, default=0,
                   help="panjang tangki kotak (cm)")
    p.add_argument("--lebar", type=float, default=0,
                   help="lebar tangki kotak (cm)")
    p.add_argument("--tinggi", type=float, required=True,
                   help="tinggi tangki (cm)")
    p.add_argument("--isi-persen", type=float, default=None,
                   help="persen terisi saat ini (0-100)")

    p = sub.add_parser("tahan", help="berapa lama air tangki bertahan")
    p.add_argument("--kapasitas", type=float, required=True,
                   help="kapasitas tangki (liter)")
    p.add_argument("--orang", type=int, required=True,
                   help="jumlah penghuni")
    p.add_argument("--liter-per-orang", type=float,
                   default=LITER_PER_ORANG_BAWAAN)
    p.add_argument("--tambahan", type=float, default=0)

    p = sub.add_parser("pompa", help="waktu pengisian / debit minimum pompa")
    p.add_argument("--kapasitas", type=float, required=True,
                   help="kapasitas tangki (liter)")
    p.add_argument("--debit", type=float, default=None,
                   help="debit pompa (liter/menit)")
    p.add_argument("--dari-persen", type=float, default=0,
                   help="level awal tangki dalam persen (bawaan 0)")
    p.add_argument("--ke-persen", type=float, default=100,
                   help="level akhir tangki dalam persen (bawaan 100)")
    p.add_argument("--target-menit", type=float, default=None,
                   help="target waktu pengisian (menit)")

    p = sub.add_parser("ukuran", help="daftar ukuran tangki umum")
    p.add_argument("--liter-per-orang", type=float,
                   default=LITER_PER_ORANG_BAWAAN)
    return parser


def main(argv=None):
    parser = buat_parser()
    args = parser.parse_args(argv)
    if not args.perintah:
        mode_interaktif()
        return 0
    try:
        if args.perintah == "hitung":
            if args.orang <= 0 or args.liter_per_orang <= 0 or args.hari <= 0:
                raise ValueError("orang, liter-per-orang, dan hari harus > 0")
            hitung_kebutuhan(args.orang, args.liter_per_orang,
                             args.hari, args.tambahan)
        elif args.perintah == "volume":
            hitung_volume(args.bentuk, args.diameter, args.panjang,
                          args.lebar, args.tinggi, args.isi_persen)
        elif args.perintah == "tahan":
            hitung_tahan(args.kapasitas, args.orang,
                         args.liter_per_orang, args.tambahan)
        elif args.perintah == "pompa":
            hitung_pompa(args.kapasitas, args.debit, args.dari_persen,
                         args.ke_persen, args.target_menit)
        elif args.perintah == "ukuran":
            tampil_ukuran(args.liter_per_orang)
    except ValueError as galat:
        print(f"Kesalahan: {galat}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
