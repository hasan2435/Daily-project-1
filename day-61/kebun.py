#!/usr/bin/env python3
"""Kalkulator Benih, Jarak Tanam & Pupuk.

Hitung jumlah tanaman dari ukuran lahan dan jarak tanam, kebutuhan
benih beserta cadangannya, kebutuhan pupuk, dan perkiraan hasil
panen. Hanya memakai Python standar.

Contoh:
    python3 kebun.py
    python3 kebun.py tanaman --panjang 10 --lebar 5 --jarak-baris 60 --jarak-tanam 50
    python3 kebun.py tanaman --panjang 10 --lebar 5 --jenis cabai
    python3 kebun.py pupuk --tanaman 160 --dosis 10 --kali 3 --harga-per-kg 12000
    python3 kebun.py panen --tanaman 160 --hasil 0.8 --harga-per-kg 25000 --biaya 500000
    python3 kebun.py jenis
"""

import argparse
import math
import sys

# Jarak tanam umum (cm): (jarak antarbaris, jarak antartanaman).
# Angka perkiraan untuk perencanaan, sesuaikan dengan varietas dan
# anjuran pada kemasan benih.
JENIS = {
    "cabai": (60, 50),
    "tomat": (70, 50),
    "terong": (70, 60),
    "jagung": (75, 25),
    "kangkung": (20, 10),
    "bayam": (20, 15),
    "sawi": (30, 25),
    "timun": (100, 50),
    "buncis": (60, 30),
    "kacang-panjang": (75, 40),
}


def format_angka(nilai, desimal=0):
    """Format angka gaya Indonesia: 1.234,56."""
    teks = f"{nilai:,.{desimal}f}"
    return teks.replace(",", "X").replace(".", ",").replace("X", ".")


def format_rupiah(nilai):
    return "Rp" + format_angka(round(nilai))


def hitung_tanaman(panjang_m, lebar_m, jarak_baris_cm, jarak_tanam_cm,
                   benih_per_lubang=1, cadangan_persen=10,
                   gram_per_1000_benih=None):
    """Jumlah tanaman, lubang tanam, dan kebutuhan benih."""
    if panjang_m <= 0 or lebar_m <= 0:
        raise ValueError("panjang dan lebar lahan harus lebih dari 0")
    if jarak_baris_cm <= 0 or jarak_tanam_cm <= 0:
        raise ValueError("jarak tanam harus lebih dari 0")
    if benih_per_lubang < 1:
        raise ValueError("benih per lubang minimal 1")
    if cadangan_persen < 0:
        raise ValueError("cadangan tidak boleh negatif")

    baris = int(panjang_m * 100 // jarak_baris_cm)
    per_baris = int(lebar_m * 100 // jarak_tanam_cm)
    lubang = baris * per_baris
    benih = lubang * benih_per_lubang
    benih_total = math.ceil(benih * (1 + cadangan_persen / 100))
    hasil = {
        "luas_m2": panjang_m * lebar_m,
        "baris": baris,
        "per_baris": per_baris,
        "lubang": lubang,
        "benih": benih,
        "benih_cadangan": benih_total - benih,
        "benih_total": benih_total,
        "kepadatan_per_m2": lubang / (panjang_m * lebar_m) if lubang else 0,
    }
    if gram_per_1000_benih:
        if gram_per_1000_benih <= 0:
            raise ValueError("gram per 1000 benih harus lebih dari 0")
        hasil["berat_benih_gram"] = benih_total / 1000 * gram_per_1000_benih
    return hasil


def hitung_pupuk(tanaman, dosis_gram, kali=1, harga_per_kg=None,
                 kemasan_kg=None):
    """Total pupuk dari dosis per tanaman per aplikasi."""
    if tanaman < 1:
        raise ValueError("jumlah tanaman minimal 1")
    if dosis_gram <= 0:
        raise ValueError("dosis harus lebih dari 0")
    if kali < 1:
        raise ValueError("jumlah aplikasi minimal 1")
    total_gram = tanaman * dosis_gram * kali
    hasil = {
        "per_aplikasi_kg": tanaman * dosis_gram / 1000,
        "total_kg": total_gram / 1000,
        "kali": kali,
    }
    if harga_per_kg is not None:
        if harga_per_kg < 0:
            raise ValueError("harga tidak boleh negatif")
        hasil["biaya"] = hasil["total_kg"] * harga_per_kg
    if kemasan_kg:
        if kemasan_kg <= 0:
            raise ValueError("ukuran kemasan harus lebih dari 0")
        hasil["kemasan"] = math.ceil(hasil["total_kg"] / kemasan_kg)
        hasil["sisa_kg"] = hasil["kemasan"] * kemasan_kg - hasil["total_kg"]
    return hasil


def hitung_panen(tanaman, hasil_per_tanaman_kg, harga_per_kg=None,
                 biaya=0):
    """Perkiraan total panen, pendapatan kotor, dan selisih biaya."""
    if tanaman < 1:
        raise ValueError("jumlah tanaman minimal 1")
    if hasil_per_tanaman_kg <= 0:
        raise ValueError("hasil per tanaman harus lebih dari 0")
    if biaya < 0:
        raise ValueError("biaya tidak boleh negatif")
    total_kg = tanaman * hasil_per_tanaman_kg
    hasil = {"total_kg": total_kg, "biaya": biaya}
    if harga_per_kg is not None:
        if harga_per_kg < 0:
            raise ValueError("harga tidak boleh negatif")
        hasil["pendapatan"] = total_kg * harga_per_kg
        hasil["selisih"] = hasil["pendapatan"] - biaya
        if total_kg > 0:
            hasil["harga_impas"] = biaya / total_kg
    return hasil


def cetak_tanaman(args):
    jarak_baris = args.jarak_baris
    jarak_tanam = args.jarak_tanam
    if args.jenis:
        if args.jenis not in JENIS:
            pilihan = ", ".join(sorted(JENIS))
            raise ValueError(f"jenis tidak dikenal. Pilihan: {pilihan}")
        bawaan_baris, bawaan_tanam = JENIS[args.jenis]
        jarak_baris = jarak_baris or bawaan_baris
        jarak_tanam = jarak_tanam or bawaan_tanam
    if not jarak_baris or not jarak_tanam:
        raise ValueError(
            "isi --jarak-baris dan --jarak-tanam, atau pilih --jenis")
    h = hitung_tanaman(args.panjang, args.lebar, jarak_baris, jarak_tanam,
                       args.benih_per_lubang, args.cadangan,
                       args.gram_per_1000)
    print(f"Lahan            : {format_angka(args.panjang, 2)} x "
          f"{format_angka(args.lebar, 2)} m "
          f"({format_angka(h['luas_m2'], 2)} m2)")
    if args.jenis:
        print(f"Jenis            : {args.jenis}")
    print(f"Jarak tanam      : {format_angka(jarak_baris)} x "
          f"{format_angka(jarak_tanam)} cm")
    print(f"Baris            : {format_angka(h['baris'])} baris x "
          f"{format_angka(h['per_baris'])} tanaman")
    print(f"Jumlah tanaman   : {format_angka(h['lubang'])} lubang "
          f"({format_angka(h['kepadatan_per_m2'], 2)} per m2)")
    print(f"Benih dibutuhkan : {format_angka(h['benih'])} biji "
          f"+ cadangan {format_angka(h['benih_cadangan'])} biji "
          f"({format_angka(args.cadangan)}%)")
    print(f"Total benih      : {format_angka(h['benih_total'])} biji")
    if "berat_benih_gram" in h:
        print(f"Berat benih      : "
              f"{format_angka(h['berat_benih_gram'], 2)} gram")


def cetak_pupuk(args):
    h = hitung_pupuk(args.tanaman, args.dosis, args.kali,
                     args.harga_per_kg, args.kemasan)
    print(f"Tanaman          : {format_angka(args.tanaman)}")
    print(f"Dosis            : {format_angka(args.dosis, 2)} gram/tanaman, "
          f"{format_angka(h['kali'])} kali aplikasi")
    print(f"Per aplikasi     : {format_angka(h['per_aplikasi_kg'], 2)} kg")
    print(f"Total pupuk      : {format_angka(h['total_kg'], 2)} kg")
    if "kemasan" in h:
        print(f"Kemasan dibeli   : {format_angka(h['kemasan'])} x "
              f"{format_angka(args.kemasan, 2)} kg "
              f"(sisa {format_angka(h['sisa_kg'], 2)} kg)")
    if "biaya" in h:
        print(f"Perkiraan biaya  : {format_rupiah(h['biaya'])}")


def cetak_panen(args):
    h = hitung_panen(args.tanaman, args.hasil, args.harga_per_kg,
                     args.biaya)
    print(f"Tanaman          : {format_angka(args.tanaman)}")
    print(f"Hasil per tanaman: {format_angka(args.hasil, 2)} kg")
    print(f"Total panen      : {format_angka(h['total_kg'], 2)} kg")
    if "pendapatan" in h:
        print(f"Pendapatan kotor : {format_rupiah(h['pendapatan'])}")
        print(f"Biaya            : {format_rupiah(h['biaya'])}")
        tanda = "laba" if h["selisih"] >= 0 else "rugi"
        print(f"Selisih ({tanda})    : {format_rupiah(abs(h['selisih']))}")
        print(f"Harga impas      : {format_rupiah(h['harga_impas'])}/kg")


def cetak_jenis(_args):
    print("Jarak tanam umum (perkiraan, cm):")
    print(f"{'Jenis':<16} {'Antarbaris':>10} {'Antartanaman':>12}")
    for nama in sorted(JENIS):
        baris, tanam = JENIS[nama]
        print(f"{nama:<16} {baris:>10} {tanam:>12}")


def tanya_angka(pesan, bawaan=None):
    while True:
        akhiran = f" [{bawaan}]" if bawaan is not None else ""
        teks = input(f"{pesan}{akhiran}: ").strip().replace(",", ".")
        if not teks and bawaan is not None:
            return bawaan
        try:
            return float(teks)
        except ValueError:
            print("  Masukkan angka, contoh: 10 atau 2,5")


def mode_interaktif():
    print("Kalkulator Benih, Jarak Tanam & Pupuk")
    print("1. Jumlah tanaman & benih")
    print("2. Kebutuhan pupuk")
    print("3. Perkiraan panen")
    print("4. Daftar jarak tanam umum")
    pilihan = input("Pilih menu (1-4): ").strip()
    try:
        if pilihan == "1":
            jenis = input("Jenis (kosongkan bila jarak diisi sendiri, "
                          "contoh: cabai): ").strip().lower() or None
            args = argparse.Namespace(
                panjang=tanya_angka("Panjang lahan (m)"),
                lebar=tanya_angka("Lebar lahan (m)"),
                jenis=jenis,
                jarak_baris=None, jarak_tanam=None,
                benih_per_lubang=int(tanya_angka("Benih per lubang", 1)),
                cadangan=tanya_angka("Cadangan benih (%)", 10),
                gram_per_1000=None,
            )
            if not jenis:
                args.jarak_baris = tanya_angka("Jarak antarbaris (cm)")
                args.jarak_tanam = tanya_angka("Jarak antartanaman (cm)")
            cetak_tanaman(args)
        elif pilihan == "2":
            args = argparse.Namespace(
                tanaman=int(tanya_angka("Jumlah tanaman")),
                dosis=tanya_angka("Dosis pupuk (gram/tanaman)"),
                kali=int(tanya_angka("Berapa kali aplikasi", 1)),
                harga_per_kg=tanya_angka("Harga pupuk per kg (Rp, 0 bila "
                                         "tidak tahu)", 0) or None,
                kemasan=tanya_angka("Ukuran kemasan (kg, 0 bila tidak "
                                    "perlu)", 0) or None,
            )
            cetak_pupuk(args)
        elif pilihan == "3":
            args = argparse.Namespace(
                tanaman=int(tanya_angka("Jumlah tanaman")),
                hasil=tanya_angka("Hasil per tanaman (kg)"),
                harga_per_kg=tanya_angka("Harga jual per kg (Rp, 0 bila "
                                         "tidak tahu)", 0) or None,
                biaya=tanya_angka("Total biaya (Rp)", 0),
            )
            cetak_panen(args)
        elif pilihan == "4":
            cetak_jenis(None)
        else:
            print("Pilihan tidak dikenal.")
            return 1
    except (ValueError, EOFError, KeyboardInterrupt) as galat:
        print(f"\nBatal: {galat}" if str(galat) else "\nBatal.")
        return 1
    return 0


def buat_parser():
    parser = argparse.ArgumentParser(
        description="Kalkulator benih, jarak tanam, pupuk, dan panen.")
    sub = parser.add_subparsers(dest="perintah")

    p = sub.add_parser("tanaman", help="jumlah tanaman dan kebutuhan benih")
    p.add_argument("--panjang", type=float, required=True,
                   help="panjang lahan (m)")
    p.add_argument("--lebar", type=float, required=True,
                   help="lebar lahan (m)")
    p.add_argument("--jenis", choices=sorted(JENIS),
                   help="pakai jarak tanam umum jenis ini")
    p.add_argument("--jarak-baris", type=float,
                   help="jarak antarbaris (cm), menimpa bawaan --jenis")
    p.add_argument("--jarak-tanam", type=float,
                   help="jarak antartanaman (cm), menimpa bawaan --jenis")
    p.add_argument("--benih-per-lubang", type=int, default=1)
    p.add_argument("--cadangan", type=float, default=10,
                   help="cadangan benih dalam persen (bawaan 10)")
    p.add_argument("--gram-per-1000", type=float,
                   help="berat 1000 biji benih (gram), untuk hitung gram")
    p.set_defaults(fungsi=cetak_tanaman)

    p = sub.add_parser("pupuk", help="kebutuhan pupuk")
    p.add_argument("--tanaman", type=int, required=True)
    p.add_argument("--dosis", type=float, required=True,
                   help="dosis per tanaman per aplikasi (gram)")
    p.add_argument("--kali", type=int, default=1, help="jumlah aplikasi")
    p.add_argument("--harga-per-kg", type=float)
    p.add_argument("--kemasan", type=float, help="ukuran kemasan (kg)")
    p.set_defaults(fungsi=cetak_pupuk)

    p = sub.add_parser("panen", help="perkiraan hasil panen")
    p.add_argument("--tanaman", type=int, required=True)
    p.add_argument("--hasil", type=float, required=True,
                   help="hasil per tanaman (kg)")
    p.add_argument("--harga-per-kg", type=float)
    p.add_argument("--biaya", type=float, default=0,
                   help="total biaya (Rp)")
    p.set_defaults(fungsi=cetak_panen)

    p = sub.add_parser("jenis", help="daftar jarak tanam umum")
    p.set_defaults(fungsi=cetak_jenis)
    return parser


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        return mode_interaktif()
    args = buat_parser().parse_args(argv)
    try:
        args.fungsi(args)
    except ValueError as galat:
        print(f"Galat: {galat}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
