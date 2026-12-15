#!/usr/bin/env python3
"""Kalkulator Ukuran Sepatu Internasional.

Ubah ukuran sepatu antara EU, US, UK, dan panjang kaki (cm/JP)
untuk pria, wanita, dan anak. Hanya memakai Python standar.

Contoh:
    python3 sepatu.py
    python3 sepatu.py ubah --dari eu --nilai 42 --jenis pria
    python3 sepatu.py ubah --dari us --nilai 8.5 --jenis wanita
    python3 sepatu.py kaki 26.5 --jenis pria
    python3 sepatu.py tabel --jenis anak
"""

import argparse
import sys

# Tabel pendekatan umum: (EU, US, UK, panjang kaki cm)
# Ukuran antar merek bisa berbeda sekitar setengah nomor, jadi hasil
# program ini adalah patokan awal, bukan jaminan pas di kaki.
TABEL = {
    "pria": [
        (39, 6.5, 6, 24.5),
        (40, 7, 6.5, 25.0),
        (40.5, 7.5, 7, 25.4),
        (41, 8, 7.5, 25.7),
        (42, 8.5, 8, 26.0),
        (42.5, 9, 8.5, 26.5),
        (43, 9.5, 9, 27.0),
        (44, 10, 9.5, 27.5),
        (44.5, 10.5, 10, 28.0),
        (45, 11, 10.5, 28.3),
        (46, 12, 11.5, 29.2),
        (47, 13, 12.5, 30.0),
        (48, 14, 13.5, 30.8),
    ],
    "wanita": [
        (35, 5, 3, 22.0),
        (36, 5.5, 3.5, 22.5),
        (36.5, 6, 4, 22.9),
        (37, 6.5, 4.5, 23.3),
        (37.5, 7, 5, 23.7),
        (38, 7.5, 5.5, 24.0),
        (38.5, 8, 6, 24.4),
        (39, 8.5, 6.5, 24.8),
        (40, 9, 7, 25.2),
        (40.5, 9.5, 7.5, 25.6),
        (41, 10, 8, 26.0),
        (42, 11, 9, 26.9),
        (43, 12, 10, 27.7),
    ],
    "anak": [
        (25, 8.5, 8, 15.5),
        (26, 9.5, 9, 16.2),
        (27, 10.5, 10, 16.9),
        (28, 11, 10.5, 17.5),
        (29, 11.5, 11, 18.1),
        (30, 12.5, 12, 18.8),
        (31, 13, 12.5, 19.4),
        (32, 1, 13.5, 20.0),
        (33, 1.5, 1, 20.7),
        (34, 2.5, 2, 21.3),
        (35, 3.5, 3, 22.0),
        (36, 4.5, 3.5, 22.6),
        (37, 5, 4.5, 23.3),
        (38, 5.5, 5, 23.9),
        (39, 6.5, 6, 24.5),
    ],
}

KOLOM = {"eu": 0, "us": 1, "uk": 2, "cm": 3, "jp": 3}
LABEL = {"eu": "EU", "us": "US", "uk": "UK", "cm": "panjang kaki (cm)", "jp": "JP (cm)"}


def angka(teks):
    """Ubah teks angka yang boleh memakai koma menjadi float."""
    try:
        return float(str(teks).replace(",", "."))
    except ValueError:
        raise argparse.ArgumentTypeError("angka tidak valid: %s" % teks)


def fmt(nilai):
    """Tampilkan 42.0 sebagai 42 dan 42.5 sebagai 42,5."""
    if float(nilai).is_integer():
        return str(int(nilai))
    return ("%.1f" % nilai).replace(".", ",")


def baris_terdekat(jenis, dari, nilai):
    """Cari baris tabel yang nilainya paling dekat dengan masukan."""
    idx = KOLOM[dari]
    return min(TABEL[jenis], key=lambda baris: abs(baris[idx] - nilai))


def tampil_baris(jenis, baris, catatan=None):
    eu, us, uk, cm = baris
    print("Jenis        : %s" % jenis)
    print("EU           : %s" % fmt(eu))
    print("US           : %s" % fmt(us))
    print("UK           : %s" % fmt(uk))
    print("JP / kaki    : %s cm" % fmt(cm))
    if catatan:
        print(catatan)


def cmd_ubah(args):
    baris = baris_terdekat(args.jenis, args.dari, args.nilai)
    idx = KOLOM[args.dari]
    catatan = None
    if abs(baris[idx] - args.nilai) > 0.01:
        catatan = (
            "Catatan: %s %s tidak ada persis di tabel, ditampilkan "
            "ukuran terdekat (%s %s)."
            % (LABEL[args.dari], fmt(args.nilai), LABEL[args.dari], fmt(baris[idx]))
        )
    tampil_baris(args.jenis, baris, catatan)
    return 0


def cmd_kaki(args):
    if args.cm <= 0:
        print("Panjang kaki harus lebih dari 0 cm.", file=sys.stderr)
        return 1
    # Beri ruang gerak jari sekitar 0,5 cm di ujung sepatu.
    target = args.cm + args.ruang
    calon = [b for b in TABEL[args.jenis] if b[3] >= target]
    baris = calon[0] if calon else TABEL[args.jenis][-1]
    print("Panjang kaki : %s cm (ruang jari %s cm)" % (fmt(args.cm), fmt(args.ruang)))
    tampil_baris(args.jenis, baris)
    if not calon:
        print("Catatan: kaki lebih panjang dari ukuran terbesar di tabel.")
    print("Tips: ukur kaki sore hari sambil berdiri, ambil kaki yang lebih panjang.")
    return 0


def cmd_tabel(args):
    jenis_list = [args.jenis] if args.jenis else list(TABEL)
    for jenis in jenis_list:
        print("Tabel ukuran %s" % jenis)
        print("%-6s %-6s %-6s %s" % ("EU", "US", "UK", "Kaki (cm)"))
        print("-" * 28)
        for eu, us, uk, cm in TABEL[jenis]:
            print("%-6s %-6s %-6s %s" % (fmt(eu), fmt(us), fmt(uk), fmt(cm)))
        print()
    return 0


def tanya(teks, bawaan=None):
    akhir = " [%s]" % bawaan if bawaan else ""
    jawab = input("%s%s: " % (teks, akhir)).strip()
    return jawab or (bawaan or "")


def pilih_jenis():
    print("Jenis: 1) pria  2) wanita  3) anak")
    pilihan = tanya("Pilih jenis (1-3)", "1")
    return {"1": "pria", "2": "wanita", "3": "anak"}.get(pilihan, "pria")


def mode_interaktif():
    print("Kalkulator Ukuran Sepatu Internasional")
    print("=" * 38)
    while True:
        print()
        print("1) Ubah ukuran (EU/US/UK/cm)")
        print("2) Dari panjang kaki (cm)")
        print("3) Lihat tabel ukuran")
        print("0) Keluar")
        pilihan = tanya("Pilih menu", "0")
        if pilihan == "0":
            print("Sampai jumpa!")
            return 0
        try:
            if pilihan == "1":
                jenis = pilih_jenis()
                dari = tanya("Dari ukuran (eu/us/uk/cm)", "eu").lower()
                if dari not in KOLOM:
                    print("Pilihan ukuran tidak dikenal, pakai eu/us/uk/cm.")
                    continue
                nilai = angka(tanya("Nilai ukuran"))
                cmd_ubah(argparse.Namespace(jenis=jenis, dari=dari, nilai=nilai))
            elif pilihan == "2":
                jenis = pilih_jenis()
                cm = angka(tanya("Panjang kaki (cm)"))
                cmd_kaki(argparse.Namespace(jenis=jenis, cm=cm, ruang=0.5))
            elif pilihan == "3":
                cmd_tabel(argparse.Namespace(jenis=pilih_jenis()))
            else:
                print("Menu tidak dikenal.")
        except (ValueError, argparse.ArgumentTypeError):
            print("Masukan angka tidak valid, coba lagi.")
        except (EOFError, KeyboardInterrupt):
            print("\nSampai jumpa!")
            return 0


def buat_parser():
    parser = argparse.ArgumentParser(
        description="Ubah ukuran sepatu EU/US/UK dan panjang kaki (cm)."
    )
    sub = parser.add_subparsers(dest="perintah")

    p_ubah = sub.add_parser("ubah", help="ubah satu ukuran ke ukuran lain")
    p_ubah.add_argument("--dari", choices=sorted(KOLOM), default="eu",
                        help="ukuran asal: eu, us, uk, cm, atau jp (bawaan: eu)")
    p_ubah.add_argument("--nilai", type=angka, required=True,
                        help="nilai ukuran asal, mis. 42 atau 8.5")
    p_ubah.add_argument("--jenis", choices=sorted(TABEL), default="pria",
                        help="pria, wanita, atau anak (bawaan: pria)")
    p_ubah.set_defaults(func=cmd_ubah)

    p_kaki = sub.add_parser("kaki", help="cari ukuran dari panjang kaki")
    p_kaki.add_argument("cm", type=angka, help="panjang kaki dalam cm, mis. 26.5")
    p_kaki.add_argument("--jenis", choices=sorted(TABEL), default="pria",
                        help="pria, wanita, atau anak (bawaan: pria)")
    p_kaki.add_argument("--ruang", type=angka, default=0.5,
                        help="ruang jari di ujung sepatu dalam cm (bawaan: 0.5)")
    p_kaki.set_defaults(func=cmd_kaki)

    p_tabel = sub.add_parser("tabel", help="tampilkan tabel ukuran")
    p_tabel.add_argument("--jenis", choices=sorted(TABEL), default=None,
                         help="batasi ke satu jenis; kosongkan untuk semua")
    p_tabel.set_defaults(func=cmd_tabel)

    return parser


def main(argv=None):
    parser = buat_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        return mode_interaktif()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
