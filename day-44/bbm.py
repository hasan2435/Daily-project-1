#!/usr/bin/env python3
"""Kalkulator Konsumsi BBM di terminal.

Hitung konsumsi bahan bakar kendaraan (km per liter dan liter per
100 km), perkiraan liter dan biaya sebuah perjalanan, jarak tempuh
satu tangki penuh, dan bandingkan dua kendaraan.

Hanya memakai Python standar, tanpa library tambahan.

Contoh:
    python3 bbm.py
    python3 bbm.py konsumsi --jarak 320 --liter 25 --harga 10000
    python3 bbm.py perjalanan --jarak 150 --konsumsi 12.8 --harga 10000 --penumpang 3
    python3 bbm.py tangki --kapasitas 36 --konsumsi 12.8 --sisa 25
    python3 bbm.py banding --jarak 500 --harga 10000 --a 12 --b 15
"""

import argparse
import sys


def rupiah(nilai):
    """Format angka jadi rupiah, mis. 125000 -> Rp125.000."""
    return "Rp" + f"{round(nilai):,}".replace(",", ".")


def angka(nilai, desimal=2):
    """Format angka desimal gaya Indonesia, mis. 12.8 -> 12,80."""
    return f"{nilai:,.{desimal}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def positif(nama, nilai):
    if nilai is None or nilai <= 0:
        raise ValueError(f"{nama} harus lebih dari 0.")
    return nilai


def hitung_konsumsi(jarak, liter, harga=None):
    positif("Jarak", jarak)
    positif("Liter", liter)
    km_per_liter = jarak / liter
    hasil = [
        f"Jarak tempuh     : {angka(jarak, 1)} km",
        f"Bahan bakar      : {angka(liter)} liter",
        f"Konsumsi         : {angka(km_per_liter)} km/liter",
        f"                   {angka(100 / km_per_liter)} liter/100 km",
    ]
    if harga:
        positif("Harga", harga)
        total = liter * harga
        hasil += [
            f"Harga BBM        : {rupiah(harga)}/liter",
            f"Total biaya      : {rupiah(total)}",
            f"Biaya per km     : {rupiah(total / jarak)}",
        ]
    return "\n".join(hasil)


def hitung_perjalanan(jarak, konsumsi, harga=None, penumpang=1):
    positif("Jarak", jarak)
    positif("Konsumsi", konsumsi)
    if penumpang < 1:
        raise ValueError("Penumpang harus minimal 1.")
    liter = jarak / konsumsi
    hasil = [
        f"Jarak perjalanan : {angka(jarak, 1)} km",
        f"Konsumsi         : {angka(konsumsi)} km/liter",
        f"BBM dibutuhkan   : {angka(liter)} liter",
    ]
    if harga:
        positif("Harga", harga)
        total = liter * harga
        hasil.append(f"Perkiraan biaya  : {rupiah(total)}")
        if penumpang > 1:
            hasil.append(
                f"Patungan {penumpang} orang : {rupiah(total / penumpang)} per orang"
            )
    return "\n".join(hasil)


def hitung_tangki(kapasitas, konsumsi, sisa_persen=100.0, harga=None):
    positif("Kapasitas tangki", kapasitas)
    positif("Konsumsi", konsumsi)
    if not 0 <= sisa_persen <= 100:
        raise ValueError("Sisa BBM harus antara 0 sampai 100 persen.")
    liter_sisa = kapasitas * sisa_persen / 100
    liter_isi = kapasitas - liter_sisa
    hasil = [
        f"Kapasitas tangki : {angka(kapasitas, 1)} liter",
        f"Sisa BBM         : {angka(sisa_persen, 0)}% ({angka(liter_sisa)} liter)",
        f"Jarak dari sisa  : {angka(liter_sisa * konsumsi, 0)} km",
        f"Jarak tangki penuh: {angka(kapasitas * konsumsi, 0)} km",
        f"Isi sampai penuh : {angka(liter_isi)} liter",
    ]
    if harga:
        positif("Harga", harga)
        hasil.append(f"Biaya isi penuh  : {rupiah(liter_isi * harga)}")
    return "\n".join(hasil)


def bandingkan(jarak, harga, konsumsi_a, konsumsi_b, nama_a="Kendaraan A", nama_b="Kendaraan B"):
    positif("Jarak", jarak)
    positif("Harga", harga)
    positif("Konsumsi A", konsumsi_a)
    positif("Konsumsi B", konsumsi_b)
    liter_a, liter_b = jarak / konsumsi_a, jarak / konsumsi_b
    biaya_a, biaya_b = liter_a * harga, liter_b * harga
    hasil = [
        f"Jarak {angka(jarak, 0)} km, harga BBM {rupiah(harga)}/liter",
        f"{nama_a}: {angka(konsumsi_a)} km/liter, "
        f"{angka(liter_a)} liter, {rupiah(biaya_a)}",
        f"{nama_b}: {angka(konsumsi_b)} km/liter, "
        f"{angka(liter_b)} liter, {rupiah(biaya_b)}",
    ]
    if abs(biaya_a - biaya_b) < 1:
        hasil.append("Keduanya sama hematnya.")
    else:
        hemat = nama_a if biaya_a < biaya_b else nama_b
        hasil.append(
            f"{hemat} lebih hemat {rupiah(abs(biaya_a - biaya_b))} "
            f"({angka(abs(liter_a - liter_b))} liter) untuk jarak ini."
        )
    return "\n".join(hasil)


def tanya_float(pesan, wajib=True):
    while True:
        teks = input(pesan).strip().replace(",", ".")
        if not teks and not wajib:
            return None
        try:
            nilai = float(teks)
        except ValueError:
            print("  Masukkan angka, contoh: 12.5")
            continue
        if nilai <= 0:
            print("  Angka harus lebih dari 0.")
            continue
        return nilai


def mode_interaktif():
    print("=== Kalkulator Konsumsi BBM ===")
    while True:
        print("\n1. Hitung konsumsi dari jarak dan liter")
        print("2. Perkiraan BBM dan biaya perjalanan")
        print("3. Jarak tempuh tangki")
        print("4. Bandingkan dua kendaraan")
        print("0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        try:
            if pilihan == "0":
                print("Sampai jumpa!")
                return
            elif pilihan == "1":
                jarak = tanya_float("Jarak tempuh (km): ")
                liter = tanya_float("BBM terpakai (liter): ")
                harga = tanya_float("Harga BBM per liter (kosongkan bila tidak perlu): ", wajib=False)
                print("\n" + hitung_konsumsi(jarak, liter, harga))
            elif pilihan == "2":
                jarak = tanya_float("Jarak perjalanan (km): ")
                konsumsi = tanya_float("Konsumsi kendaraan (km/liter): ")
                harga = tanya_float("Harga BBM per liter (kosongkan bila tidak perlu): ", wajib=False)
                penumpang = 1
                if harga:
                    teks = input("Jumlah penumpang patungan [1]: ").strip()
                    penumpang = int(teks) if teks else 1
                print("\n" + hitung_perjalanan(jarak, konsumsi, harga, penumpang))
            elif pilihan == "3":
                kapasitas = tanya_float("Kapasitas tangki (liter): ")
                konsumsi = tanya_float("Konsumsi kendaraan (km/liter): ")
                sisa = tanya_float("Sisa BBM sekarang (persen, 100 = penuh): ")
                harga = tanya_float("Harga BBM per liter (kosongkan bila tidak perlu): ", wajib=False)
                print("\n" + hitung_tangki(kapasitas, konsumsi, sisa, harga))
            elif pilihan == "4":
                jarak = tanya_float("Jarak perjalanan (km): ")
                harga = tanya_float("Harga BBM per liter: ")
                a = tanya_float("Konsumsi kendaraan A (km/liter): ")
                b = tanya_float("Konsumsi kendaraan B (km/liter): ")
                print("\n" + bandingkan(jarak, harga, a, b))
            else:
                print("Menu tidak dikenal, pilih 0-4.")
        except (ValueError, EOFError, KeyboardInterrupt) as galat:
            if isinstance(galat, (EOFError, KeyboardInterrupt)):
                print("\nSampai jumpa!")
                return
            print(f"Galat: {galat}")


def buat_parser():
    parser = argparse.ArgumentParser(
        description="Kalkulator konsumsi BBM: km/liter, biaya perjalanan, "
        "jarak tangki, dan perbandingan kendaraan."
    )
    sub = parser.add_subparsers(dest="perintah")

    p = sub.add_parser("konsumsi", help="hitung km/liter dari jarak dan liter terpakai")
    p.add_argument("--jarak", type=float, required=True, help="jarak tempuh (km)")
    p.add_argument("--liter", type=float, required=True, help="BBM terpakai (liter)")
    p.add_argument("--harga", type=float, help="harga BBM per liter (rupiah)")

    p = sub.add_parser("perjalanan", help="perkiraan liter dan biaya perjalanan")
    p.add_argument("--jarak", type=float, required=True, help="jarak perjalanan (km)")
    p.add_argument("--konsumsi", type=float, required=True, help="konsumsi (km/liter)")
    p.add_argument("--harga", type=float, help="harga BBM per liter (rupiah)")
    p.add_argument("--penumpang", type=int, default=1, help="jumlah orang patungan")

    p = sub.add_parser("tangki", help="jarak tempuh dari isi tangki")
    p.add_argument("--kapasitas", type=float, required=True, help="kapasitas tangki (liter)")
    p.add_argument("--konsumsi", type=float, required=True, help="konsumsi (km/liter)")
    p.add_argument("--sisa", type=float, default=100.0, help="sisa BBM (persen, bawaan 100)")
    p.add_argument("--harga", type=float, help="harga BBM per liter (rupiah)")

    p = sub.add_parser("banding", help="bandingkan dua kendaraan")
    p.add_argument("--jarak", type=float, required=True, help="jarak perjalanan (km)")
    p.add_argument("--harga", type=float, required=True, help="harga BBM per liter (rupiah)")
    p.add_argument("--a", type=float, required=True, help="konsumsi kendaraan A (km/liter)")
    p.add_argument("--b", type=float, required=True, help="konsumsi kendaraan B (km/liter)")
    p.add_argument("--nama-a", default="Kendaraan A")
    p.add_argument("--nama-b", default="Kendaraan B")
    return parser


def main(argv=None):
    args = buat_parser().parse_args(argv)
    try:
        if args.perintah == "konsumsi":
            print(hitung_konsumsi(args.jarak, args.liter, args.harga))
        elif args.perintah == "perjalanan":
            print(hitung_perjalanan(args.jarak, args.konsumsi, args.harga, args.penumpang))
        elif args.perintah == "tangki":
            print(hitung_tangki(args.kapasitas, args.konsumsi, args.sisa, args.harga))
        elif args.perintah == "banding":
            print(bandingkan(args.jarak, args.harga, args.a, args.b, args.nama_a, args.nama_b))
        else:
            mode_interaktif()
    except ValueError as galat:
        print(f"Galat: {galat}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
