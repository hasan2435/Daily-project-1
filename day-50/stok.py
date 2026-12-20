#!/usr/bin/env python3
"""Pencatat Stok Barang — inventaris sederhana untuk toko kecil.

Catat barang beserta stok, harga beli, dan harga jualnya. Stok bisa
ditambah (barang masuk) dan dikurangi (barang keluar/terjual), ada
peringatan stok rendah, pencarian, laporan nilai persediaan, dan
ekspor ke CSV. Data tersimpan di berkas JSON di samping skrip ini.

Python standar saja, tanpa library tambahan.

Contoh:
    python3 stok.py
    python3 stok.py tambah "Kopi Sachet" --stok 100 --beli 1200 --jual 2000 --minimum 20
    python3 stok.py masuk "Kopi Sachet" 50
    python3 stok.py keluar "Kopi Sachet" 3
    python3 stok.py daftar
    python3 stok.py rendah
    python3 stok.py laporan
    python3 stok.py ekspor stok.csv
"""

import argparse
import csv
import json
import os
import sys
from datetime import datetime

BERKAS_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stok.json")


def muat_data(berkas=BERKAS_DATA):
    if not os.path.exists(berkas):
        return []
    try:
        with open(berkas, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        print(f"Peringatan: {berkas} rusak/tidak terbaca, mulai dari kosong.")
        return []
    return data if isinstance(data, list) else []


def simpan_data(data, berkas=BERKAS_DATA):
    with open(berkas, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def rupiah(nilai):
    return "Rp" + f"{nilai:,.0f}".replace(",", ".")


def cari_barang(data, nama):
    nama = nama.strip().lower()
    for barang in data:
        if barang["nama"].lower() == nama:
            return barang
    return None


def catat_riwayat(barang, jenis, jumlah):
    barang.setdefault("riwayat", []).append(
        {
            "waktu": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "jenis": jenis,
            "jumlah": jumlah,
            "stok_setelah": barang["stok"],
        }
    )


def tambah_barang(data, nama, stok, beli, jual, minimum, satuan="pcs"):
    if cari_barang(data, nama):
        raise ValueError(f"Barang '{nama}' sudah ada. Pakai perintah 'masuk' untuk menambah stok.")
    if stok < 0 or beli < 0 or jual < 0 or minimum < 0:
        raise ValueError("Stok, harga, dan stok minimum tidak boleh negatif.")
    barang = {
        "nama": nama.strip(),
        "stok": stok,
        "harga_beli": beli,
        "harga_jual": jual,
        "stok_minimum": minimum,
        "satuan": satuan,
        "riwayat": [],
    }
    catat_riwayat(barang, "awal", stok)
    data.append(barang)
    return barang


def ubah_stok(data, nama, jumlah, jenis):
    barang = cari_barang(data, nama)
    if barang is None:
        raise ValueError(f"Barang '{nama}' tidak ditemukan.")
    if jumlah <= 0:
        raise ValueError("Jumlah harus lebih dari 0.")
    if jenis == "keluar" and jumlah > barang["stok"]:
        raise ValueError(
            f"Stok '{barang['nama']}' hanya {barang['stok']} {barang['satuan']}, "
            f"tidak bisa keluar {jumlah}."
        )
    barang["stok"] += jumlah if jenis == "masuk" else -jumlah
    catat_riwayat(barang, jenis, jumlah)
    return barang


def status_stok(barang):
    if barang["stok"] == 0:
        return "HABIS"
    if barang["stok"] <= barang["stok_minimum"]:
        return "RENDAH"
    return "aman"


def tampilkan_daftar(data, hanya_rendah=False, kata_kunci=""):
    baris = []
    for barang in sorted(data, key=lambda b: b["nama"].lower()):
        if hanya_rendah and status_stok(barang) == "aman":
            continue
        if kata_kunci and kata_kunci.lower() not in barang["nama"].lower():
            continue
        baris.append(barang)
    if not baris:
        print("Tidak ada barang yang cocok.")
        return baris
    print(f"{'Nama':<28} {'Stok':>10} {'Harga jual':>14} {'Status':>8}")
    print("-" * 64)
    for b in baris:
        stok = f"{b['stok']} {b['satuan']}"
        print(f"{b['nama'][:28]:<28} {stok:>10} {rupiah(b['harga_jual']):>14} {status_stok(b):>8}")
    return baris


def laporan(data):
    if not data:
        print("Belum ada barang tercatat.")
        return
    total_jenis = len(data)
    total_unit = sum(b["stok"] for b in data)
    nilai_beli = sum(b["stok"] * b["harga_beli"] for b in data)
    nilai_jual = sum(b["stok"] * b["harga_jual"] for b in data)
    rendah = [b for b in data if status_stok(b) != "aman"]
    print("=== Laporan Persediaan ===")
    print(f"Jenis barang        : {total_jenis}")
    print(f"Total unit          : {total_unit}")
    print(f"Nilai stok (beli)   : {rupiah(nilai_beli)}")
    print(f"Nilai stok (jual)   : {rupiah(nilai_jual)}")
    print(f"Potensi laba kotor  : {rupiah(nilai_jual - nilai_beli)}")
    print(f"Perlu restok        : {len(rendah)} barang")
    for b in rendah:
        print(f"  - {b['nama']}: sisa {b['stok']} {b['satuan']} "
              f"(minimum {b['stok_minimum']}, {status_stok(b)})")


def ekspor_csv(data, berkas):
    with open(berkas, "w", newline="", encoding="utf-8") as f:
        penulis = csv.writer(f)
        penulis.writerow(["nama", "stok", "satuan", "harga_beli",
                          "harga_jual", "stok_minimum", "status"])
        for b in sorted(data, key=lambda x: x["nama"].lower()):
            penulis.writerow([b["nama"], b["stok"], b["satuan"], b["harga_beli"],
                              b["harga_jual"], b["stok_minimum"], status_stok(b)])
    print(f"Diekspor {len(data)} barang ke {berkas}")


def mode_interaktif(data, berkas):
    print("=== Pencatat Stok Barang ===")
    while True:
        print("\n1) Daftar barang   2) Tambah barang   3) Barang masuk")
        print("4) Barang keluar   5) Stok rendah     6) Laporan")
        print("7) Cari barang     0) Keluar")
        pilihan = input("Pilih menu: ").strip()
        try:
            if pilihan == "0":
                break
            elif pilihan == "1":
                tampilkan_daftar(data)
            elif pilihan == "2":
                nama = input("Nama barang: ")
                stok = int(input("Stok awal: ") or 0)
                beli = float(input("Harga beli: ") or 0)
                jual = float(input("Harga jual: ") or 0)
                minimum = int(input("Stok minimum (peringatan): ") or 0)
                satuan = input("Satuan [pcs]: ").strip() or "pcs"
                tambah_barang(data, nama, stok, beli, jual, minimum, satuan)
                simpan_data(data, berkas)
                print(f"'{nama}' ditambahkan.")
            elif pilihan in ("3", "4"):
                nama = input("Nama barang: ")
                jumlah = int(input("Jumlah: "))
                jenis = "masuk" if pilihan == "3" else "keluar"
                barang = ubah_stok(data, nama, jumlah, jenis)
                simpan_data(data, berkas)
                print(f"Stok '{barang['nama']}' sekarang {barang['stok']} {barang['satuan']}.")
            elif pilihan == "5":
                tampilkan_daftar(data, hanya_rendah=True)
            elif pilihan == "6":
                laporan(data)
            elif pilihan == "7":
                tampilkan_daftar(data, kata_kunci=input("Kata kunci: "))
            else:
                print("Menu tidak dikenal.")
        except (ValueError, EOFError) as e:
            print(f"Gagal: {e}" if str(e) else "Input dibatalkan.")
            if isinstance(e, EOFError):
                break


def main(argv=None):
    parser = argparse.ArgumentParser(description="Pencatat stok barang sederhana.")
    parser.add_argument("--data", default=BERKAS_DATA, help="berkas JSON penyimpan data")
    sub = parser.add_subparsers(dest="perintah")

    p = sub.add_parser("tambah", help="tambah barang baru")
    p.add_argument("nama")
    p.add_argument("--stok", type=int, default=0)
    p.add_argument("--beli", type=float, default=0)
    p.add_argument("--jual", type=float, default=0)
    p.add_argument("--minimum", type=int, default=0)
    p.add_argument("--satuan", default="pcs")

    for nama_perintah in ("masuk", "keluar"):
        p = sub.add_parser(nama_perintah, help=f"catat barang {nama_perintah}")
        p.add_argument("nama")
        p.add_argument("jumlah", type=int)

    sub.add_parser("daftar", help="lihat semua barang")
    sub.add_parser("rendah", help="lihat barang yang stoknya rendah/habis")
    sub.add_parser("laporan", help="ringkasan nilai persediaan")

    p = sub.add_parser("cari", help="cari barang dari kata kunci nama")
    p.add_argument("kata_kunci")

    p = sub.add_parser("hapus", help="hapus barang dari catatan")
    p.add_argument("nama")

    p = sub.add_parser("ekspor", help="ekspor daftar barang ke CSV")
    p.add_argument("berkas")

    args = parser.parse_args(argv)
    data = muat_data(args.data)

    if not args.perintah:
        mode_interaktif(data, args.data)
        return 0

    try:
        if args.perintah == "tambah":
            barang = tambah_barang(data, args.nama, args.stok, args.beli,
                                   args.jual, args.minimum, args.satuan)
            simpan_data(data, args.data)
            print(f"'{barang['nama']}' ditambahkan, stok {barang['stok']} {barang['satuan']}.")
        elif args.perintah in ("masuk", "keluar"):
            barang = ubah_stok(data, args.nama, args.jumlah, args.perintah)
            simpan_data(data, args.data)
            print(f"Stok '{barang['nama']}' sekarang {barang['stok']} {barang['satuan']} "
                  f"({status_stok(barang)}).")
        elif args.perintah == "daftar":
            tampilkan_daftar(data)
        elif args.perintah == "rendah":
            tampilkan_daftar(data, hanya_rendah=True)
        elif args.perintah == "laporan":
            laporan(data)
        elif args.perintah == "cari":
            tampilkan_daftar(data, kata_kunci=args.kata_kunci)
        elif args.perintah == "hapus":
            barang = cari_barang(data, args.nama)
            if barang is None:
                raise ValueError(f"Barang '{args.nama}' tidak ditemukan.")
            data.remove(barang)
            simpan_data(data, args.data)
            print(f"'{barang['nama']}' dihapus dari catatan.")
        elif args.perintah == "ekspor":
            ekspor_csv(data, args.berkas)
    except ValueError as e:
        print(f"Gagal: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
