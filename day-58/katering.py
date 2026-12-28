#!/usr/bin/env python3
"""Kalkulator Porsi Makanan Acara.

Perkirakan kebutuhan bahan makanan dan minuman untuk acara seperti
nasi kotak, prasmanan, dan snack box, lengkap dengan cadangan porsi,
daftar belanja yang dibulatkan ke kemasan umum, dan hitungan anggaran.

Hanya memakai pustaka standar Python.

Contoh:
    python3 katering.py
    python3 katering.py hitung --tamu 100 --menu nasi-kotak
    python3 katering.py hitung --tamu 250 --menu prasmanan --cadangan 15
    python3 katering.py budget --dana 5000000 --harga-per-porsi 25000
    python3 katering.py menu
"""

import argparse
import math
import sys

# Takaran per porsi. Satuan ditulis di nama bahan agar jelas:
# gram (g), mililiter (ml), atau potong/pcs (pcs).
MENU = {
    "nasi-kotak": {
        "nama": "Nasi Kotak",
        "keterangan": "Nasi, ayam, sayur, kerupuk, buah, dan air mineral.",
        "bahan": [
            ("Beras (mentah)", 100, "g"),
            ("Ayam", 1, "pcs"),
            ("Sayur / tumisan", 75, "g"),
            ("Sambal", 15, "g"),
            ("Kerupuk", 1, "pcs"),
            ("Buah (pisang/jeruk)", 1, "pcs"),
            ("Air mineral 330 ml", 1, "pcs"),
        ],
    },
    "prasmanan": {
        "nama": "Prasmanan",
        "keterangan": "Nasi, lauk utama, lauk pendamping, sayur, dan penutup.",
        "bahan": [
            ("Beras (mentah)", 90, "g"),
            ("Lauk utama (ayam/daging)", 100, "g"),
            ("Lauk pendamping", 50, "g"),
            ("Sayur", 100, "g"),
            ("Sambal", 15, "g"),
            ("Kerupuk", 1, "pcs"),
            ("Buah potong", 75, "g"),
            ("Puding / agar-agar", 1, "pcs"),
            ("Minuman", 250, "ml"),
        ],
    },
    "snack-box": {
        "nama": "Snack Box",
        "keterangan": "Tiga kue, air mineral gelas, dan permen.",
        "bahan": [
            ("Kue (campuran)", 3, "pcs"),
            ("Air mineral 220 ml", 1, "pcs"),
            ("Permen", 2, "pcs"),
        ],
    },
    "tumpeng-mini": {
        "nama": "Tumpeng Mini",
        "keterangan": "Nasi kuning, ayam, telur, kering tempe, dan sambal.",
        "bahan": [
            ("Beras (mentah)", 110, "g"),
            ("Ayam", 1, "pcs"),
            ("Telur", 1, "pcs"),
            ("Kering tempe / kentang", 50, "g"),
            ("Sambal", 15, "g"),
            ("Lalapan", 30, "g"),
            ("Air mineral 330 ml", 1, "pcs"),
        ],
    },
}


def format_rupiah(nilai):
    """Format angka jadi Rp1.234.567 (titik sebagai pemisah ribuan)."""
    return "Rp" + f"{round(nilai):,}".replace(",", ".")


def format_jumlah(nilai):
    if float(nilai).is_integer():
        return f"{int(nilai):,}".replace(",", ".")
    teks = f"{nilai:,.2f}".rstrip("0").rstrip(".")
    return teks.replace(",", "X").replace(".", ",").replace("X", ".")


def porsi_total(tamu, cadangan_persen):
    """Jumlah porsi disiapkan, termasuk cadangan, dibulatkan ke atas."""
    if tamu <= 0:
        raise ValueError("Jumlah tamu harus lebih dari 0.")
    if cadangan_persen < 0:
        raise ValueError("Cadangan tidak boleh negatif.")
    # Kurangi epsilon kecil agar 100 tamu + 10% tepat jadi 110, bukan 111.
    return math.ceil(tamu * (100 + cadangan_persen) / 100 - 1e-9)


def kebutuhan_bahan(menu_key, porsi):
    """Daftar (nama, total, satuan) untuk sejumlah porsi."""
    hasil = []
    for nama, takaran, satuan in MENU[menu_key]["bahan"]:
        hasil.append((nama, takaran * porsi, satuan))
    return hasil


def daftar_belanja(menu_key, porsi):
    """Terjemahkan kebutuhan ke kemasan belanja yang umum dibeli."""
    belanja = []
    for nama, total, satuan in kebutuhan_bahan(menu_key, porsi):
        rendah = nama.lower()
        if satuan == "g" and total >= 1000:
            kg = total / 1000
            # Beras dibeli per karung/kilo; bulatkan ke kelipatan 0,5 kg.
            beli = math.ceil(kg * 2) / 2
            belanja.append(f"{nama}: {format_jumlah(kg)} kg -> beli {format_jumlah(beli)} kg")
        elif satuan == "ml" and total >= 1000:
            liter = total / 1000
            galon = math.ceil(liter / 19)
            belanja.append(
                f"{nama}: {format_jumlah(liter)} liter -> sekitar {galon} galon (19 liter)"
            )
        elif "ayam" in rendah and satuan == "pcs":
            # Satu ekor ayam utuh kira-kira jadi 10 potong.
            ekor = math.ceil(total / 10)
            belanja.append(f"{nama}: {format_jumlah(total)} potong -> sekitar {ekor} ekor")
        elif "air mineral" in rendah and satuan == "pcs":
            dus = math.ceil(total / 48)
            belanja.append(f"{nama}: {format_jumlah(total)} pcs -> {dus} dus (isi 48)")
        elif satuan == "pcs" and total >= 100:
            pak = math.ceil(total / 100)
            belanja.append(f"{nama}: {format_jumlah(total)} pcs -> sekitar {pak} pak (isi 100)")
        else:
            belanja.append(f"{nama}: {format_jumlah(total)} {satuan}")
    return belanja


def tampilkan_hitung(tamu, menu_key, cadangan, harga_per_porsi=None):
    menu = MENU[menu_key]
    porsi = porsi_total(tamu, cadangan)
    print(f"Menu            : {menu['nama']}")
    print(f"Tamu            : {tamu} orang")
    print(f"Cadangan        : {format_jumlah(cadangan)}%")
    print(f"Porsi disiapkan : {porsi} porsi")
    print()
    print("Kebutuhan bahan:")
    for nama, total, satuan in kebutuhan_bahan(menu_key, porsi):
        if satuan == "g" and total >= 1000:
            print(f"  - {nama}: {format_jumlah(total / 1000)} kg")
        elif satuan == "ml" and total >= 1000:
            print(f"  - {nama}: {format_jumlah(total / 1000)} liter")
        else:
            print(f"  - {nama}: {format_jumlah(total)} {satuan}")
    print()
    print("Daftar belanja (dibulatkan ke kemasan umum):")
    for baris in daftar_belanja(menu_key, porsi):
        print(f"  - {baris}")
    if harga_per_porsi:
        print()
        print(f"Harga per porsi : {format_rupiah(harga_per_porsi)}")
        print(f"Total anggaran  : {format_rupiah(harga_per_porsi * porsi)}")
        print(f"  (untuk {tamu} tamu tanpa cadangan: "
              f"{format_rupiah(harga_per_porsi * tamu)})")


def tampilkan_budget(dana, harga_per_porsi, cadangan=10):
    if dana <= 0 or harga_per_porsi <= 0:
        raise ValueError("Dana dan harga per porsi harus lebih dari 0.")
    porsi_maks = int(dana // harga_per_porsi)
    # Tamu yang aman diundang bila tetap menyiapkan cadangan.
    tamu_aman = int(porsi_maks / (1 + cadangan / 100))
    sisa = dana - porsi_maks * harga_per_porsi
    print(f"Dana tersedia       : {format_rupiah(dana)}")
    print(f"Harga per porsi     : {format_rupiah(harga_per_porsi)}")
    print(f"Porsi terbanyak     : {porsi_maks} porsi")
    print(f"Sisa dana           : {format_rupiah(sisa)}")
    print(f"Tamu aman diundang  : {tamu_aman} orang "
          f"(dengan cadangan {format_jumlah(cadangan)}%)")


def tampilkan_menu():
    print("Menu yang tersedia:")
    for kunci, menu in MENU.items():
        print(f"\n  {kunci} — {menu['nama']}")
        print(f"    {menu['keterangan']}")
        for nama, takaran, satuan in menu["bahan"]:
            print(f"    - {nama}: {format_jumlah(takaran)} {satuan}/porsi")


def tanya_angka(pesan, bawaan=None):
    while True:
        teks = input(pesan).strip().replace(".", "").replace(",", ".")
        if not teks and bawaan is not None:
            return bawaan
        try:
            nilai = float(teks)
        except ValueError:
            print("  Masukkan angka yang benar, misalnya 100.")
            continue
        if nilai < 0:
            print("  Angka tidak boleh negatif.")
            continue
        return nilai


def mode_interaktif():
    print("=== Kalkulator Porsi Makanan Acara ===")
    print("1. Hitung kebutuhan bahan")
    print("2. Hitung anggaran (dana -> jumlah porsi)")
    print("3. Lihat daftar menu dan takaran")
    pilihan = input("Pilih menu (1-3): ").strip()
    print()
    if pilihan == "1":
        tampilkan_menu()
        print()
        kunci = input("Nama menu (contoh: nasi-kotak): ").strip().lower()
        if kunci not in MENU:
            print(f"Menu '{kunci}' tidak dikenal. Pilihan: {', '.join(MENU)}")
            return 1
        tamu = int(tanya_angka("Jumlah tamu: "))
        cadangan = tanya_angka("Cadangan persen [10]: ", bawaan=10)
        harga = tanya_angka("Harga per porsi, 0 bila tidak tahu [0]: ", bawaan=0)
        print()
        tampilkan_hitung(tamu, kunci, cadangan, harga or None)
    elif pilihan == "2":
        dana = tanya_angka("Dana tersedia (Rp): ")
        harga = tanya_angka("Harga per porsi (Rp): ")
        cadangan = tanya_angka("Cadangan persen [10]: ", bawaan=10)
        print()
        tampilkan_budget(dana, harga, cadangan)
    elif pilihan == "3":
        tampilkan_menu()
    else:
        print("Pilihan tidak dikenal.")
        return 1
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Kalkulator porsi makanan acara (nasi kotak, prasmanan, snack box)."
    )
    sub = parser.add_subparsers(dest="perintah")

    p_hitung = sub.add_parser("hitung", help="Hitung kebutuhan bahan dari jumlah tamu.")
    p_hitung.add_argument("--tamu", type=int, required=True, help="Jumlah tamu.")
    p_hitung.add_argument("--menu", choices=sorted(MENU), default="nasi-kotak",
                          help="Jenis menu (bawaan: nasi-kotak).")
    p_hitung.add_argument("--cadangan", type=float, default=10,
                          help="Cadangan porsi dalam persen (bawaan: 10).")
    p_hitung.add_argument("--harga-per-porsi", type=float, default=None,
                          help="Harga per porsi dalam rupiah, bila diketahui.")

    p_budget = sub.add_parser("budget", help="Hitung porsi terbanyak dari dana.")
    p_budget.add_argument("--dana", type=float, required=True, help="Dana tersedia (Rp).")
    p_budget.add_argument("--harga-per-porsi", type=float, required=True,
                          help="Harga per porsi dalam rupiah.")
    p_budget.add_argument("--cadangan", type=float, default=10,
                          help="Cadangan porsi dalam persen (bawaan: 10).")

    sub.add_parser("menu", help="Lihat daftar menu dan takaran per porsi.")

    args = parser.parse_args(argv)
    try:
        if args.perintah == "hitung":
            tampilkan_hitung(args.tamu, args.menu, args.cadangan,
                             args.harga_per_porsi)
        elif args.perintah == "budget":
            tampilkan_budget(args.dana, args.harga_per_porsi, args.cadangan)
        elif args.perintah == "menu":
            tampilkan_menu()
        else:
            return mode_interaktif()
    except ValueError as galat:
        print(f"Kesalahan: {galat}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
