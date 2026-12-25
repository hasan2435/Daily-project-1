#!/usr/bin/env python3
"""Kalkulator takaran beras dan air masak nasi di terminal.

Hitung kebutuhan beras per orang, takaran cup rice cooker, dan
volume air berdasarkan jenis beras. Bisa juga memperkirakan stok
beras tahan berapa hari dan biaya beras per kali masak.

Hanya memakai Python standar, tanpa library tambahan.

Contoh:
    python3 nasi.py
    python3 nasi.py hitung --orang 4
    python3 nasi.py hitung --orang 10 --porsi 1.5 --jenis pulen --harga-kg 14000
    python3 nasi.py hitung --beras 500 --jenis pera
    python3 nasi.py stok --stok-kg 25 --orang 4 --kali-sehari 2
    python3 nasi.py jenis
"""

import argparse
import sys

# Takaran dasar per porsi makan orang dewasa (nasi matang sedang).
GRAM_PER_PORSI = 75          # gram beras mentah per porsi
CUP_GRAM = 180               # 1 cup rice cooker umumnya sekitar 180 gram beras
NASI_MATANG_PER_GRAM = 2.6   # 1 gram beras jadi sekitar 2,6 gram nasi matang

# Rasio air : beras (volume) dan catatan per jenis beras.
JENIS_BERAS = {
    "pulen": {
        "nama": "Pulen (umum)",
        "rasio_air": 1.2,
        "catatan": "Beras pulen biasa, hasil nasi lembut dan agak lengket.",
    },
    "pera": {
        "nama": "Pera",
        "rasio_air": 1.4,
        "catatan": "Butir lebih keras dan tidak lengket, butuh air lebih banyak.",
    },
    "merah": {
        "nama": "Beras merah",
        "rasio_air": 1.8,
        "catatan": "Rendam dulu 30-60 menit agar matang merata dan tidak keras.",
    },
    "cokelat": {
        "nama": "Beras cokelat",
        "rasio_air": 1.6,
        "catatan": "Rendam 30 menit sebelum dimasak untuk hasil lebih empuk.",
    },
    "ketan": {
        "nama": "Beras ketan",
        "rasio_air": 0.9,
        "catatan": "Rendam minimal 1 jam, air lebih sedikit agar tidak lembek.",
    },
    "basmati": {
        "nama": "Basmati",
        "rasio_air": 1.5,
        "catatan": "Rendam 20-30 menit, hasil nasi panjang dan terpisah.",
    },
    "jepang": {
        "nama": "Beras Jepang (short grain)",
        "rasio_air": 1.1,
        "catatan": "Cuci sampai air agak jernih, nasi lengket khas sushi.",
    },
}


def format_angka(nilai, desimal=0):
    """Format angka gaya Indonesia: titik ribuan, koma desimal."""
    teks = f"{nilai:,.{desimal}f}"
    return teks.replace(",", "X").replace(".", ",").replace("X", ".")


def format_rupiah(nilai):
    return "Rp" + format_angka(round(nilai))


def hitung_takaran(gram_beras, jenis):
    """Kembalikan dict takaran lengkap dari berat beras mentah (gram)."""
    info = JENIS_BERAS[jenis]
    cup = gram_beras / CUP_GRAM
    # Volume beras kira-kira 1 cup = 180 ml, jadi ml beras = gram (pendekatan).
    air_ml = gram_beras * info["rasio_air"]
    return {
        "gram": gram_beras,
        "cup": cup,
        "air_ml": air_ml,
        "air_cup": air_ml / 180,
        "air_gelas": air_ml / 240,  # 1 gelas belimbing sekitar 240 ml
        "nasi_matang_gram": gram_beras * NASI_MATANG_PER_GRAM,
        "porsi": gram_beras / GRAM_PER_PORSI,
        "rasio": info["rasio_air"],
    }


def tampilkan_takaran(gram_beras, jenis, harga_kg=None):
    info = JENIS_BERAS[jenis]
    t = hitung_takaran(gram_beras, jenis)
    print()
    print(f"Jenis beras      : {info['nama']}")
    print(f"Beras mentah     : {format_angka(t['gram'])} gram "
          f"({format_angka(t['gram'] / 1000, 2)} kg)")
    print(f"Takaran cup      : {format_angka(t['cup'], 2)} cup rice cooker")
    print(f"Air              : {format_angka(t['air_ml'])} ml "
          f"(sekitar {format_angka(t['air_cup'], 2)} cup / "
          f"{format_angka(t['air_gelas'], 2)} gelas)")
    print(f"Rasio air:beras  : {format_angka(t['rasio'], 1)} : 1")
    print(f"Perkiraan nasi   : {format_angka(t['nasi_matang_gram'])} gram matang")
    print(f"Cukup untuk      : sekitar {format_angka(t['porsi'], 1)} porsi")
    if harga_kg:
        biaya = gram_beras / 1000 * harga_kg
        print(f"Biaya beras      : {format_rupiah(biaya)} "
              f"({format_rupiah(biaya / max(t['porsi'], 0.01))} per porsi)")
    print(f"Catatan          : {info['catatan']}")
    print()
    print("Tips: ratakan permukaan beras, ukur air dari permukaan beras,")
    print("dan diamkan nasi 10 menit setelah matang sebelum diaduk.")


def perintah_hitung(args):
    if args.beras:
        gram = args.beras
    else:
        orang = args.orang or 1
        gram = orang * args.porsi * GRAM_PER_PORSI
    if gram <= 0:
        print("Takaran beras harus lebih dari 0.")
        return 1
    tampilkan_takaran(gram, args.jenis, args.harga_kg)
    return 0


def perintah_stok(args):
    per_kali = args.orang * args.porsi * GRAM_PER_PORSI
    per_hari = per_kali * args.kali_sehari
    stok_gram = args.stok_kg * 1000
    hari = stok_gram / per_hari if per_hari else 0
    print()
    print(f"Stok beras       : {format_angka(args.stok_kg, 1)} kg")
    print(f"Kebutuhan masak  : {format_angka(per_kali)} gram per kali masak")
    print(f"Kebutuhan harian : {format_angka(per_hari)} gram "
          f"({args.kali_sehari}x masak untuk {args.orang} orang)")
    print(f"Stok cukup untuk : {format_angka(hari, 1)} hari "
          f"(sekitar {format_angka(hari / 30, 1)} bulan)")
    print(f"Total porsi      : sekitar {format_angka(stok_gram / GRAM_PER_PORSI)} porsi")
    if args.harga_kg:
        print(f"Nilai stok       : {format_rupiah(args.stok_kg * args.harga_kg)}")
        print(f"Biaya per hari   : {format_rupiah(per_hari / 1000 * args.harga_kg)}")
        print(f"Biaya per bulan  : {format_rupiah(per_hari * 30 / 1000 * args.harga_kg)}")
    return 0


def perintah_jenis(_args):
    print()
    print(f"{'Kode':<10} {'Jenis beras':<28} {'Rasio air':<10} Catatan")
    print("-" * 78)
    for kode, info in JENIS_BERAS.items():
        print(f"{kode:<10} {info['nama']:<28} "
              f"{format_angka(info['rasio_air'], 1)}:1      {info['catatan']}")
    print()
    print(f"Patokan: 1 porsi = {GRAM_PER_PORSI} gram beras mentah, "
          f"1 cup rice cooker = {CUP_GRAM} gram.")
    return 0


def tanya_angka(pesan, bawaan=None, minimal=0):
    while True:
        akhiran = f" [{bawaan}]" if bawaan is not None else ""
        jawaban = input(f"{pesan}{akhiran}: ").strip().replace(",", ".")
        if not jawaban and bawaan is not None:
            return bawaan
        try:
            nilai = float(jawaban)
        except ValueError:
            print("  Masukkan angka, contoh: 4 atau 1.5")
            continue
        if nilai <= minimal:
            print(f"  Nilai harus lebih dari {minimal}.")
            continue
        return nilai


def pilih_jenis():
    kode_list = list(JENIS_BERAS)
    print("Pilih jenis beras:")
    for i, kode in enumerate(kode_list, 1):
        print(f"  {i}. {JENIS_BERAS[kode]['nama']}")
    while True:
        jawaban = input("Nomor [1]: ").strip()
        if not jawaban:
            return kode_list[0]
        if jawaban.isdigit() and 1 <= int(jawaban) <= len(kode_list):
            return kode_list[int(jawaban) - 1]
        print("  Pilih nomor yang tersedia.")


def mode_interaktif():
    print("=== Kalkulator Takaran Beras & Air Masak Nasi ===")
    while True:
        print()
        print("1. Hitung takaran dari jumlah orang")
        print("2. Hitung takaran dari berat beras")
        print("3. Perkiraan stok beras tahan berapa hari")
        print("4. Daftar jenis beras dan rasio air")
        print("0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "0":
            print("Sampai jumpa, selamat masak!")
            return 0
        if pilihan == "1":
            orang = int(tanya_angka("Jumlah orang", 4))
            porsi = tanya_angka("Porsi per orang", 1)
            jenis = pilih_jenis()
            harga = tanya_angka("Harga beras per kg (0 bila tidak tahu)", 0, minimal=-1)
            gram = orang * porsi * GRAM_PER_PORSI
            tampilkan_takaran(gram, jenis, harga or None)
        elif pilihan == "2":
            gram = tanya_angka("Berat beras (gram)", 500)
            jenis = pilih_jenis()
            tampilkan_takaran(gram, jenis)
        elif pilihan == "3":
            stok = tanya_angka("Stok beras (kg)", 25)
            orang = int(tanya_angka("Jumlah orang", 4))
            kali = int(tanya_angka("Masak berapa kali sehari", 2))
            harga = tanya_angka("Harga beras per kg (0 bila tidak tahu)", 0, minimal=-1)
            args = argparse.Namespace(
                stok_kg=stok, orang=orang, porsi=1.0,
                kali_sehari=kali, harga_kg=harga or None,
            )
            perintah_stok(args)
        elif pilihan == "4":
            perintah_jenis(None)
        else:
            print("Menu tidak dikenal, pilih 0-4.")


def buat_parser():
    parser = argparse.ArgumentParser(
        description="Kalkulator takaran beras dan air masak nasi."
    )
    sub = parser.add_subparsers(dest="perintah")

    p_hitung = sub.add_parser("hitung", help="Hitung takaran beras dan air")
    p_hitung.add_argument("--orang", type=int, help="Jumlah orang yang makan")
    p_hitung.add_argument("--porsi", type=float, default=1.0,
                          help="Porsi per orang (bawaan 1)")
    p_hitung.add_argument("--beras", type=float,
                          help="Berat beras mentah dalam gram (pengganti --orang)")
    p_hitung.add_argument("--jenis", choices=list(JENIS_BERAS), default="pulen",
                          help="Jenis beras (bawaan pulen)")
    p_hitung.add_argument("--harga-kg", type=float,
                          help="Harga beras per kg untuk hitung biaya")
    p_hitung.set_defaults(fungsi=perintah_hitung)

    p_stok = sub.add_parser("stok", help="Perkirakan stok beras tahan berapa hari")
    p_stok.add_argument("--stok-kg", type=float, required=True,
                        help="Stok beras dalam kg")
    p_stok.add_argument("--orang", type=int, default=1, help="Jumlah orang")
    p_stok.add_argument("--porsi", type=float, default=1.0,
                        help="Porsi per orang per kali masak (bawaan 1)")
    p_stok.add_argument("--kali-sehari", type=int, default=1,
                        help="Masak berapa kali sehari (bawaan 1)")
    p_stok.add_argument("--harga-kg", type=float,
                        help="Harga beras per kg untuk hitung biaya")
    p_stok.set_defaults(fungsi=perintah_stok)

    p_jenis = sub.add_parser("jenis", help="Daftar jenis beras dan rasio air")
    p_jenis.set_defaults(fungsi=perintah_jenis)
    return parser


def main(argv=None):
    parser = buat_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "fungsi", None):
        try:
            return mode_interaktif()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
    return args.fungsi(args)


if __name__ == "__main__":
    sys.exit(main())
