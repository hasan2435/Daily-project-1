#!/usr/bin/env python3
"""Kalkulator ukuran layar dan rasio aspek di terminal.

Hitung lebar dan tinggi fisik layar dari ukuran diagonal (inci) dan
rasio aspek, kerapatan piksel (PPI) dari resolusi, jarak tonton yang
nyaman, dan sederhanakan rasio aspek dari resolusi apa pun. Berguna
saat memilih TV, monitor, atau membandingkan layar HP.

Hanya memakai Python standar, tanpa library tambahan.

Contoh:
    python3 layar.py
    python3 layar.py hitung --inci 55 --rasio 16:9 --resolusi 3840x2160
    python3 layar.py hitung --inci 27 --rasio 16:9 --resolusi 2560x1440
    python3 layar.py rasio --lebar 1920 --tinggi 1080
    python3 layar.py ppi --inci 6.7 --resolusi 2400x1080
    python3 layar.py jarak --inci 55
    python3 layar.py jarak --jarak 2.5
    python3 layar.py ukuran
"""

import argparse
import math
import sys

INCI_KE_CM = 2.54

# Rasio aspek yang umum ditemui beserta sebutannya.
RASIO_UMUM = {
    (4, 3): "TV / monitor lama",
    (16, 9): "widescreen (TV dan monitor umum)",
    (16, 10): "monitor laptop / kerja",
    (21, 9): "ultrawide",
    (32, 9): "super ultrawide",
    (3, 2): "laptop / tablet produktivitas",
    (1, 1): "persegi",
    (9, 16): "vertikal (video pendek)",
    (20, 9): "layar HP modern",
    (19, 9): "layar HP",
    (18, 9): "layar HP 2:1",
    (2, 1): "2:1",
    (5, 4): "monitor lama",
    (5, 3): "layar lebar lama",
}

# Ukuran layar yang sering dijual, untuk perintah `ukuran`.
UKURAN_UMUM = [
    ("HP", 6.1, (19, 9), "2400x1080"),
    ("HP", 6.7, (20, 9), "2400x1080"),
    ("Tablet", 10.9, (4, 3), "2360x1640"),
    ("Laptop", 14, (16, 10), "1920x1200"),
    ("Laptop", 15.6, (16, 9), "1920x1080"),
    ("Monitor", 24, (16, 9), "1920x1080"),
    ("Monitor", 27, (16, 9), "2560x1440"),
    ("Monitor", 32, (16, 9), "3840x2160"),
    ("Monitor ultrawide", 34, (21, 9), "3440x1440"),
    ("TV", 32, (16, 9), "1920x1080"),
    ("TV", 43, (16, 9), "3840x2160"),
    ("TV", 55, (16, 9), "3840x2160"),
    ("TV", 65, (16, 9), "3840x2160"),
    ("TV", 75, (16, 9), "3840x2160"),
    ("TV", 85, (16, 9), "3840x2160"),
]


def fmt(angka, desimal=1):
    """Format angka gaya Indonesia: pemisah ribuan titik, desimal koma."""
    teks = f"{angka:,.{desimal}f}"
    return teks.replace(",", "X").replace(".", ",").replace("X", ".")


def parse_rasio(teks):
    """Ubah teks '16:9' menjadi pasangan (16, 9)."""
    bagian = teks.replace("/", ":").split(":")
    if len(bagian) != 2:
        raise ValueError("rasio harus berbentuk seperti 16:9")
    lebar, tinggi = float(bagian[0]), float(bagian[1])
    if lebar <= 0 or tinggi <= 0:
        raise ValueError("rasio harus lebih dari nol")
    return lebar, tinggi


def parse_resolusi(teks):
    """Ubah teks '3840x2160' menjadi pasangan (3840, 2160)."""
    bagian = teks.lower().replace("*", "x").split("x")
    if len(bagian) != 2:
        raise ValueError("resolusi harus berbentuk seperti 3840x2160")
    lebar, tinggi = int(bagian[0]), int(bagian[1])
    if lebar <= 0 or tinggi <= 0:
        raise ValueError("resolusi harus lebih dari nol")
    return lebar, tinggi


def dimensi(inci, rasio):
    """Lebar dan tinggi fisik layar (cm) dari diagonal dan rasio aspek."""
    rw, rh = rasio
    penyebut = math.hypot(rw, rh)
    lebar_inci = inci * rw / penyebut
    tinggi_inci = inci * rh / penyebut
    return lebar_inci * INCI_KE_CM, tinggi_inci * INCI_KE_CM


def hitung_ppi(inci, resolusi):
    """Kerapatan piksel (pixel per inch) dari diagonal dan resolusi."""
    lebar_px, tinggi_px = resolusi
    return math.hypot(lebar_px, tinggi_px) / inci


def nama_resolusi(resolusi):
    """Sebutan umum untuk resolusi yang dikenal."""
    dikenal = {
        (1280, 720): "HD / 720p",
        (1920, 1080): "Full HD / 1080p",
        (2560, 1440): "QHD / 1440p",
        (3840, 2160): "4K UHD / 2160p",
        (7680, 4320): "8K UHD / 4320p",
        (3440, 1440): "UWQHD ultrawide",
        (5120, 1440): "super ultrawide",
        (1920, 1200): "WUXGA",
        (1366, 768): "HD laptop lama",
    }
    return dikenal.get(resolusi, "")


def jarak_ideal(inci, rasio=(16, 9)):
    """Rentang jarak tonton nyaman (meter) untuk layar 16:9.

    Patokan sudut pandang sekitar 30-40 derajat: jarak kira-kira
    1,2 sampai 1,6 kali diagonal layar. Untuk rasio lain, lebar
    layar dipakai sebagai acuan agar sudut pandangnya sebanding.
    """
    lebar_cm, _ = dimensi(inci, rasio)
    lebar_16_9_cm, _ = dimensi(inci, (16, 9))
    faktor = lebar_cm / lebar_16_9_cm
    diagonal_m = inci * INCI_KE_CM / 100
    return diagonal_m * 1.2 * faktor, diagonal_m * 1.6 * faktor


def cmd_hitung(args):
    try:
        rasio = parse_rasio(args.rasio)
        resolusi = parse_resolusi(args.resolusi) if args.resolusi else None
    except ValueError as galat:
        print(f"Masukan tidak valid: {galat}")
        return 1
    if args.inci <= 0:
        print("Ukuran inci harus lebih dari nol.")
        return 1

    lebar_cm, tinggi_cm = dimensi(args.inci, rasio)
    luas_cm2 = lebar_cm * tinggi_cm
    dekat, jauh = jarak_ideal(args.inci, rasio)

    print(f"Layar {fmt(args.inci)} inci, rasio {args.rasio}")
    print(f"  Lebar layar   : {fmt(lebar_cm)} cm")
    print(f"  Tinggi layar  : {fmt(tinggi_cm)} cm")
    print(f"  Diagonal      : {fmt(args.inci * INCI_KE_CM)} cm")
    print(f"  Luas layar    : {fmt(luas_cm2, 0)} cm2 "
          f"({fmt(luas_cm2 / 10000, 2)} m2)")
    print(f"  Jarak tonton  : {fmt(dekat, 2)} - {fmt(jauh, 2)} m "
          f"(sudut pandang 30-40 derajat)")
    if resolusi:
        ppi = hitung_ppi(args.inci, resolusi)
        sebutan = nama_resolusi(resolusi)
        label = f" ({sebutan})" if sebutan else ""
        total_mp = resolusi[0] * resolusi[1] / 1_000_000
        print(f"  Resolusi      : {resolusi[0]}x{resolusi[1]}{label}")
        print(f"  Total piksel  : {fmt(total_mp, 2)} megapiksel")
        print(f"  Kerapatan     : {fmt(ppi, 0)} PPI")
        if ppi >= 300:
            penilaian = "sangat tajam, piksel hampir tak terlihat"
        elif ppi >= 200:
            penilaian = "tajam untuk jarak dekat"
        elif ppi >= 110:
            penilaian = "cukup tajam untuk monitor meja"
        elif ppi >= 70:
            penilaian = "wajar untuk TV jarak jauh"
        else:
            penilaian = "piksel mudah terlihat dari dekat"
        print(f"  Penilaian     : {penilaian}")
    return 0


def cmd_rasio(args):
    if args.lebar <= 0 or args.tinggi <= 0:
        print("Lebar dan tinggi harus lebih dari nol.")
        return 1
    pembagi = math.gcd(args.lebar, args.tinggi)
    sederhana = (args.lebar // pembagi, args.tinggi // pembagi)
    desimal = args.lebar / args.tinggi
    print(f"Resolusi / ukuran : {args.lebar} x {args.tinggi}")
    print(f"Rasio aspek       : {sederhana[0]}:{sederhana[1]}")
    print(f"Dalam desimal     : {fmt(desimal, 3)} : 1")
    sebutan = RASIO_UMUM.get(sederhana)
    if sebutan:
        print(f"Sebutan           : {sebutan}")
    else:
        # Cari rasio umum terdekat agar tetap ada gambaran.
        terdekat = min(
            RASIO_UMUM,
            key=lambda r: abs(r[0] / r[1] - desimal),
        )
        print(f"Rasio umum terdekat: {terdekat[0]}:{terdekat[1]} "
              f"({RASIO_UMUM[terdekat]})")
    return 0


def cmd_ppi(args):
    try:
        resolusi = parse_resolusi(args.resolusi)
    except ValueError as galat:
        print(f"Masukan tidak valid: {galat}")
        return 1
    if args.inci <= 0:
        print("Ukuran inci harus lebih dari nol.")
        return 1
    ppi = hitung_ppi(args.inci, resolusi)
    # Jarak piksel (pitch) dalam mm.
    pitch_mm = 25.4 / ppi
    print(f"Layar {fmt(args.inci)} inci, resolusi "
          f"{resolusi[0]}x{resolusi[1]}")
    print(f"  Kerapatan piksel : {fmt(ppi, 0)} PPI")
    print(f"  Jarak antar piksel: {fmt(pitch_mm, 3)} mm")
    return 0


def cmd_jarak(args):
    if args.inci:
        dekat, jauh = jarak_ideal(args.inci)
        print(f"TV / layar {fmt(args.inci)} inci (16:9)")
        print(f"  Jarak tonton nyaman: {fmt(dekat, 2)} - {fmt(jauh, 2)} m")
        print("  Lebih dekat dari itu gambar terasa memenuhi pandangan,")
        print("  lebih jauh detail 4K mulai tidak terasa bedanya.")
        return 0
    if args.jarak:
        # Balik rumusnya: inci = jarak / (1,2..1,6) / 0,0254
        inci_besar = args.jarak / 1.2 / (INCI_KE_CM / 100)
        inci_kecil = args.jarak / 1.6 / (INCI_KE_CM / 100)
        print(f"Jarak duduk {fmt(args.jarak, 2)} m dari layar")
        print(f"  Ukuran layar yang pas: sekitar "
              f"{fmt(inci_kecil, 0)} - {fmt(inci_besar, 0)} inci")
        umum = [u for _, u, _, _ in UKURAN_UMUM
                if inci_kecil - 3 <= u <= inci_besar + 3]
        if umum:
            pilihan = ", ".join(f"{fmt(u, 0)} inci" for u in sorted(set(umum)))
            print(f"  Ukuran umum terdekat : {pilihan}")
        return 0
    print("Isi salah satu: --inci untuk jarak dari ukuran layar, "
          "atau --jarak untuk ukuran layar dari jarak duduk.")
    return 1


def cmd_ukuran(_args):
    print("Ukuran layar yang umum dijual")
    print(f"{'Jenis':<18} {'Inci':>6} {'Rasio':>7} "
          f"{'Lebar x Tinggi (cm)':>22} {'PPI':>6}")
    print("-" * 64)
    for jenis, inci, rasio, resolusi_teks in UKURAN_UMUM:
        lebar_cm, tinggi_cm = dimensi(inci, rasio)
        ppi = hitung_ppi(inci, parse_resolusi(resolusi_teks))
        print(f"{jenis:<18} {fmt(inci):>6} "
              f"{rasio[0]}:{rasio[1]:<5} "
              f"{fmt(lebar_cm):>9} x {fmt(tinggi_cm):<9} "
              f"{fmt(ppi, 0):>6}")
    print()
    print("PPI dihitung dari resolusi contoh tiap ukuran; "
          "model lain bisa berbeda.")
    return 0


def tanya_angka(pesan, bawaan=None):
    while True:
        akhiran = f" [{bawaan}]" if bawaan is not None else ""
        jawaban = input(f"{pesan}{akhiran}: ").strip().replace(",", ".")
        if not jawaban and bawaan is not None:
            return bawaan
        try:
            nilai = float(jawaban)
        except ValueError:
            print("  Masukkan angka, contoh: 55 atau 6.7")
            continue
        if nilai <= 0:
            print("  Angka harus lebih dari nol.")
            continue
        return nilai


def mode_interaktif():
    print("Kalkulator Ukuran Layar & Rasio Aspek")
    print("1. Hitung lebar, tinggi, dan jarak tonton layar")
    print("2. Sederhanakan rasio aspek dari resolusi")
    print("3. Hitung PPI layar")
    print("4. Rekomendasi jarak / ukuran layar")
    print("5. Daftar ukuran layar umum")
    print("0. Keluar")
    while True:
        try:
            pilihan = input("\nPilih menu (0-5): ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        try:
            if pilihan == "0":
                return 0
            elif pilihan == "1":
                inci = tanya_angka("Ukuran layar (inci)")
                rasio = input("Rasio aspek [16:9]: ").strip() or "16:9"
                resolusi = input(
                    "Resolusi, contoh 3840x2160 (kosongkan bila tidak tahu): "
                ).strip() or None
                cmd_hitung(argparse.Namespace(
                    inci=inci, rasio=rasio, resolusi=resolusi))
            elif pilihan == "2":
                lebar = int(tanya_angka("Lebar (piksel)"))
                tinggi = int(tanya_angka("Tinggi (piksel)"))
                cmd_rasio(argparse.Namespace(lebar=lebar, tinggi=tinggi))
            elif pilihan == "3":
                inci = tanya_angka("Ukuran layar (inci)")
                resolusi = input("Resolusi, contoh 2560x1440: ").strip()
                cmd_ppi(argparse.Namespace(inci=inci, resolusi=resolusi))
            elif pilihan == "4":
                inci = tanya_angka("Ukuran layar (inci)", bawaan=55)
                cmd_jarak(argparse.Namespace(inci=inci, jarak=None))
            elif pilihan == "5":
                cmd_ukuran(None)
            else:
                print("Pilihan tidak dikenal, ketik angka 0-5.")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Kalkulator ukuran layar dan rasio aspek di terminal.")
    sub = parser.add_subparsers(dest="perintah")

    p = sub.add_parser("hitung", help="lebar, tinggi, luas, dan jarak layar")
    p.add_argument("--inci", type=float, required=True,
                   help="ukuran diagonal layar dalam inci")
    p.add_argument("--rasio", default="16:9", help="rasio aspek, bawaan 16:9")
    p.add_argument("--resolusi", help="resolusi, contoh 3840x2160")
    p.set_defaults(fungsi=cmd_hitung)

    p = sub.add_parser("rasio", help="sederhanakan rasio aspek")
    p.add_argument("--lebar", type=int, required=True, help="lebar piksel")
    p.add_argument("--tinggi", type=int, required=True, help="tinggi piksel")
    p.set_defaults(fungsi=cmd_rasio)

    p = sub.add_parser("ppi", help="hitung kerapatan piksel (PPI)")
    p.add_argument("--inci", type=float, required=True,
                   help="ukuran diagonal layar dalam inci")
    p.add_argument("--resolusi", required=True,
                   help="resolusi, contoh 2560x1440")
    p.set_defaults(fungsi=cmd_ppi)

    p = sub.add_parser("jarak", help="rekomendasi jarak / ukuran layar")
    p.add_argument("--inci", type=float, help="ukuran layar dalam inci")
    p.add_argument("--jarak", type=float,
                   help="jarak duduk dalam meter")
    p.set_defaults(fungsi=cmd_jarak)

    p = sub.add_parser("ukuran", help="daftar ukuran layar umum")
    p.set_defaults(fungsi=cmd_ukuran)

    args = parser.parse_args(argv)
    if not hasattr(args, "fungsi"):
        return mode_interaktif()
    return args.fungsi(args)


if __name__ == "__main__":
    sys.exit(main())
