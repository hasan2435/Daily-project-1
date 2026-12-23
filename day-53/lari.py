#!/usr/bin/env python3
"""Kalkulator Lari di terminal.

Hitung pace dari jarak dan waktu, perkirakan waktu tempuh atau jarak
dari pace, buat tabel split per kilometer, prediksi waktu lomba jarak
lain dengan rumus Riegel, dan perkirakan kalori yang terbakar.

Hanya memakai pustaka standar Python.

Contoh:
    python3 lari.py
    python3 lari.py pace --jarak 10 --waktu 55:00
    python3 lari.py waktu --jarak 21.1 --pace 5:30
    python3 lari.py jarak --waktu 60:00 --pace 6:00
    python3 lari.py split --jarak 10 --pace 5:30
    python3 lari.py prediksi --jarak 10 --waktu 55:00
    python3 lari.py kalori --berat 65 --jarak 10
"""

import argparse
import sys

LOMBA = [
    ("5K", 5.0),
    ("10K", 10.0),
    ("Half Marathon", 21.0975),
    ("Marathon", 42.195),
]


def parse_waktu(teks):
    """Ubah 'MM:SS' atau 'JJ:MM:SS' menjadi detik (float)."""
    bagian = teks.strip().split(":")
    if len(bagian) not in (2, 3):
        raise ValueError("format waktu harus MM:SS atau JJ:MM:SS, misal 55:00")
    try:
        angka = [float(b) for b in bagian]
    except ValueError:
        raise ValueError(f"waktu tidak valid: {teks!r}")
    if any(a < 0 for a in angka):
        raise ValueError("waktu tidak boleh negatif")
    if len(angka) == 2:
        menit, detik = angka
        if detik >= 60:
            raise ValueError("detik harus di bawah 60")
        total = menit * 60 + detik
    else:
        jam, menit, detik = angka
        if menit >= 60 or detik >= 60:
            raise ValueError("menit dan detik harus di bawah 60")
        total = jam * 3600 + menit * 60 + detik
    if total <= 0:
        raise ValueError("waktu harus lebih dari nol")
    return total


def format_waktu(detik):
    """Ubah detik menjadi 'MM:SS' atau 'JJ:MM:SS' bila >= 1 jam."""
    detik = int(round(detik))
    jam, sisa = divmod(detik, 3600)
    menit, det = divmod(sisa, 60)
    if jam:
        return f"{jam}:{menit:02d}:{det:02d}"
    return f"{menit}:{det:02d}"


def format_pace(detik_per_km):
    return f"{format_waktu(detik_per_km)}/km"


def kecepatan_kmj(detik_per_km):
    return 3600.0 / detik_per_km


def cmd_pace(args):
    waktu = parse_waktu(args.waktu)
    pace = waktu / args.jarak
    print(f"Jarak      : {args.jarak:g} km")
    print(f"Waktu      : {format_waktu(waktu)}")
    print(f"Pace       : {format_pace(pace)}")
    print(f"Kecepatan  : {kecepatan_kmj(pace):.2f} km/jam")
    return 0


def cmd_waktu(args):
    pace = parse_waktu(args.pace)
    waktu = pace * args.jarak
    print(f"Jarak      : {args.jarak:g} km")
    print(f"Pace       : {format_pace(pace)}")
    print(f"Waktu      : {format_waktu(waktu)}")
    return 0


def cmd_jarak(args):
    waktu = parse_waktu(args.waktu)
    pace = parse_waktu(args.pace)
    jarak = waktu / pace
    print(f"Waktu      : {format_waktu(waktu)}")
    print(f"Pace       : {format_pace(pace)}")
    print(f"Jarak      : {jarak:.2f} km")
    return 0


def cmd_split(args):
    pace = parse_waktu(args.pace)
    print(f"Split untuk {args.jarak:g} km pada pace {format_pace(pace)}")
    print(f"{'Km':>6}  {'Split':>8}  {'Kumulatif':>10}")
    penuh = int(args.jarak)
    for km in range(1, penuh + 1):
        print(f"{km:>6}  {format_waktu(pace):>8}  {format_waktu(pace * km):>10}")
    sisa = args.jarak - penuh
    if sisa > 0:
        print(f"{args.jarak:>6g}  {format_waktu(pace * sisa):>8}  "
              f"{format_waktu(pace * args.jarak):>10}")
    print(f"Total waktu: {format_waktu(pace * args.jarak)}")
    return 0


def prediksi_riegel(jarak_asal, waktu_asal, jarak_target):
    """Rumus Riegel: T2 = T1 x (D2/D1)^1,06."""
    return waktu_asal * (jarak_target / jarak_asal) ** 1.06


def cmd_prediksi(args):
    waktu = parse_waktu(args.waktu)
    print(f"Hasil acuan: {args.jarak:g} km dalam {format_waktu(waktu)} "
          f"({format_pace(waktu / args.jarak)})")
    print(f"{'Lomba':<16}{'Jarak':>9}  {'Prediksi':>9}  {'Pace':>9}")
    for nama, jarak in LOMBA:
        pred = prediksi_riegel(args.jarak, waktu, jarak)
        print(f"{nama:<16}{jarak:>8g}k  {format_waktu(pred):>9}  "
              f"{format_pace(pred / jarak):>9}")
    if args.target:
        pred = prediksi_riegel(args.jarak, waktu, args.target)
        print(f"Target {args.target:g} km: {format_waktu(pred)} "
              f"({format_pace(pred / args.target)})")
    print("Catatan: prediksi Riegel mengasumsikan latihan yang cukup "
          "untuk jarak target.")
    return 0


def cmd_kalori(args):
    # Perkiraan kasar: sekitar 1 kkal per kg berat badan per km.
    kalori = args.berat * args.jarak * 1.0
    print(f"Berat badan: {args.berat:g} kg")
    print(f"Jarak      : {args.jarak:g} km")
    print(f"Kalori     : sekitar {kalori:.0f} kkal")
    if args.waktu:
        waktu = parse_waktu(args.waktu)
        print(f"Pace       : {format_pace(waktu / args.jarak)}")
        print(f"Laju bakar : sekitar {kalori / (waktu / 60):.1f} kkal/menit")
    print("Catatan: perkiraan kasar 1 kkal/kg/km; hasil sebenarnya "
          "tergantung kecepatan, tanjakan, dan kondisi tubuh.")
    return 0


def tanya_float(pesan):
    while True:
        teks = input(pesan).strip().replace(",", ".")
        try:
            nilai = float(teks)
        except ValueError:
            print("  Masukkan angka, misal 10 atau 21.1")
            continue
        if nilai <= 0:
            print("  Angka harus lebih dari nol.")
            continue
        return nilai


def tanya_waktu(pesan):
    while True:
        teks = input(pesan).strip()
        try:
            return parse_waktu(teks)
        except ValueError as e:
            print(f"  {e}")


def mode_interaktif():
    print("=== Kalkulator Lari ===")
    while True:
        print()
        print("1. Hitung pace dari jarak + waktu")
        print("2. Hitung waktu dari jarak + pace")
        print("3. Hitung jarak dari waktu + pace")
        print("4. Tabel split per km")
        print("5. Prediksi waktu lomba (Riegel)")
        print("6. Perkiraan kalori terbakar")
        print("0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        try:
            if pilihan == "0":
                print("Sampai jumpa, selamat berlari!")
                return 0
            elif pilihan == "1":
                jarak = tanya_float("Jarak (km): ")
                waktu = tanya_waktu("Waktu (MM:SS): ")
                pace = waktu / jarak
                print(f"Pace {format_pace(pace)} "
                      f"({kecepatan_kmj(pace):.2f} km/jam)")
            elif pilihan == "2":
                jarak = tanya_float("Jarak (km): ")
                pace = tanya_waktu("Pace per km (MM:SS): ")
                print(f"Waktu tempuh {format_waktu(pace * jarak)}")
            elif pilihan == "3":
                waktu = tanya_waktu("Waktu (MM:SS): ")
                pace = tanya_waktu("Pace per km (MM:SS): ")
                print(f"Jarak {waktu / pace:.2f} km")
            elif pilihan == "4":
                jarak = tanya_float("Jarak (km): ")
                pace = tanya_waktu("Pace per km (MM:SS): ")
                args = argparse.Namespace(jarak=jarak, pace=format_waktu(pace))
                cmd_split(args)
            elif pilihan == "5":
                jarak = tanya_float("Jarak lomba acuan (km): ")
                waktu = tanya_waktu("Waktu lomba acuan (MM:SS): ")
                args = argparse.Namespace(jarak=jarak,
                                          waktu=format_waktu(waktu),
                                          target=None)
                cmd_prediksi(args)
            elif pilihan == "6":
                berat = tanya_float("Berat badan (kg): ")
                jarak = tanya_float("Jarak (km): ")
                args = argparse.Namespace(berat=berat, jarak=jarak, waktu=None)
                cmd_kalori(args)
            else:
                print("  Menu tidak dikenal, pilih 0-6.")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Kalkulator lari: pace, waktu, jarak, split, "
                    "prediksi lomba, dan kalori.")
    sub = parser.add_subparsers(dest="perintah")

    p = sub.add_parser("pace", help="hitung pace dari jarak dan waktu")
    p.add_argument("--jarak", type=float, required=True, help="jarak (km)")
    p.add_argument("--waktu", required=True, help="waktu MM:SS atau JJ:MM:SS")
    p.set_defaults(func=cmd_pace)

    p = sub.add_parser("waktu", help="hitung waktu dari jarak dan pace")
    p.add_argument("--jarak", type=float, required=True, help="jarak (km)")
    p.add_argument("--pace", required=True, help="pace per km, MM:SS")
    p.set_defaults(func=cmd_waktu)

    p = sub.add_parser("jarak", help="hitung jarak dari waktu dan pace")
    p.add_argument("--waktu", required=True, help="waktu MM:SS atau JJ:MM:SS")
    p.add_argument("--pace", required=True, help="pace per km, MM:SS")
    p.set_defaults(func=cmd_jarak)

    p = sub.add_parser("split", help="tabel split per km")
    p.add_argument("--jarak", type=float, required=True, help="jarak (km)")
    p.add_argument("--pace", required=True, help="pace per km, MM:SS")
    p.set_defaults(func=cmd_split)

    p = sub.add_parser("prediksi", help="prediksi waktu lomba (Riegel)")
    p.add_argument("--jarak", type=float, required=True,
                   help="jarak lomba acuan (km)")
    p.add_argument("--waktu", required=True,
                   help="waktu lomba acuan, MM:SS atau JJ:MM:SS")
    p.add_argument("--target", type=float, default=None,
                   help="jarak target tambahan (km)")
    p.set_defaults(func=cmd_prediksi)

    p = sub.add_parser("kalori", help="perkiraan kalori terbakar")
    p.add_argument("--berat", type=float, required=True,
                   help="berat badan (kg)")
    p.add_argument("--jarak", type=float, required=True, help="jarak (km)")
    p.add_argument("--waktu", default=None,
                   help="waktu tempuh MM:SS (opsional)")
    p.set_defaults(func=cmd_kalori)

    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        return mode_interaktif()
    for nama in ("jarak", "berat", "target"):
        nilai = getattr(args, nama, None)
        if nilai is not None and nilai <= 0:
            parser.error(f"--{nama} harus lebih dari nol")
    try:
        return args.func(args)
    except ValueError as e:
        print(f"Galat: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
