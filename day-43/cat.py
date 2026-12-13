#!/usr/bin/env python3
"""Kalkulator Cat Dinding.

Hitung kebutuhan cat untuk mengecat ruangan: luas dinding bersih
(setelah dikurangi pintu dan jendela), volume cat untuk beberapa
lapis, jumlah kaleng yang perlu dibeli, dan perkiraan biayanya.

Hanya memakai Python standar, tanpa library tambahan.

Contoh:
    python3 cat.py
    python3 cat.py hitung --panjang 4 --lebar 3 --tinggi 3
    python3 cat.py hitung --panjang 4 --lebar 3 --tinggi 3 --lapis 2 --pintu 1 --jendela 2
    python3 cat.py plafon --panjang 4 --lebar 3 --lapis 2
    python3 cat.py kaleng 7.5
"""

import argparse
import math
import sys

# Daya sebar umum cat tembok interior: sekitar 10 m2 per liter per lapis.
DAYA_SEBAR_DEFAULT = 10.0
# Ukuran kaleng yang umum dijual di Indonesia (liter).
UKURAN_KALENG = (20.0, 5.0, 2.5, 1.0)
LUAS_PINTU = 0.9 * 2.1      # pintu standar 90 x 210 cm
LUAS_JENDELA = 1.2 * 1.0    # jendela standar 120 x 100 cm


def format_rupiah(nilai):
    return "Rp" + f"{nilai:,.0f}".replace(",", ".")


def luas_dinding(panjang, lebar, tinggi, pintu=0, jendela=0,
                 luas_pintu=LUAS_PINTU, luas_jendela=LUAS_JENDELA):
    """Luas empat dinding dikurangi bukaan pintu dan jendela (m2)."""
    kotor = 2 * (panjang + lebar) * tinggi
    bukaan = pintu * luas_pintu + jendela * luas_jendela
    return max(kotor - bukaan, 0.0), kotor, bukaan


def kebutuhan_liter(luas, lapis, daya_sebar=DAYA_SEBAR_DEFAULT, cadangan=10.0):
    """Volume cat (liter) termasuk cadangan persen untuk tumpahan/sisa."""
    dasar = luas * lapis / daya_sebar
    return dasar * (1 + cadangan / 100.0)


def susun_kaleng(liter, ukuran=UKURAN_KALENG):
    """Pilih kombinasi kaleng dengan total volume terkecil yang cukup.

    Mengembalikan dict {ukuran: jumlah}. Dicoba semua kombinasi wajar
    supaya tidak kebanyakan sisa, misalnya 7,5 liter cukup 5+2,5
    bukan 20 liter.
    """
    if liter <= 0:
        return {}
    terbaik = None
    # Batas jumlah per ukuran: cukup untuk menutup kebutuhan sendirian.
    batas = [math.ceil(liter / u) for u in ukuran]

    def coba(i, sisa, pilihan):
        nonlocal terbaik
        if i == len(ukuran):
            if sisa <= 0:
                total = sum(u * n for u, n in pilihan.items())
                jumlah = sum(pilihan.values())
                kunci = (total, jumlah)
                if terbaik is None or kunci < terbaik[0]:
                    terbaik = (kunci, dict(pilihan))
            return
        u = ukuran[i]
        for n in range(batas[i] + 1):
            if n:
                pilihan[u] = n
            coba(i + 1, sisa - n * u, pilihan)
            pilihan.pop(u, None)
            if sisa - n * u <= 0:
                break

    coba(0, liter, {})
    return terbaik[1] if terbaik else {}


def tampil_hasil(judul, luas, lapis, daya_sebar, cadangan, harga_per_liter=None):
    liter = kebutuhan_liter(luas, lapis, daya_sebar, cadangan)
    print(f"\n{judul}")
    print(f"  Luas yang dicat   : {luas:.2f} m2")
    print(f"  Jumlah lapis      : {lapis}")
    print(f"  Daya sebar        : {daya_sebar:g} m2/liter/lapis")
    print(f"  Cadangan          : {cadangan:g}%")
    print(f"  Kebutuhan cat     : {liter:.2f} liter")
    kaleng = susun_kaleng(liter)
    if kaleng:
        rincian = " + ".join(
            f"{n} x {u:g} liter" for u, n in sorted(kaleng.items(), reverse=True)
        )
        total = sum(u * n for u, n in kaleng.items())
        print(f"  Kaleng disarankan : {rincian} (total {total:g} liter, "
              f"sisa {total - liter:.2f} liter)")
    if harga_per_liter:
        print(f"  Perkiraan biaya   : {format_rupiah(liter * harga_per_liter)} "
              f"(harga {format_rupiah(harga_per_liter)}/liter)")
    return liter


def perintah_hitung(args):
    bersih, kotor, bukaan = luas_dinding(
        args.panjang, args.lebar, args.tinggi, args.pintu, args.jendela)
    print(f"Ruangan {args.panjang:g} x {args.lebar:g} m, tinggi {args.tinggi:g} m")
    print(f"  Luas dinding kotor : {kotor:.2f} m2")
    print(f"  Dikurangi bukaan   : {bukaan:.2f} m2 "
          f"({args.pintu} pintu, {args.jendela} jendela)")
    tampil_hasil("Dinding:", bersih, args.lapis, args.daya_sebar,
                 args.cadangan, args.harga)
    if args.plafon:
        tampil_hasil("Plafon:", args.panjang * args.lebar, args.lapis,
                     args.daya_sebar, args.cadangan, args.harga)


def perintah_plafon(args):
    tampil_hasil(f"Plafon {args.panjang:g} x {args.lebar:g} m:",
                 args.panjang * args.lebar, args.lapis, args.daya_sebar,
                 args.cadangan, args.harga)


def perintah_kaleng(args):
    kaleng = susun_kaleng(args.liter)
    if not kaleng:
        print("Kebutuhan 0 liter, tidak perlu membeli kaleng.")
        return
    rincian = " + ".join(
        f"{n} x {u:g} liter" for u, n in sorted(kaleng.items(), reverse=True))
    total = sum(u * n for u, n in kaleng.items())
    print(f"Untuk {args.liter:g} liter: beli {rincian} "
          f"(total {total:g} liter, sisa {total - args.liter:.2f} liter).")


def tanya_angka(pesan, default=None, minimum=0.0):
    while True:
        teks = input(pesan).strip().replace(",", ".")
        if not teks and default is not None:
            return default
        try:
            nilai = float(teks)
        except ValueError:
            print("  Masukkan angka, contoh: 4 atau 3.5")
            continue
        if nilai < minimum:
            print(f"  Nilai minimal {minimum:g}.")
            continue
        return nilai


def mode_interaktif():
    print("=== Kalkulator Cat Dinding ===")
    print("Kosongkan isian lalu tekan Enter untuk memakai nilai bawaan.\n")
    panjang = tanya_angka("Panjang ruangan (m): ", minimum=0.1)
    lebar = tanya_angka("Lebar ruangan (m): ", minimum=0.1)
    tinggi = tanya_angka("Tinggi dinding (m) [3]: ", default=3.0, minimum=0.1)
    pintu = int(tanya_angka("Jumlah pintu [1]: ", default=1))
    jendela = int(tanya_angka("Jumlah jendela [1]: ", default=1))
    lapis = int(tanya_angka("Jumlah lapis cat [2]: ", default=2, minimum=1))
    daya = tanya_angka(f"Daya sebar cat (m2/liter) [{DAYA_SEBAR_DEFAULT:g}]: ",
                       default=DAYA_SEBAR_DEFAULT, minimum=0.1)
    harga = tanya_angka("Harga cat per liter (Rp, 0 = lewati) [0]: ", default=0)
    bersih, kotor, bukaan = luas_dinding(panjang, lebar, tinggi, pintu, jendela)
    print(f"\nLuas dinding kotor {kotor:.2f} m2, dikurangi bukaan {bukaan:.2f} m2.")
    tampil_hasil("Dinding:", bersih, lapis, daya, 10.0, harga or None)
    jawab = input("\nHitung plafon juga? (y/n) [n]: ").strip().lower()
    if jawab in ("y", "ya"):
        tampil_hasil("Plafon:", panjang * lebar, lapis, daya, 10.0, harga or None)


def buat_parser():
    parser = argparse.ArgumentParser(
        description="Kalkulator kebutuhan cat dinding dan plafon.")
    sub = parser.add_subparsers(dest="perintah")

    umum = argparse.ArgumentParser(add_help=False)
    umum.add_argument("--lapis", type=int, default=2, help="jumlah lapis (bawaan 2)")
    umum.add_argument("--daya-sebar", type=float, default=DAYA_SEBAR_DEFAULT,
                      help="daya sebar m2 per liter per lapis (bawaan 10)")
    umum.add_argument("--cadangan", type=float, default=10.0,
                      help="cadangan persen (bawaan 10)")
    umum.add_argument("--harga", type=float, default=None,
                      help="harga cat per liter dalam rupiah")

    p = sub.add_parser("hitung", parents=[umum], help="hitung cat dinding ruangan")
    p.add_argument("--panjang", type=float, required=True, help="panjang ruangan (m)")
    p.add_argument("--lebar", type=float, required=True, help="lebar ruangan (m)")
    p.add_argument("--tinggi", type=float, default=3.0, help="tinggi dinding (m)")
    p.add_argument("--pintu", type=int, default=1, help="jumlah pintu")
    p.add_argument("--jendela", type=int, default=1, help="jumlah jendela")
    p.add_argument("--plafon", action="store_true", help="sekalian hitung plafon")
    p.set_defaults(fungsi=perintah_hitung)

    p = sub.add_parser("plafon", parents=[umum], help="hitung cat plafon saja")
    p.add_argument("--panjang", type=float, required=True, help="panjang ruangan (m)")
    p.add_argument("--lebar", type=float, required=True, help="lebar ruangan (m)")
    p.set_defaults(fungsi=perintah_plafon)

    p = sub.add_parser("kaleng", help="susun kaleng untuk kebutuhan liter tertentu")
    p.add_argument("liter", type=float, help="kebutuhan cat dalam liter")
    p.set_defaults(fungsi=perintah_kaleng)
    return parser


def main(argv=None):
    parser = buat_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "fungsi", None):
        try:
            mode_interaktif()
        except (EOFError, KeyboardInterrupt):
            print("\nSampai jumpa!")
        return 0
    args.fungsi(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
