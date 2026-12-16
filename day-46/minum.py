#!/usr/bin/env python3
"""Kalkulator Kebutuhan Air Minum Harian.

Hitung perkiraan kebutuhan cairan harian dari berat badan, tingkat
aktivitas, durasi olahraga, dan iklim, lalu buat jadwal minum per
gelas dari jam bangun sampai jam tidur.

Hanya memakai Python standar, tanpa library tambahan.

Catatan: hasil program ini perkiraan umum untuk orang dewasa sehat,
bukan saran medis. Kebutuhan tiap orang bisa berbeda; bila punya
kondisi kesehatan tertentu, ikuti anjuran tenaga kesehatan.
"""

import argparse
import math
import sys

ML_PER_KG = 35          # patokan dasar ml per kg berat badan
ML_PER_JAM_OLAHRAGA = 600
ML_IKLIM_PANAS = 500
ML_HAMIL = 300
ML_MENYUSUI = 700
ML_PER_GELAS = 250

AKTIVITAS = {
    "ringan": 0,
    "sedang": 350,
    "berat": 700,
}

IKLIM = {
    "sejuk": 0,
    "normal": 0,
    "panas": ML_IKLIM_PANAS,
}


def parse_angka(teks):
    """Ubah teks angka (titik atau koma desimal) menjadi float."""
    return float(str(teks).strip().replace(",", "."))


def hitung_kebutuhan(berat, aktivitas="ringan", olahraga_menit=0,
                     iklim="normal", hamil=False, menyusui=False):
    """Kembalikan dict rincian kebutuhan cairan dalam ml."""
    if berat <= 0:
        raise ValueError("Berat badan harus lebih dari 0 kg.")
    if aktivitas not in AKTIVITAS:
        raise ValueError("Aktivitas harus salah satu dari: "
                         + ", ".join(AKTIVITAS))
    if iklim not in IKLIM:
        raise ValueError("Iklim harus salah satu dari: "
                         + ", ".join(IKLIM))
    if olahraga_menit < 0:
        raise ValueError("Durasi olahraga tidak boleh negatif.")

    dasar = berat * ML_PER_KG
    tambahan_aktivitas = AKTIVITAS[aktivitas]
    tambahan_olahraga = olahraga_menit / 60 * ML_PER_JAM_OLAHRAGA
    tambahan_iklim = IKLIM[iklim]
    tambahan_hamil = ML_HAMIL if hamil else 0
    tambahan_menyusui = ML_MENYUSUI if menyusui else 0
    total = (dasar + tambahan_aktivitas + tambahan_olahraga
             + tambahan_iklim + tambahan_hamil + tambahan_menyusui)
    return {
        "dasar": dasar,
        "aktivitas": tambahan_aktivitas,
        "olahraga": tambahan_olahraga,
        "iklim": tambahan_iklim,
        "hamil": tambahan_hamil,
        "menyusui": tambahan_menyusui,
        "total": total,
        "gelas": total / ML_PER_GELAS,
    }


def format_ml(ml):
    return f"{ml:,.0f} ml".replace(",", ".")


def tampilkan_hasil(berat, aktivitas, olahraga_menit, iklim,
                   hamil, menyusui):
    r = hitung_kebutuhan(berat, aktivitas, olahraga_menit, iklim,
                         hamil, menyusui)
    print(f"Berat badan      : {berat:g} kg")
    print(f"Kebutuhan dasar  : {format_ml(r['dasar'])} "
          f"({ML_PER_KG} ml x {berat:g} kg)")
    if r["aktivitas"]:
        print(f"Aktivitas {aktivitas:<7}: +{format_ml(r['aktivitas'])}")
    if r["olahraga"]:
        print(f"Olahraga {olahraga_menit:g} menit : "
              f"+{format_ml(r['olahraga'])}")
    if r["iklim"]:
        print(f"Iklim {iklim:<10}: +{format_ml(r['iklim'])}")
    if r["hamil"]:
        print(f"Hamil            : +{format_ml(r['hamil'])}")
    if r["menyusui"]:
        print(f"Menyusui         : +{format_ml(r['menyusui'])}")
    print("-" * 42)
    liter = f"{r['total'] / 1000:.2f}".replace(".", ",")
    print(f"Total per hari   : {format_ml(r['total'])} "
          f"({liter} liter)")
    print(f"Setara gelas     : {r['gelas']:.1f} gelas "
          f"(@{ML_PER_GELAS} ml), dibulatkan "
          f"{math.ceil(r['gelas'])} gelas")
    print("Sebagian cairan juga datang dari makanan dan minuman lain,")
    print("jadi air putihnya tidak harus persis sejumlah itu.")
    return r


def parse_jam(teks):
    """Ubah 'JJ:MM' menjadi menit sejak tengah malam."""
    bagian = str(teks).strip().split(":")
    if len(bagian) != 2:
        raise ValueError(f"Format jam harus JJ:MM, bukan '{teks}'.")
    jam, menit = int(bagian[0]), int(bagian[1])
    if not (0 <= jam <= 23 and 0 <= menit <= 59):
        raise ValueError(f"Jam tidak valid: '{teks}'.")
    return jam * 60 + menit


def format_jam(total_menit):
    total_menit = int(round(total_menit)) % (24 * 60)
    return f"{total_menit // 60:02d}:{total_menit % 60:02d}"


def buat_jadwal(total_ml, bangun="06:00", tidur="22:00",
                ml_per_gelas=ML_PER_GELAS):
    """Bagi total cairan menjadi jadwal gelas yang merata."""
    if total_ml <= 0:
        raise ValueError("Total cairan harus lebih dari 0 ml.")
    if ml_per_gelas <= 0:
        raise ValueError("Isi gelas harus lebih dari 0 ml.")
    mulai = parse_jam(bangun)
    selesai = parse_jam(tidur)
    if selesai <= mulai:
        selesai += 24 * 60
    jumlah = max(1, math.ceil(total_ml / ml_per_gelas))
    if jumlah == 1:
        return [(format_jam(mulai), total_ml)]
    langkah = (selesai - mulai) / (jumlah - 1)
    jadwal = []
    sisa = total_ml
    for i in range(jumlah):
        isi = min(ml_per_gelas, sisa)
        jadwal.append((format_jam(mulai + i * langkah), isi))
        sisa -= isi
    return jadwal


def tampilkan_jadwal(total_ml, bangun, tidur, ml_per_gelas):
    jadwal = buat_jadwal(total_ml, bangun, tidur, ml_per_gelas)
    print(f"Jadwal minum {format_ml(total_ml)} "
          f"({len(jadwal)} gelas, {bangun} - {tidur}):")
    kumulatif = 0
    for nomor, (jam, isi) in enumerate(jadwal, 1):
        kumulatif += isi
        print(f"  {nomor:>2}. {jam}  minum {format_ml(isi):>9}"
              f"   (total {format_ml(kumulatif)})")


def tampilkan_tabel(aktivitas="ringan", iklim="normal"):
    print(f"Tabel kebutuhan dasar (aktivitas {aktivitas}, "
          f"iklim {iklim}):")
    print(f"{'Berat (kg)':>10}  {'Total/hari':>12}  {'Gelas':>6}")
    for berat in range(40, 101, 5):
        r = hitung_kebutuhan(berat, aktivitas, 0, iklim)
        print(f"{berat:>10}  {format_ml(r['total']):>12}  "
              f"{r['gelas']:>6.1f}")


def tanya_angka(pesan, bawaan=None):
    while True:
        teks = input(pesan).strip()
        if not teks and bawaan is not None:
            return bawaan
        try:
            return parse_angka(teks)
        except ValueError:
            print("  Masukkan angka, contoh: 70 atau 70,5")


def tanya_pilihan(pesan, pilihan, bawaan):
    while True:
        teks = input(pesan).strip().lower()
        if not teks:
            return bawaan
        if teks in pilihan:
            return teks
        print("  Pilihan: " + ", ".join(pilihan))


def tanya_ya(pesan):
    return input(pesan).strip().lower() in ("y", "ya", "yes")


def mode_interaktif():
    print("=== Kalkulator Kebutuhan Air Minum Harian ===")
    while True:
        print("\n1. Hitung kebutuhan air minum")
        print("2. Buat jadwal minum per gelas")
        print("3. Tabel kebutuhan menurut berat badan")
        print("0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        try:
            if pilihan == "1":
                berat = tanya_angka("Berat badan (kg): ")
                aktivitas = tanya_pilihan(
                    "Aktivitas [ringan/sedang/berat] (ringan): ",
                    AKTIVITAS, "ringan")
                olahraga = tanya_angka(
                    "Olahraga hari ini (menit, 0): ", 0)
                iklim = tanya_pilihan(
                    "Iklim [sejuk/normal/panas] (normal): ",
                    IKLIM, "normal")
                hamil = tanya_ya("Sedang hamil? [y/N]: ")
                menyusui = False
                if not hamil:
                    menyusui = tanya_ya("Sedang menyusui? [y/N]: ")
                print()
                hasil = tampilkan_hasil(berat, aktivitas, olahraga,
                                        iklim, hamil, menyusui)
                if tanya_ya("\nBuatkan jadwal minumnya? [y/N]: "):
                    bangun = input("Jam bangun (06:00): ").strip() \
                        or "06:00"
                    tidur = input("Jam tidur (22:00): ").strip() \
                        or "22:00"
                    print()
                    tampilkan_jadwal(hasil["total"], bangun, tidur,
                                     ML_PER_GELAS)
            elif pilihan == "2":
                total = tanya_angka("Total cairan per hari (ml): ")
                bangun = input("Jam bangun (06:00): ").strip() \
                    or "06:00"
                tidur = input("Jam tidur (22:00): ").strip() or "22:00"
                gelas = tanya_angka(
                    f"Isi satu gelas (ml, {ML_PER_GELAS}): ",
                    ML_PER_GELAS)
                print()
                tampilkan_jadwal(total, bangun, tidur, gelas)
            elif pilihan == "3":
                aktivitas = tanya_pilihan(
                    "Aktivitas [ringan/sedang/berat] (ringan): ",
                    AKTIVITAS, "ringan")
                iklim = tanya_pilihan(
                    "Iklim [sejuk/normal/panas] (normal): ",
                    IKLIM, "normal")
                print()
                tampilkan_tabel(aktivitas, iklim)
            elif pilihan == "0":
                print("Sampai jumpa, jangan lupa minum!")
                return
            else:
                print("Menu tidak dikenal, pilih 0-3.")
        except (ValueError, EOFError, KeyboardInterrupt) as galat:
            if isinstance(galat, (EOFError, KeyboardInterrupt)):
                print("\nSampai jumpa, jangan lupa minum!")
                return
            print(f"  {galat}")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Kalkulator kebutuhan air minum harian.")
    sub = parser.add_subparsers(dest="perintah")

    p_hitung = sub.add_parser(
        "hitung", help="hitung kebutuhan cairan harian")
    p_hitung.add_argument("--berat", type=parse_angka, required=True,
                          help="berat badan dalam kg")
    p_hitung.add_argument("--aktivitas", choices=list(AKTIVITAS),
                          default="ringan")
    p_hitung.add_argument("--olahraga", type=parse_angka, default=0,
                          help="durasi olahraga hari ini (menit)")
    p_hitung.add_argument("--iklim", choices=list(IKLIM),
                          default="normal")
    p_hitung.add_argument("--hamil", action="store_true")
    p_hitung.add_argument("--menyusui", action="store_true")
    p_hitung.add_argument("--jadwal", action="store_true",
                          help="sekalian tampilkan jadwal minum")
    p_hitung.add_argument("--bangun", default="06:00")
    p_hitung.add_argument("--tidur", default="22:00")

    p_jadwal = sub.add_parser(
        "jadwal", help="buat jadwal minum per gelas")
    p_jadwal.add_argument("--total", type=parse_angka, required=True,
                          help="total cairan per hari (ml)")
    p_jadwal.add_argument("--bangun", default="06:00")
    p_jadwal.add_argument("--tidur", default="22:00")
    p_jadwal.add_argument("--gelas", type=parse_angka,
                          default=ML_PER_GELAS,
                          help="isi satu gelas (ml)")

    p_tabel = sub.add_parser(
        "tabel", help="tabel kebutuhan menurut berat badan")
    p_tabel.add_argument("--aktivitas", choices=list(AKTIVITAS),
                         default="ringan")
    p_tabel.add_argument("--iklim", choices=list(IKLIM),
                         default="normal")

    args = parser.parse_args(argv)
    try:
        if args.perintah == "hitung":
            hasil = tampilkan_hasil(args.berat, args.aktivitas,
                                    args.olahraga, args.iklim,
                                    args.hamil, args.menyusui)
            if args.jadwal:
                print()
                tampilkan_jadwal(hasil["total"], args.bangun,
                                 args.tidur, ML_PER_GELAS)
        elif args.perintah == "jadwal":
            tampilkan_jadwal(args.total, args.bangun, args.tidur,
                             args.gelas)
        elif args.perintah == "tabel":
            tampilkan_tabel(args.aktivitas, args.iklim)
        else:
            mode_interaktif()
    except ValueError as galat:
        print(f"Galat: {galat}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
