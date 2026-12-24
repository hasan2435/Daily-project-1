#!/usr/bin/env python3
"""Kalkulator Kebutuhan Keramik Lantai (Day 54).

Hitung kebutuhan keramik untuk sebuah ruangan: luas lantai, jumlah
keping, jumlah dus, sisa potongan, perkiraan semen dan nat (grout),
serta total biaya. Semua memakai Python standar saja.

Contoh:
    python3 keramik.py
    python3 keramik.py hitung --panjang 4 --lebar 3 --keramik 40x40
    python3 keramik.py hitung --panjang 5 --lebar 4 --keramik 60x60 --isi-dus 4 --harga-dus 180000
    python3 keramik.py banding --panjang 4 --lebar 3
    python3 keramik.py ukuran
"""

import argparse
import math
import sys

# Ukuran keramik umum di Indonesia: (lebar_cm, panjang_cm) -> isi per dus umum.
UKURAN_UMUM = {
    "20x20": 25,
    "25x25": 16,
    "30x30": 11,
    "40x40": 6,
    "50x50": 4,
    "60x60": 4,
    "30x60": 5,
    "60x120": 2,
    "80x80": 3,
}

# Perkiraan kasar kebutuhan bahan per m2 (untuk gambaran awal saja).
SEMEN_PER_M2_KG = 5.0      # semen untuk adukan/perekat, kg per m2
PASIR_PER_M2_M3 = 0.03     # pasir, m3 per m2
NAT_PER_M2_KG = 0.5        # nat/grout, kg per m2


def rupiah(nilai):
    """Format angka jadi Rp1.234.567."""
    return "Rp" + f"{round(nilai):,}".replace(",", ".")


def parse_ukuran(teks):
    """Ubah teks '40x40' (cm) jadi (0.40, 0.40) meter."""
    teks = teks.lower().replace(" ", "").replace(",", ".")
    bagian = teks.split("x")
    if len(bagian) != 2:
        raise ValueError("Format ukuran harus seperti 40x40 (dalam cm).")
    try:
        lebar_cm = float(bagian[0])
        panjang_cm = float(bagian[1])
    except ValueError:
        raise ValueError("Ukuran keramik harus berupa angka, contoh 40x40.")
    if lebar_cm <= 0 or panjang_cm <= 0:
        raise ValueError("Ukuran keramik harus lebih besar dari 0.")
    return lebar_cm / 100.0, panjang_cm / 100.0


def hitung_kebutuhan(panjang, lebar, ukuran, isi_dus=None, cadangan=10.0,
                     harga_dus=0, harga_keping=0, upah_per_m2=0):
    """Hitung kebutuhan keramik untuk ruangan panjang x lebar (meter).

    cadangan: persen tambahan untuk potongan dan cadangan pecah.
    Mengembalikan dict berisi semua hasil hitungan.
    """
    if panjang <= 0 or lebar <= 0:
        raise ValueError("Panjang dan lebar ruangan harus lebih besar dari 0.")
    if cadangan < 0:
        raise ValueError("Cadangan tidak boleh negatif.")

    lebar_k, panjang_k = parse_ukuran(ukuran)
    luas_ruangan = panjang * lebar
    luas_keping = lebar_k * panjang_k

    # Jumlah keping menurut luas, lalu ditambah cadangan.
    keping_pas = luas_ruangan / luas_keping
    keping_butuh = math.ceil(keping_pas * (1 + cadangan / 100.0))

    # Jumlah baris/kolom bila dipasang lurus (untuk gambaran potongan).
    kolom = math.ceil(lebar / lebar_k)
    baris = math.ceil(panjang / panjang_k)
    keping_grid = kolom * baris

    if isi_dus is None:
        isi_dus = UKURAN_UMUM.get(ukuran.lower().replace(" ", ""), 0)
    dus_butuh = math.ceil(keping_butuh / isi_dus) if isi_dus else 0
    keping_dibeli = dus_butuh * isi_dus if isi_dus else keping_butuh
    sisa_keping = keping_dibeli - keping_butuh

    biaya_keramik = 0
    if harga_dus and dus_butuh:
        biaya_keramik = dus_butuh * harga_dus
    elif harga_keping:
        biaya_keramik = keping_dibeli * harga_keping
    biaya_upah = luas_ruangan * upah_per_m2 if upah_per_m2 else 0

    return {
        "panjang": panjang,
        "lebar": lebar,
        "ukuran": ukuran.lower().replace(" ", ""),
        "luas_ruangan": luas_ruangan,
        "luas_keping": luas_keping,
        "keping_pas": keping_pas,
        "cadangan": cadangan,
        "keping_butuh": keping_butuh,
        "kolom": kolom,
        "baris": baris,
        "keping_grid": keping_grid,
        "isi_dus": isi_dus,
        "dus_butuh": dus_butuh,
        "keping_dibeli": keping_dibeli,
        "sisa_keping": sisa_keping,
        "semen_kg": luas_ruangan * SEMEN_PER_M2_KG,
        "pasir_m3": luas_ruangan * PASIR_PER_M2_M3,
        "nat_kg": luas_ruangan * NAT_PER_M2_KG,
        "biaya_keramik": biaya_keramik,
        "biaya_upah": biaya_upah,
        "biaya_total": biaya_keramik + biaya_upah,
    }


def tampilkan_hasil(h):
    print(f"Ruangan        : {h['panjang']:g} m x {h['lebar']:g} m")
    print(f"Luas lantai    : {h['luas_ruangan']:.2f} m2")
    print(f"Ukuran keramik : {h['ukuran']} cm "
          f"({h['luas_keping']:.4f} m2 per keping)")
    print(f"Keping pas     : {h['keping_pas']:.1f} keping")
    print(f"Cadangan       : {h['cadangan']:g}% (potongan + pecah)")
    print(f"Keping dibeli  : minimal {h['keping_butuh']} keping")
    print(f"Pola lurus     : {h['kolom']} kolom x {h['baris']} baris "
          f"= {h['keping_grid']} posisi")
    if h["dus_butuh"]:
        print(f"Isi per dus    : {h['isi_dus']} keping")
        print(f"Dus dibeli     : {h['dus_butuh']} dus "
              f"({h['keping_dibeli']} keping, sisa {h['sisa_keping']} keping)")
    else:
        print("Isi per dus    : tidak diketahui, pakai --isi-dus untuk hitung dus")
    print()
    print("Perkiraan bahan (kasar, untuk gambaran awal):")
    print(f"  Semen        : {h['semen_kg']:.1f} kg "
          f"(sekitar {math.ceil(h['semen_kg'] / 40)} sak 40 kg)")
    print(f"  Pasir        : {h['pasir_m3']:.2f} m3")
    print(f"  Nat (grout)  : {h['nat_kg']:.1f} kg")
    if h["biaya_total"]:
        print()
        if h["biaya_keramik"]:
            print(f"Biaya keramik  : {rupiah(h['biaya_keramik'])}")
        if h["biaya_upah"]:
            print(f"Upah pasang    : {rupiah(h['biaya_upah'])}")
        print(f"Total          : {rupiah(h['biaya_total'])}")


def perintah_hitung(args):
    try:
        hasil = hitung_kebutuhan(
            args.panjang, args.lebar, args.keramik,
            isi_dus=args.isi_dus, cadangan=args.cadangan,
            harga_dus=args.harga_dus, harga_keping=args.harga_keping,
            upah_per_m2=args.upah,
        )
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    tampilkan_hasil(hasil)
    return 0


def perintah_banding(args):
    """Bandingkan semua ukuran umum untuk ruangan yang sama."""
    print(f"Ruangan {args.panjang:g} m x {args.lebar:g} m "
          f"({args.panjang * args.lebar:.2f} m2), cadangan {args.cadangan:g}%")
    print()
    print(f"{'Ukuran':<10} {'Keping':>8} {'Isi/dus':>8} {'Dus':>6} {'Sisa':>6}")
    print("-" * 42)
    for ukuran in UKURAN_UMUM:
        h = hitung_kebutuhan(args.panjang, args.lebar, ukuran,
                             cadangan=args.cadangan)
        print(f"{ukuran:<10} {h['keping_butuh']:>8} {h['isi_dus']:>8} "
              f"{h['dus_butuh']:>6} {h['sisa_keping']:>6}")
    return 0


def perintah_ukuran(args):
    print("Ukuran keramik umum dan isi per dus yang biasa dijual:")
    print()
    for ukuran, isi in UKURAN_UMUM.items():
        lebar_k, panjang_k = parse_ukuran(ukuran)
        luas_dus = lebar_k * panjang_k * isi
        print(f"  {ukuran:<8} isi {isi:>2} keping/dus "
              f"(sekitar {luas_dus:.2f} m2 per dus)")
    print()
    print("Isi per dus bisa beda antar merek; cek kemasan, lalu pakai")
    print("opsi --isi-dus bila berbeda dari daftar ini.")
    return 0


def tanya_angka(pesan, bawaan=None, boleh_nol=False):
    while True:
        teks = input(pesan).strip().replace(",", ".")
        if not teks and bawaan is not None:
            return bawaan
        try:
            nilai = float(teks)
        except ValueError:
            print("  Masukkan angka, contoh 4 atau 3.5")
            continue
        if nilai < 0 or (nilai == 0 and not boleh_nol):
            print("  Angka harus lebih besar dari 0.")
            continue
        return nilai


def mode_interaktif():
    print("=== Kalkulator Kebutuhan Keramik Lantai ===")
    print("1. Hitung kebutuhan satu ukuran")
    print("2. Bandingkan semua ukuran umum")
    print("3. Lihat daftar ukuran umum")
    print("0. Keluar")
    pilihan = input("Pilih menu: ").strip()

    if pilihan == "0":
        return 0
    if pilihan == "3":
        print()
        return perintah_ukuran(None)
    if pilihan not in ("1", "2"):
        print("Pilihan tidak dikenal.")
        return 1

    panjang = tanya_angka("Panjang ruangan (meter): ")
    lebar = tanya_angka("Lebar ruangan (meter): ")
    cadangan = tanya_angka("Cadangan potongan/pecah % [10]: ", bawaan=10.0)
    print()

    if pilihan == "2":
        args = argparse.Namespace(panjang=panjang, lebar=lebar,
                                  cadangan=cadangan)
        return perintah_banding(args)

    ukuran = input("Ukuran keramik cm, contoh 40x40 [40x40]: ").strip() or "40x40"
    harga_dus = tanya_angka("Harga per dus (Rp, 0 bila tidak tahu) [0]: ",
                            bawaan=0.0, boleh_nol=True)
    try:
        hasil = hitung_kebutuhan(panjang, lebar, ukuran,
                                 cadangan=cadangan, harga_dus=harga_dus)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    tampilkan_hasil(hasil)
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Kalkulator kebutuhan keramik lantai.")
    sub = parser.add_subparsers(dest="perintah")

    p_hitung = sub.add_parser("hitung", help="Hitung kebutuhan satu ukuran")
    p_hitung.add_argument("--panjang", type=float, required=True,
                          help="Panjang ruangan (meter)")
    p_hitung.add_argument("--lebar", type=float, required=True,
                          help="Lebar ruangan (meter)")
    p_hitung.add_argument("--keramik", default="40x40",
                          help="Ukuran keramik cm, contoh 40x40 (bawaan 40x40)")
    p_hitung.add_argument("--isi-dus", type=int, default=None,
                          help="Isi keping per dus (bawaan: daftar umum)")
    p_hitung.add_argument("--cadangan", type=float, default=10.0,
                          help="Cadangan potongan/pecah dalam persen (bawaan 10)")
    p_hitung.add_argument("--harga-dus", type=float, default=0,
                          help="Harga satu dus (Rp)")
    p_hitung.add_argument("--harga-keping", type=float, default=0,
                          help="Harga satu keping (Rp), bila beli eceran")
    p_hitung.add_argument("--upah", type=float, default=0,
                          help="Upah pasang per m2 (Rp)")
    p_hitung.set_defaults(fungsi=perintah_hitung)

    p_banding = sub.add_parser("banding",
                               help="Bandingkan semua ukuran umum")
    p_banding.add_argument("--panjang", type=float, required=True)
    p_banding.add_argument("--lebar", type=float, required=True)
    p_banding.add_argument("--cadangan", type=float, default=10.0)
    p_banding.set_defaults(fungsi=perintah_banding)

    p_ukuran = sub.add_parser("ukuran", help="Daftar ukuran keramik umum")
    p_ukuran.set_defaults(fungsi=perintah_ukuran)

    args = parser.parse_args(argv)
    if not hasattr(args, "fungsi"):
        return mode_interaktif()
    return args.fungsi(args)


if __name__ == "__main__":
    sys.exit(main())
