#!/usr/bin/env python3
"""Kalkulator ongkir: berat volumetrik, berat kena biaya, dan perbandingan tarif.

Hanya memakai Python standar. Jalankan tanpa argumen untuk mode interaktif.
"""

import argparse
import math
import sys


def format_rupiah(nilai):
    return "Rp" + f"{round(nilai):,}".replace(",", ".")


def format_kg(nilai):
    teks = f"{nilai:.2f}".rstrip("0").rstrip(".")
    return teks.replace(".", ",") + " kg"


def berat_volumetrik(panjang, lebar, tinggi, pembagi=6000):
    """Berat volumetrik (kg) dari ukuran paket dalam cm."""
    if min(panjang, lebar, tinggi) <= 0:
        raise ValueError("Ukuran paket harus lebih dari 0 cm.")
    if pembagi <= 0:
        raise ValueError("Pembagi volumetrik harus lebih dari 0.")
    return panjang * lebar * tinggi / pembagi


def bulatkan_berat(berat, kelipatan=1.0):
    """Bulatkan berat ke atas ke kelipatan terdekat (mis. 1, 0.5, atau 0.1 kg)."""
    if berat <= 0:
        raise ValueError("Berat harus lebih dari 0 kg.")
    if kelipatan <= 0:
        raise ValueError("Kelipatan pembulatan harus lebih dari 0.")
    return math.ceil(berat / kelipatan - 1e-9) * kelipatan


def hitung_ongkir(berat_aktual, tarif_per_kg, panjang=None, lebar=None,
                  tinggi=None, pembagi=6000, kelipatan=1.0, biaya_tambahan=0):
    if berat_aktual <= 0:
        raise ValueError("Berat aktual harus lebih dari 0 kg.")
    if tarif_per_kg < 0 or biaya_tambahan < 0:
        raise ValueError("Tarif dan biaya tambahan tidak boleh negatif.")
    volumetrik = None
    if None not in (panjang, lebar, tinggi):
        volumetrik = berat_volumetrik(panjang, lebar, tinggi, pembagi)
    berat_dasar = max(berat_aktual, volumetrik or 0)
    berat_kena = bulatkan_berat(berat_dasar, kelipatan)
    total = berat_kena * tarif_per_kg + biaya_tambahan
    return {
        "berat_aktual": berat_aktual,
        "berat_volumetrik": volumetrik,
        "berat_dasar": berat_dasar,
        "berat_kena": berat_kena,
        "tarif_per_kg": tarif_per_kg,
        "biaya_tambahan": biaya_tambahan,
        "total": total,
        "penentu": "volumetrik" if volumetrik and volumetrik > berat_aktual else "aktual",
    }


def tampilkan_hasil(hasil):
    print(f"Berat aktual     : {format_kg(hasil['berat_aktual'])}")
    if hasil["berat_volumetrik"] is not None:
        print(f"Berat volumetrik : {format_kg(hasil['berat_volumetrik'])}")
    print(f"Penentu tarif    : berat {hasil['penentu']}")
    print(f"Berat kena biaya : {format_kg(hasil['berat_kena'])}")
    print(f"Tarif per kg     : {format_rupiah(hasil['tarif_per_kg'])}")
    if hasil["biaya_tambahan"]:
        print(f"Biaya tambahan   : {format_rupiah(hasil['biaya_tambahan'])}")
    print(f"Perkiraan ongkir : {format_rupiah(hasil['total'])}")


def urai_tarif(teks):
    """Urai 'Reguler:9000,Kilat:15000' menjadi daftar (nama, tarif)."""
    hasil = []
    for bagian in teks.split(","):
        bagian = bagian.strip()
        if not bagian:
            continue
        if ":" not in bagian:
            raise ValueError(f"Format tarif tidak valid: {bagian!r} "
                             "(contoh: Reguler:9000,Kilat:15000)")
        nama, _, nilai = bagian.partition(":")
        nama = nama.strip()
        try:
            tarif = float(nilai.strip().replace(".", "").replace(",", ".")
                          if nilai.strip().count(".") and "," not in nilai
                          else nilai.strip().replace(",", "."))
        except ValueError:
            raise ValueError(f"Tarif untuk {nama!r} bukan angka: {nilai.strip()!r}")
        if not nama or tarif < 0:
            raise ValueError(f"Tarif tidak valid: {bagian!r}")
        hasil.append((nama, tarif))
    if not hasil:
        raise ValueError("Isi minimal satu tarif, contoh: Reguler:9000")
    return hasil


def perintah_hitung(args):
    hasil = hitung_ongkir(
        args.berat, args.tarif, args.panjang, args.lebar, args.tinggi,
        args.pembagi, args.bulat, args.tambahan)
    tampilkan_hasil(hasil)
    return 0


def perintah_banding(args):
    tarif_list = urai_tarif(args.tarif)
    baris = []
    for nama, tarif in tarif_list:
        hasil = hitung_ongkir(args.berat, tarif, args.panjang, args.lebar,
                              args.tinggi, args.pembagi, args.bulat,
                              args.tambahan)
        baris.append((nama, tarif, hasil))
    berat_kena = baris[0][2]["berat_kena"]
    print(f"Berat kena biaya: {format_kg(berat_kena)} "
          f"(penentu: berat {baris[0][2]['penentu']})")
    print()
    print(f"{'Layanan':<24} {'Tarif/kg':>14} {'Total':>14}")
    print("-" * 54)
    for nama, tarif, hasil in sorted(baris, key=lambda b: b[2]["total"]):
        print(f"{nama:<24} {format_rupiah(tarif):>14} "
              f"{format_rupiah(hasil['total']):>14}")
    termurah = min(baris, key=lambda b: b[2]["total"])
    print()
    print(f"Termurah: {termurah[0]} ({format_rupiah(termurah[2]['total'])})")
    return 0


def perintah_kemas(args):
    """Saran ukuran kardus dari ukuran barang + bantalan tiap sisi."""
    if min(args.panjang, args.lebar, args.tinggi) <= 0:
        raise ValueError("Ukuran barang harus lebih dari 0 cm.")
    if args.bantalan < 0:
        raise ValueError("Bantalan tidak boleh negatif.")
    p = args.panjang + 2 * args.bantalan
    l = args.lebar + 2 * args.bantalan
    t = args.tinggi + 2 * args.bantalan
    print(f"Ukuran barang : {args.panjang:g} x {args.lebar:g} x {args.tinggi:g} cm")
    print(f"Bantalan      : {args.bantalan:g} cm tiap sisi")
    print(f"Kardus minimal: {p:g} x {l:g} x {t:g} cm")
    volumetrik = berat_volumetrik(p, l, t, args.pembagi)
    print(f"Berat volumetrik kardus itu: {format_kg(volumetrik)} "
          f"(pembagi {args.pembagi:g})")
    if args.berat:
        hasil = hitung_ongkir(args.berat, 0, p, l, t, args.pembagi, args.bulat)
        print(f"Berat kena biaya bila berat aktual {format_kg(args.berat)}: "
              f"{format_kg(hasil['berat_kena'])} (penentu: {hasil['penentu']})")
    print("Catatan: kardus yang jauh lebih besar dari barang menaikkan "
          "berat volumetrik dan ongkir.")
    return 0


def tanya_angka(pesan, bawaan=None):
    while True:
        teks = input(pesan).strip().replace(",", ".")
        if not teks and bawaan is not None:
            return bawaan
        try:
            return float(teks)
        except ValueError:
            print("Masukkan angka yang valid.")


def mode_interaktif():
    print("=== Kalkulator Ongkir & Berat Volumetrik ===")
    while True:
        print()
        print("1. Hitung ongkir satu layanan")
        print("2. Bandingkan beberapa tarif")
        print("3. Saran ukuran kardus")
        print("0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        try:
            if pilihan == "0":
                print("Sampai jumpa!")
                return 0
            if pilihan in ("1", "2"):
                berat = tanya_angka("Berat aktual (kg): ")
                pakai_ukuran = input("Hitung berat volumetrik juga? (y/n): ").strip().lower()
                p = l = t = None
                if pakai_ukuran == "y":
                    p = tanya_angka("Panjang paket (cm): ")
                    l = tanya_angka("Lebar paket (cm): ")
                    t = tanya_angka("Tinggi paket (cm): ")
                if pilihan == "1":
                    tarif = tanya_angka("Tarif per kg (Rp): ")
                    tampilkan_hasil(hitung_ongkir(berat, tarif, p, l, t))
                else:
                    teks = input("Tarif, contoh Reguler:9000,Kilat:15000 : ")
                    args = argparse.Namespace(
                        berat=berat, tarif=teks, panjang=p, lebar=l, tinggi=t,
                        pembagi=6000, bulat=1.0, tambahan=0)
                    perintah_banding(args)
            elif pilihan == "3":
                args = argparse.Namespace(
                    panjang=tanya_angka("Panjang barang (cm): "),
                    lebar=tanya_angka("Lebar barang (cm): "),
                    tinggi=tanya_angka("Tinggi barang (cm): "),
                    bantalan=tanya_angka("Bantalan tiap sisi (cm) [2]: ", 2),
                    pembagi=6000, berat=None, bulat=1.0)
                perintah_kemas(args)
            else:
                print("Pilihan tidak dikenal.")
        except (ValueError, EOFError, KeyboardInterrupt) as galat:
            if isinstance(galat, (EOFError, KeyboardInterrupt)):
                print()
                return 0
            print(f"Galat: {galat}")


def tambah_argumen_ukuran(parser, wajib_berat=True):
    if wajib_berat:
        parser.add_argument("--berat", type=float, required=True,
                            help="berat aktual paket dalam kg")
    parser.add_argument("--panjang", type=float, help="panjang paket (cm)")
    parser.add_argument("--lebar", type=float, help="lebar paket (cm)")
    parser.add_argument("--tinggi", type=float, help="tinggi paket (cm)")
    parser.add_argument("--pembagi", type=float, default=6000,
                        help="pembagi volumetrik (bawaan 6000; sebagian "
                             "layanan memakai 4000 atau 5000)")
    parser.add_argument("--bulat", type=float, default=1.0,
                        help="pembulatan berat ke atas dalam kg "
                             "(bawaan 1; bisa 0.5 atau 0.1)")
    parser.add_argument("--tambahan", type=float, default=0,
                        help="biaya tambahan tetap dalam rupiah "
                             "(mis. asuransi atau packing kayu)")


def buat_parser():
    parser = argparse.ArgumentParser(
        description="Kalkulator ongkir dan berat volumetrik paket.")
    sub = parser.add_subparsers(dest="perintah")

    p_hitung = sub.add_parser("hitung", help="hitung ongkir satu layanan")
    tambah_argumen_ukuran(p_hitung)
    p_hitung.add_argument("--tarif", type=float, required=True,
                          help="tarif per kg dalam rupiah")
    p_hitung.set_defaults(fungsi=perintah_hitung)

    p_banding = sub.add_parser("banding", help="bandingkan beberapa tarif")
    tambah_argumen_ukuran(p_banding)
    p_banding.add_argument("--tarif", required=True,
                           help='daftar tarif, contoh "Reguler:9000,Kilat:15000"')
    p_banding.set_defaults(fungsi=perintah_banding)

    p_kemas = sub.add_parser("kemas", help="saran ukuran kardus minimal")
    p_kemas.add_argument("--panjang", type=float, required=True,
                         help="panjang barang (cm)")
    p_kemas.add_argument("--lebar", type=float, required=True,
                         help="lebar barang (cm)")
    p_kemas.add_argument("--tinggi", type=float, required=True,
                         help="tinggi barang (cm)")
    p_kemas.add_argument("--bantalan", type=float, default=2,
                         help="ruang bantalan tiap sisi dalam cm (bawaan 2)")
    p_kemas.add_argument("--berat", type=float,
                         help="berat aktual barang dalam kg (opsional)")
    p_kemas.add_argument("--pembagi", type=float, default=6000,
                         help="pembagi volumetrik (bawaan 6000)")
    p_kemas.add_argument("--bulat", type=float, default=1.0,
                         help="pembulatan berat ke atas dalam kg (bawaan 1)")
    p_kemas.set_defaults(fungsi=perintah_kemas)
    return parser


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        return mode_interaktif()
    parser = buat_parser()
    args = parser.parse_args(argv)
    ukuran = [getattr(args, nama, None) for nama in ("panjang", "lebar", "tinggi")]
    if args.perintah in ("hitung", "banding") and any(u is not None for u in ukuran) \
            and any(u is None for u in ukuran):
        parser.error("--panjang, --lebar, dan --tinggi harus diisi bersamaan")
    try:
        return args.fungsi(args)
    except ValueError as galat:
        print(f"Galat: {galat}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
