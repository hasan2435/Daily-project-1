#!/usr/bin/env python3
"""Kalkulator Kebutuhan Cor Beton.

Hitung volume cor (plat, balok, kolom, atau volume langsung),
kebutuhan semen, pasir, kerikil, dan air menurut mutu beton,
jumlah sak semen yang perlu dibeli, perkiraan biaya material,
dan perbandingan dengan beton ready mix.

Hanya memakai Python standar, tanpa library tambahan.
Hasilnya perkiraan untuk perencanaan dan pembelian material,
bukan pengganti perhitungan struktur oleh ahli.
"""

import argparse
import math
import sys

# Kebutuhan material per 1 m3 beton padat (angka umum tabel campuran
# yang lazim dipakai untuk perencanaan): semen kg, pasir kg,
# kerikil/split kg, air liter.
MUTU = {
    "K-175": {"semen": 326, "pasir": 760, "kerikil": 1029, "air": 215,
              "keterangan": "lantai kerja, rabat, cor ringan"},
    "K-225": {"semen": 371, "pasir": 698, "kerikil": 1047, "air": 215,
              "keterangan": "plat lantai, balok, kolom rumah tinggal"},
    "K-250": {"semen": 384, "pasir": 692, "kerikil": 1039, "air": 215,
              "keterangan": "struktur rumah tinggal yang lebih kuat"},
    "K-300": {"semen": 413, "pasir": 681, "kerikil": 1021, "air": 215,
              "keterangan": "struktur berat, jalan, jembatan kecil"},
}

# Berat jenis curah untuk mengubah kg menjadi m3 (perkiraan).
BERAT_JENIS = {"pasir": 1400, "kerikil": 1500}  # kg per m3


def fmt(angka, desimal=2):
    """Format angka gaya Indonesia: 1.234,56."""
    teks = f"{angka:,.{desimal}f}"
    return teks.replace(",", "X").replace(".", ",").replace("X", ".")


def rupiah(angka):
    return "Rp" + fmt(round(angka), 0)


def wajib_positif(nama, nilai):
    if nilai is None or nilai <= 0:
        raise SystemExit(f"Kesalahan: {nama} harus lebih dari 0.")
    return nilai


def hitung_material(volume, mutu="K-225", cadangan=5.0):
    """Kebutuhan material untuk volume beton tertentu (m3)."""
    wajib_positif("volume", volume)
    if mutu not in MUTU:
        pilihan = ", ".join(MUTU)
        raise SystemExit(f"Kesalahan: mutu '{mutu}' tidak dikenal. Pilihan: {pilihan}.")
    if cadangan < 0:
        raise SystemExit("Kesalahan: cadangan tidak boleh negatif.")
    faktor = volume * (1 + cadangan / 100)
    dasar = MUTU[mutu]
    hasil = {bahan: dasar[bahan] * faktor
             for bahan in ("semen", "pasir", "kerikil", "air")}
    hasil["pasir_m3"] = hasil["pasir"] / BERAT_JENIS["pasir"]
    hasil["kerikil_m3"] = hasil["kerikil"] / BERAT_JENIS["kerikil"]
    return hasil


def tampilkan(volume, mutu, cadangan, sak=50.0, harga_sak=None,
              harga_pasir_m3=None, harga_kerikil_m3=None,
              harga_readymix_m3=None, judul=None):
    material = hitung_material(volume, mutu, cadangan)
    if judul:
        print(judul)
    print(f"Volume beton      : {fmt(volume, 3)} m3")
    print(f"Mutu beton        : {mutu} ({MUTU[mutu]['keterangan']})")
    print(f"Cadangan material : {fmt(cadangan, 1)}% (tumpah, susut, sisa adukan)")
    print()
    print("Kebutuhan material:")
    jumlah_sak = math.ceil(material["semen"] / sak)
    print(f"  Semen   : {fmt(material['semen'], 1)} kg "
          f"= {jumlah_sak} sak @ {fmt(sak, 0)} kg "
          f"(sisa {fmt(jumlah_sak * sak - material['semen'], 1)} kg)")
    print(f"  Pasir   : {fmt(material['pasir'], 1)} kg "
          f"= {fmt(material['pasir_m3'])} m3")
    print(f"  Kerikil : {fmt(material['kerikil'], 1)} kg "
          f"= {fmt(material['kerikil_m3'])} m3")
    print(f"  Air     : {fmt(material['air'], 0)} liter "
          f"(kurangi bila pasir/kerikil basah)")

    biaya = {}
    if harga_sak:
        biaya["Semen"] = jumlah_sak * harga_sak
    if harga_pasir_m3:
        biaya["Pasir"] = material["pasir_m3"] * harga_pasir_m3
    if harga_kerikil_m3:
        biaya["Kerikil"] = material["kerikil_m3"] * harga_kerikil_m3
    if biaya:
        print()
        print("Perkiraan biaya material (belum termasuk upah & alat):")
        for nama, nilai in biaya.items():
            print(f"  {nama:<8}: {rupiah(nilai)}")
        total = sum(biaya.values())
        print(f"  {'Total':<8}: {rupiah(total)} "
              f"({rupiah(total / volume)} per m3 beton)")
        if len(biaya) < 3:
            print("  Catatan: belum semua harga diisi, total belum lengkap.")
    if harga_readymix_m3:
        total_readymix = volume * harga_readymix_m3
        print()
        print(f"Beton ready mix   : {rupiah(total_readymix)} "
              f"({rupiah(harga_readymix_m3)} per m3, belum ongkir/pompa)")
        if len(biaya) == 3:
            total = sum(biaya.values())
            if total < total_readymix:
                print(f"  Cor manual lebih murah {rupiah(total_readymix - total)} "
                      f"dari sisi material.")
            elif total > total_readymix:
                print(f"  Ready mix lebih murah {rupiah(total - total_readymix)} "
                      f"dari sisi material.")
            else:
                print("  Biaya material manual dan ready mix sama.")
    return material


def perintah_hitung(args):
    if args.volume:
        volume = args.volume * args.jumlah
        judul = None
        if args.jumlah != 1:
            judul = f"{args.jumlah} bagian x {fmt(args.volume, 3)} m3"
    elif args.panjang and args.lebar and args.tebal_cm:
        satu = args.panjang * args.lebar * args.tebal_cm / 100
        volume = satu * args.jumlah
        judul = (f"Plat {fmt(args.panjang)} m x {fmt(args.lebar)} m x "
                 f"{fmt(args.tebal_cm, 0)} cm"
                 + (f", {args.jumlah} plat" if args.jumlah != 1 else ""))
    else:
        raise SystemExit(
            "Kesalahan: isi --volume, atau --panjang, --lebar, dan --tebal-cm.")
    tampilkan(volume, args.mutu, args.cadangan, args.sak, args.harga_sak,
              args.harga_pasir, args.harga_kerikil, args.harga_readymix, judul)


def perintah_balok(args):
    wajib_positif("panjang", args.panjang)
    wajib_positif("lebar-cm", args.lebar_cm)
    wajib_positif("tinggi-cm", args.tinggi_cm)
    satu = args.panjang * args.lebar_cm / 100 * args.tinggi_cm / 100
    judul = (f"Balok {fmt(args.lebar_cm, 0)}x{fmt(args.tinggi_cm, 0)} cm, "
             f"panjang {fmt(args.panjang)} m"
             + (f", {args.jumlah} balok" if args.jumlah != 1 else ""))
    tampilkan(satu * args.jumlah, args.mutu, args.cadangan, args.sak,
              args.harga_sak, args.harga_pasir, args.harga_kerikil,
              args.harga_readymix, judul)


def perintah_kolom(args):
    wajib_positif("tinggi", args.tinggi)
    wajib_positif("lebar-cm", args.lebar_cm)
    dalam = args.dalam_cm or args.lebar_cm
    wajib_positif("dalam-cm", dalam)
    satu = args.tinggi * args.lebar_cm / 100 * dalam / 100
    judul = (f"Kolom {fmt(args.lebar_cm, 0)}x{fmt(dalam, 0)} cm, "
             f"tinggi {fmt(args.tinggi)} m"
             + (f", {args.jumlah} kolom" if args.jumlah != 1 else ""))
    tampilkan(satu * args.jumlah, args.mutu, args.cadangan, args.sak,
              args.harga_sak, args.harga_pasir, args.harga_kerikil,
              args.harga_readymix, judul)


def perintah_mutu(_args):
    print("Mutu beton dan kebutuhan material per 1 m3 beton padat:")
    print(f"{'Mutu':<7}{'Semen':>9}{'Pasir':>9}{'Kerikil':>10}{'Air':>8}  Keterangan")
    for nama, dasar in MUTU.items():
        print(f"{nama:<7}{dasar['semen']:>6} kg{dasar['pasir']:>6} kg"
              f"{dasar['kerikil']:>7} kg{dasar['air']:>5} L  {dasar['keterangan']}")
    print()
    print("Angka umum untuk perencanaan; campuran sebenarnya mengikuti")
    print("hasil uji laboratorium dan arahan perencana struktur.")


def tanya_float(pesan, bawaan=None):
    while True:
        teks = input(pesan).strip().replace(",", ".")
        if not teks and bawaan is not None:
            return bawaan
        try:
            nilai = float(teks)
        except ValueError:
            print("  Masukkan angka, contoh: 2.5")
            continue
        if nilai <= 0:
            print("  Angka harus lebih dari 0.")
            continue
        return nilai


def tanya_mutu():
    print("Pilihan mutu:", ", ".join(MUTU))
    while True:
        mutu = input("Mutu beton [K-225]: ").strip().upper() or "K-225"
        if mutu in MUTU:
            return mutu
        print("  Mutu tidak dikenal, coba lagi.")


def mode_interaktif():
    print("=== Kalkulator Kebutuhan Cor Beton ===")
    while True:
        print()
        print("1. Cor plat lantai")
        print("2. Cor balok")
        print("3. Cor kolom")
        print("4. Volume beton langsung (m3)")
        print("5. Daftar mutu beton")
        print("0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "0":
            print("Sampai jumpa.")
            return
        if pilihan == "5":
            perintah_mutu(None)
            continue
        if pilihan not in ("1", "2", "3", "4"):
            print("Pilihan tidak dikenal.")
            continue
        try:
            if pilihan == "1":
                panjang = tanya_float("Panjang plat (m): ")
                lebar = tanya_float("Lebar plat (m): ")
                tebal = tanya_float("Tebal plat (cm): ")
                jumlah = int(tanya_float("Jumlah plat [1]: ", 1))
                volume = panjang * lebar * tebal / 100 * jumlah
                judul = f"Plat {fmt(panjang)} m x {fmt(lebar)} m x {fmt(tebal, 0)} cm"
            elif pilihan == "2":
                panjang = tanya_float("Panjang balok (m): ")
                lebar = tanya_float("Lebar balok (cm): ")
                tinggi = tanya_float("Tinggi balok (cm): ")
                jumlah = int(tanya_float("Jumlah balok [1]: ", 1))
                volume = panjang * lebar / 100 * tinggi / 100 * jumlah
                judul = f"Balok {fmt(lebar, 0)}x{fmt(tinggi, 0)} cm, panjang {fmt(panjang)} m"
            elif pilihan == "3":
                tinggi = tanya_float("Tinggi kolom (m): ")
                lebar = tanya_float("Lebar kolom (cm): ")
                dalam = tanya_float("Dalam kolom (cm) [sama dengan lebar]: ", lebar)
                jumlah = int(tanya_float("Jumlah kolom [1]: ", 1))
                volume = tinggi * lebar / 100 * dalam / 100 * jumlah
                judul = f"Kolom {fmt(lebar, 0)}x{fmt(dalam, 0)} cm, tinggi {fmt(tinggi)} m"
            else:
                volume = tanya_float("Volume beton (m3): ")
                judul = None
            mutu = tanya_mutu()
            print()
            tampilkan(volume, mutu, 5.0, judul=judul)
        except (EOFError, KeyboardInterrupt):
            print("\nSampai jumpa.")
            return


def tambah_opsi_umum(parser):
    parser.add_argument("--jumlah", type=int, default=1,
                        help="jumlah bagian yang sama (bawaan 1)")
    parser.add_argument("--mutu", default="K-225", choices=sorted(MUTU),
                        help="mutu beton (bawaan K-225)")
    parser.add_argument("--cadangan", type=float, default=5.0,
                        help="cadangan material persen (bawaan 5)")
    parser.add_argument("--sak", type=float, default=50.0,
                        help="berat 1 sak semen dalam kg (bawaan 50)")
    parser.add_argument("--harga-sak", type=float,
                        help="harga 1 sak semen (rupiah)")
    parser.add_argument("--harga-pasir", type=float,
                        help="harga pasir per m3 (rupiah)")
    parser.add_argument("--harga-kerikil", type=float,
                        help="harga kerikil/split per m3 (rupiah)")
    parser.add_argument("--harga-readymix", type=float,
                        help="harga beton ready mix per m3 (rupiah), untuk perbandingan")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Kalkulator kebutuhan cor beton: volume, material, dan biaya.")
    sub = parser.add_subparsers(dest="perintah")

    p_hitung = sub.add_parser("hitung", help="plat lantai atau volume langsung")
    p_hitung.add_argument("--volume", type=float, help="volume beton per bagian (m3)")
    p_hitung.add_argument("--panjang", type=float, help="panjang plat (m)")
    p_hitung.add_argument("--lebar", type=float, help="lebar plat (m)")
    p_hitung.add_argument("--tebal-cm", type=float, help="tebal plat (cm)")
    tambah_opsi_umum(p_hitung)
    p_hitung.set_defaults(fungsi=perintah_hitung)

    p_balok = sub.add_parser("balok", help="cor balok")
    p_balok.add_argument("--panjang", type=float, required=True, help="panjang balok (m)")
    p_balok.add_argument("--lebar-cm", type=float, required=True, help="lebar balok (cm)")
    p_balok.add_argument("--tinggi-cm", type=float, required=True, help="tinggi balok (cm)")
    tambah_opsi_umum(p_balok)
    p_balok.set_defaults(fungsi=perintah_balok)

    p_kolom = sub.add_parser("kolom", help="cor kolom")
    p_kolom.add_argument("--tinggi", type=float, required=True, help="tinggi kolom (m)")
    p_kolom.add_argument("--lebar-cm", type=float, required=True, help="lebar kolom (cm)")
    p_kolom.add_argument("--dalam-cm", type=float,
                         help="dalam kolom (cm), bawaan sama dengan lebar")
    tambah_opsi_umum(p_kolom)
    p_kolom.set_defaults(fungsi=perintah_kolom)

    p_mutu = sub.add_parser("mutu", help="daftar mutu dan kebutuhan per m3")
    p_mutu.set_defaults(fungsi=perintah_mutu)

    args = parser.parse_args(argv)
    if not hasattr(args, "fungsi"):
        mode_interaktif()
        return 0
    if getattr(args, "jumlah", 1) < 1:
        raise SystemExit("Kesalahan: --jumlah minimal 1.")
    wajib_positif("sak", getattr(args, "sak", 50.0))
    args.fungsi(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
