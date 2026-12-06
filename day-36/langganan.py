#!/usr/bin/env python3
"""Pencatat Langganan Bulanan — Day 36 Daily Project 1.

Catat semua langganan berbayar di terminal: streaming, musik, game,
internet, dan lainnya. Pantau total biaya bulanan dan tahunan,
tanggal tagih berikutnya, dan dapatkan pengingat sebelum tagihan
jatuh tempo.

Fitur:

    - Tambah langganan dengan kategori, biaya, siklus tagihan
      (bulanan/tahunan), tanggal tagih pertama, dan catatan.
    - Daftar langganan lengkap dengan biaya bulanan yang disetarakan
      dan tanggal tagih berikutnya.
    - Total biaya per bulan dan per tahun (langganan aktif saja),
      lengkap dengan rincian per kategori.
    - Pengingat langganan yang tagihannya jatuh tempo dalam 7 hari,
      termasuk yang sudah lewat tanggal tagihnya.
    - Catat pembayaran: tanggal tagih berikutnya maju otomatis
      sesuai siklus (1 bulan atau 12 bulan), dan pembayaran
      tersimpan di riwayat.
    - Nonaktifkan langganan yang sedang tidak dipakai tanpa
      menghapusnya; aktifkan lagi kapan saja.
    - Statistik: langganan termahal, kategori termahal, rata-rata
      biaya, dan total yang sudah dibayarkan.
    - Hapus langganan beserta riwayat pembayarannya.

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

Cara menjalankan:

    python3 langganan.py
    python3 langganan.py tambah "Netflix" --kategori streaming --biaya 54000 --siklus bulanan --tagih 2026-12-10
    python3 langganan.py daftar
    python3 langganan.py total
    python3 langganan.py ingat
    python3 langganan.py bayar 1
    python3 langganan.py statistik

Data disimpan di `langganan.json` pada folder tempat program
dijalankan; berkas data itu milik pengguna, bukan bagian dari
proyek.
"""

import argparse
import calendar
import json
import os
import sys
from datetime import date, timedelta

DATA_FILE = "langganan.json"

KATEGORI = [
    "streaming",
    "musik",
    "game",
    "produktivitas",
    "internet",
    "penyimpanan",
    "berita",
    "lainnya",
]

SIKLUS = ["bulanan", "tahunan"]

# Batas kewajaran biaya satu kali tagihan, dipakai untuk validasi masukan.
MAKS_BIAYA = 100_000_000

# Pengingat menampilkan tagihan yang jatuh tempo dalam sekian hari.
HARI_INGAT = 7


def muat_data():
    """Muat data dari berkas JSON; kembalikan struktur kosong bila belum ada."""
    if not os.path.exists(DATA_FILE):
        return {"langganan": [], "riwayat": [], "berikutnya": 1}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as berkas:
            data = json.load(berkas)
    except (json.JSONDecodeError, OSError):
        print("Peringatan: berkas data rusak atau tidak bisa dibaca; memakai data kosong.")
        return {"langganan": [], "riwayat": [], "berikutnya": 1}
    data.setdefault("langganan", [])
    data.setdefault("riwayat", [])
    data.setdefault("berikutnya", 1)
    return data


def simpan_data(data):
    """Simpan data ke berkas JSON."""
    with open(DATA_FILE, "w", encoding="utf-8") as berkas:
        json.dump(data, berkas, ensure_ascii=False, indent=2)


def format_rupiah(nilai):
    """Format angka dengan pemisah ribuan titik."""
    return f"Rp{int(round(nilai)):,.0f}".replace(",", ".")


def parse_tanggal(teks, boleh_kosong=True):
    """Ubah teks YYYY-MM-DD menjadi date; kembalikan None bila kosong dan boleh."""
    if not teks:
        if boleh_kosong:
            return None
        raise ValueError("Tanggal wajib diisi.")
    try:
        tahun, bulan, hari = (int(bagian) for bagian in teks.split("-"))
        return date(tahun, bulan, hari)
    except (ValueError, TypeError):
        raise ValueError(f"Tanggal tidak valid: {teks} (pakai format YYYY-MM-DD).")


def tambah_bulan(tanggal, jumlah_bulan):
    """Geser tanggal maju sejumlah bulan; tanggal dijepit ke akhir bulan bila perlu.

    Contoh: 31 Januari + 1 bulan menjadi 28 Februari (bukan 31 Februari).
    """
    bulan_total = tanggal.month - 1 + jumlah_bulan
    tahun = tanggal.year + bulan_total // 12
    bulan = bulan_total % 12 + 1
    hari = min(tanggal.day, calendar.monthrange(tahun, bulan)[1])
    return date(tahun, bulan, hari)


def biaya_bulanan(langganan):
    """Biaya per bulan yang disetarakan: tagihan tahunan dibagi 12."""
    if langganan["siklus"] == "tahunan":
        return langganan["biaya"] / 12
    return float(langganan["biaya"])


def biaya_tahunan(langganan):
    """Biaya per tahun yang disetarakan: tagihan bulanan dikali 12."""
    if langganan["siklus"] == "bulanan":
        return langganan["biaya"] * 12
    return float(langganan["biaya"])


def cari_langganan(data, kunci):
    """Cari langganan berdasarkan id (angka) atau nama (teks, tak peka huruf)."""
    kunci_teks = str(kunci).strip()
    if kunci_teks.isdigit():
        for langganan in data["langganan"]:
            if langganan["id"] == int(kunci_teks):
                return langganan
    cocok = [l for l in data["langganan"] if l["nama"].lower() == kunci_teks.lower()]
    if len(cocok) == 1:
        return cocok[0]
    if len(cocok) > 1:
        print(f"Nama '{kunci}' cocok dengan beberapa langganan; pakai nomor id.")
        return None
    return None


def tambah_langganan(data, nama, kategori, biaya, siklus, tagih, catatan=""):
    """Tambah langganan baru; kembalikan langganan yang dibuat."""
    nama = nama.strip()
    if not nama:
        raise ValueError("Nama langganan tidak boleh kosong.")
    if any(l["nama"].lower() == nama.lower() for l in data["langganan"]):
        raise ValueError(f"Langganan '{nama}' sudah ada.")
    if kategori not in KATEGORI:
        raise ValueError(f"Kategori tidak dikenal: {kategori} (lihat --daftar kategori).")
    if siklus not in SIKLUS:
        raise ValueError(f"Siklus harus 'bulanan' atau 'tahunan', dapat '{siklus}'.")
    if biaya < 1 or biaya > MAKS_BIAYA:
        raise ValueError(f"Biaya harus 1-{format_rupiah(MAKS_BIAYA)} per tagihan, dapat {biaya}.")
    if tagih is None:
        raise ValueError("Tanggal tagih pertama wajib diisi (YYYY-MM-DD).")
    langganan = {
        "id": data["berikutnya"],
        "nama": nama,
        "kategori": kategori,
        "biaya": biaya,
        "siklus": siklus,
        "tagih_berikutnya": tagih.isoformat(),
        "aktif": True,
        "catatan": catatan.strip(),
    }
    data["langganan"].append(langganan)
    data["berikutnya"] += 1
    simpan_data(data)
    return langganan


def bayar_langganan(data, kunci, tanggal=None):
    """Catat pembayaran dan majukan tanggal tagih berikutnya sesuai siklus.

    Tanggal tagih dimajukan 1 bulan (siklus bulanan) atau 12 bulan
    (siklus tahunan), berulang sampai jatuh di masa depan, supaya
    tagihan yang telat dibayar tidak tertinggal di masa lalu.
    Kembalikan (langganan, tanggal bayar, tanggal tagih berikutnya).
    """
    langganan = cari_langganan(data, kunci)
    if langganan is None:
        raise ValueError(f"Langganan tidak ditemukan: {kunci}")
    if not langganan["aktif"]:
        raise ValueError(f"Langganan '{langganan['nama']}' sedang nonaktif; aktifkan dulu sebelum membayar.")
    tanggal_bayar = tanggal or date.today()
    if tanggal_bayar > date.today():
        raise ValueError("Tanggal bayar tidak boleh di masa depan.")
    langkah = 1 if langganan["siklus"] == "bulanan" else 12
    berikutnya = parse_tanggal(langganan["tagih_berikutnya"], boleh_kosong=False)
    berikutnya = tambah_bulan(berikutnya, langkah)
    while berikutnya <= date.today():
        berikutnya = tambah_bulan(berikutnya, langkah)
    langganan["tagih_berikutnya"] = berikutnya.isoformat()
    data["riwayat"].append(
        {
            "langganan_id": langganan["id"],
            "tanggal": tanggal_bayar.isoformat(),
            "jumlah": langganan["biaya"],
        }
    )
    simpan_data(data)
    return langganan, tanggal_bayar, berikutnya


def tampilkan_daftar(data, kategori=None, hanya_aktif=False):
    """Tampilkan daftar langganan beserta biaya setara per bulan dan tagih berikutnya."""
    daftar = data["langganan"]
    if kategori:
        daftar = [l for l in daftar if l["kategori"] == kategori]
    if hanya_aktif:
        daftar = [l for l in daftar if l["aktif"]]
    if not daftar:
        if data["langganan"]:
            print("Tidak ada langganan yang cocok dengan filter itu.")
        else:
            print("Belum ada langganan. Tambah dulu dengan perintah 'tambah'.")
        return
    print(
        f"{'ID':<4} {'Nama':<20} {'Kategori':<14} {'Biaya':<18} "
        f"{'Setara/bln':<14} {'Tagih berikut':<13} {'Status':<9}"
    )
    print("-" * 98)
    for l in sorted(daftar, key=lambda x: parse_tanggal(x["tagih_berikutnya"])):
        biaya_teks = f"{format_rupiah(l['biaya'])}/{l['siklus'][:3]}"
        status = "Aktif" if l["aktif"] else "Nonaktif"
        print(
            f"{l['id']:<4} {l['nama']:<20} {l['kategori']:<14} {biaya_teks:<18} "
            f"{format_rupiah(biaya_bulanan(l)):<14} {l['tagih_berikutnya']:<13} {status:<9}"
        )
        if l["catatan"]:
            print(f"     Catatan: {l['catatan']}")


def tampilkan_total(data):
    """Tampilkan total biaya langganan aktif per bulan dan per tahun."""
    aktif = [l for l in data["langganan"] if l["aktif"]]
    if not aktif:
        print("Belum ada langganan aktif. Tambah dulu dengan perintah 'tambah'.")
        return
    total_bulan = sum(biaya_bulanan(l) for l in aktif)
    total_tahun = sum(biaya_tahunan(l) for l in aktif)
    print("=== Total Biaya Langganan (aktif) ===")
    print(f"Jumlah langganan : {len(aktif)}")
    print(f"Per bulan        : {format_rupiah(total_bulan)}")
    print(f"Per tahun        : {format_rupiah(total_tahun)}")
    print()
    print("Rincian per kategori (per bulan):")
    per_kategori = {}
    for l in aktif:
        per_kategori[l["kategori"]] = per_kategori.get(l["kategori"], 0) + biaya_bulanan(l)
    for kategori, jumlah in sorted(per_kategori.items(), key=lambda x: -x[1]):
        print(f"  {kategori:<14} {format_rupiah(jumlah)}")


def tampilkan_ingat(data, hari=HARI_INGAT):
    """Pengingat tagihan yang jatuh tempo dalam `hari` ke depan (atau sudah lewat)."""
    aktif = [l for l in data["langganan"] if l["aktif"]]
    if not aktif:
        print("Belum ada langganan aktif. Tambah dulu dengan perintah 'tambah'.")
        return
    hari_ini = date.today()
    jatuh_tempo = []
    for l in aktif:
        selisih = (parse_tanggal(l["tagih_berikutnya"]) - hari_ini).days
        if selisih <= hari:
            jatuh_tempo.append((selisih, l))
    if not jatuh_tempo:
        print(f"Tidak ada tagihan yang jatuh tempo dalam {hari} hari ke depan. Aman!")
        return
    jatuh_tempo.sort(key=lambda x: x[0])
    for selisih, l in jatuh_tempo:
        if selisih < 0:
            kapan = f"sudah lewat {-selisih} hari"
        elif selisih == 0:
            kapan = "jatuh tempo hari ini"
        elif selisih == 1:
            kapan = "jatuh tempo besok"
        else:
            kapan = f"jatuh tempo dalam {selisih} hari"
        print(
            f"{l['nama']} ({l['kategori']}): {format_rupiah(l['biaya'])} "
            f"({l['siklus']}), tagih {l['tagih_berikutnya']} — {kapan}."
        )


def tampilkan_statistik(data):
    """Tampilkan ringkasan statistik langganan."""
    if not data["langganan"]:
        print("Belum ada langganan. Tambah dulu dengan perintah 'tambah'.")
        return
    aktif = [l for l in data["langganan"] if l["aktif"]]
    nonaktif = [l for l in data["langganan"] if not l["aktif"]]
    total_bulan = sum(biaya_bulanan(l) for l in aktif)
    total_tahun = sum(biaya_tahunan(l) for l in aktif)
    total_dibayar = sum(r["jumlah"] for r in data["riwayat"])

    print("=== Statistik Langganan ===")
    print(f"Total langganan  : {len(data['langganan'])} ({len(aktif)} aktif, {len(nonaktif)} nonaktif)")
    print(f"Total per bulan  : {format_rupiah(total_bulan)}")
    print(f"Total per tahun  : {format_rupiah(total_tahun)}")
    if aktif:
        termahal = max(aktif, key=biaya_bulanan)
        print(
            f"Termahal         : {termahal['nama']} "
            f"({format_rupiah(biaya_bulanan(termahal))}/bulan)"
        )
        rata_rata = total_bulan / len(aktif)
        print(f"Rata-rata        : {format_rupiah(rata_rata)}/bulan per langganan")
        per_kategori = {}
        for l in aktif:
            per_kategori[l["kategori"]] = per_kategori.get(l["kategori"], 0) + biaya_bulanan(l)
        kategori_termahal = max(per_kategori, key=per_kategori.get)
        print(
            f"Kategori termahal: {kategori_termahal} "
            f"({format_rupiah(per_kategori[kategori_termahal])}/bulan)"
        )
    print(f"Pembayaran tercatat: {len(data['riwayat'])} kali, total {format_rupiah(total_dibayar)}")


def ubah_status(data, kunci, aktif):
    """Aktifkan atau nonaktifkan sebuah langganan; kembalikan True bila berhasil."""
    langganan = cari_langganan(data, kunci)
    if langganan is None:
        print(f"Langganan tidak ditemukan: {kunci}")
        return False
    langganan["aktif"] = aktif
    simpan_data(data)
    status = "diaktifkan" if aktif else "dinonaktifkan"
    print(f"Langganan '{langganan['nama']}' {status}.")
    return True


def hapus_langganan(data, kunci):
    """Hapus langganan beserta riwayat pembayarannya; kembalikan True bila berhasil."""
    langganan = cari_langganan(data, kunci)
    if langganan is None:
        print(f"Langganan tidak ditemukan: {kunci}")
        return False
    data["langganan"] = [l for l in data["langganan"] if l["id"] != langganan["id"]]
    jumlah_riwayat = len([r for r in data["riwayat"] if r["langganan_id"] == langganan["id"]])
    data["riwayat"] = [r for r in data["riwayat"] if r["langganan_id"] != langganan["id"]]
    simpan_data(data)
    print(f"Langganan '{langganan['nama']}' dihapus beserta {jumlah_riwayat} riwayat pembayarannya.")
    return True


def tambah_contoh(data):
    """Tambah 6 langganan contoh dengan tanggal tagih beberapa hari ke depan."""
    hari_ini = date.today()
    contoh = [
        ("Netflix", "streaming", 54000, "bulanan", hari_ini + timedelta(days=4), "Paket Basic."),
        ("Spotify", "musik", 54990, "bulanan", hari_ini + timedelta(days=9), "Paket Premium."),
        ("Google One", "penyimpanan", 26900, "bulanan", hari_ini + timedelta(days=2), "100 GB."),
        ("Canva Pro", "produktivitas", 769000, "tahunan", hari_ini + timedelta(days=25), "Dibayar setahun sekali."),
        ("IndiHome", "internet", 350000, "bulanan", hari_ini + timedelta(days=6), "Paket 50 Mbps."),
        ("PlayStation Plus", "game", 45000, "bulanan", hari_ini + timedelta(days=12), "Essential."),
    ]
    ditambah = 0
    for nama, kategori, biaya, siklus, tagih, catatan in contoh:
        if any(l["nama"].lower() == nama.lower() for l in data["langganan"]):
            continue
        tambah_langganan(data, nama, kategori, biaya, siklus, tagih, catatan)
        ditambah += 1
    print(f"{ditambah} langganan contoh ditambahkan (yang sudah ada dilewati).")
    print("Lihat pengingat tagihan dengan: python3 langganan.py ingat")


def menu_interaktif():
    """Mode interaktif berbasis menu angka."""
    data = muat_data()
    while True:
        print()
        print("=== Pencatat Langganan Bulanan ===")
        print("1. Tambah langganan")
        print("2. Daftar langganan")
        print("3. Total biaya")
        print("4. Pengingat tagihan")
        print("5. Catat pembayaran")
        print("6. Statistik")
        print("7. Nonaktifkan langganan")
        print("8. Aktifkan langganan")
        print("9. Tambah langganan contoh")
        print("10. Hapus langganan")
        print("0. Keluar")
        pilihan = input("Pilih menu (0-10): ").strip()
        try:
            if pilihan == "0":
                print("Sampai jumpa!")
                break
            elif pilihan == "1":
                nama = input("Nama langganan: ").strip()
                print("Kategori:", ", ".join(KATEGORI))
                kategori = input("Kategori: ").strip().lower() or "lainnya"
                biaya_teks = input("Biaya per tagihan (Rp, angka saja): ").strip()
                biaya = int(biaya_teks.replace(".", "").replace(",", ""))
                siklus = input("Siklus (bulanan/tahunan): ").strip().lower() or "bulanan"
                tagih_teks = input("Tanggal tagih pertama (YYYY-MM-DD): ").strip()
                catatan = input("Catatan (boleh kosong): ").strip()
                langganan = tambah_langganan(
                    data, nama, kategori, biaya, siklus,
                    parse_tanggal(tagih_teks, boleh_kosong=False), catatan,
                )
                print(
                    f"Langganan '{langganan['nama']}' ditambahkan (id {langganan['id']}, "
                    f"{format_rupiah(biaya)}/{siklus})."
                )
            elif pilihan == "2":
                tampilkan_daftar(data)
            elif pilihan == "3":
                tampilkan_total(data)
            elif pilihan == "4":
                tampilkan_ingat(data)
            elif pilihan == "5":
                if not data["langganan"]:
                    print("Belum ada langganan. Tambah dulu lewat menu 1.")
                    continue
                tampilkan_daftar(data, hanya_aktif=True)
                kunci = input("Langganan yang dibayar (id atau nama): ").strip()
                langganan, tanggal_bayar, berikutnya = bayar_langganan(data, kunci)
                print(
                    f"Pembayaran {langganan['nama']} {format_rupiah(langganan['biaya'])} "
                    f"pada {tanggal_bayar.isoformat()} tercatat. "
                    f"Tagih berikutnya: {berikutnya.isoformat()}."
                )
            elif pilihan == "6":
                tampilkan_statistik(data)
            elif pilihan == "7":
                tampilkan_daftar(data, hanya_aktif=True)
                kunci = input("Langganan yang dinonaktifkan (id atau nama): ").strip()
                ubah_status(data, kunci, False)
            elif pilihan == "8":
                tampilkan_daftar(data)
                kunci = input("Langganan yang diaktifkan (id atau nama): ").strip()
                ubah_status(data, kunci, True)
            elif pilihan == "9":
                tambah_contoh(data)
            elif pilihan == "10":
                tampilkan_daftar(data)
                kunci = input("Langganan yang dihapus (id atau nama): ").strip()
                yakin = input(f"Hapus '{kunci}' beserta riwayat pembayarannya? (y/tidak): ").strip().lower()
                if yakin == "y":
                    hapus_langganan(data, kunci)
            else:
                print("Pilihan tidak dikenal, pilih 0-10.")
        except ValueError as err:
            print(f"Terjadi kesalahan: {err}")
        except (EOFError, KeyboardInterrupt):
            print("\nSampai jumpa!")
            break


def buat_parser():
    """Bangun parser argumen baris perintah."""
    parser = argparse.ArgumentParser(
        description="Pencatat Langganan Bulanan — catat langganan berbayar di terminal."
    )
    sub = parser.add_subparsers(dest="perintah")

    p_tambah = sub.add_parser("tambah", help="Tambah langganan baru.")
    p_tambah.add_argument("nama", help="Nama langganan, misal \"Netflix\".")
    p_tambah.add_argument("--kategori", default="lainnya", choices=KATEGORI,
                          help="Kategori langganan (default: lainnya).")
    p_tambah.add_argument("--biaya", type=int, required=True,
                          help="Biaya per tagihan dalam rupiah, misal 54000.")
    p_tambah.add_argument("--siklus", default="bulanan", choices=SIKLUS,
                          help="Siklus tagihan: bulanan atau tahunan (default: bulanan).")
    p_tambah.add_argument("--tagih", required=True,
                          help="Tanggal tagih pertama (YYYY-MM-DD).")
    p_tambah.add_argument("--catatan", default="", help="Catatan langganan.")

    p_daftar = sub.add_parser("daftar", help="Tampilkan daftar langganan.")
    p_daftar.add_argument("--kategori", default=None, choices=KATEGORI,
                          help="Tampilkan hanya kategori tertentu.")
    p_daftar.add_argument("--aktif", action="store_true",
                          help="Tampilkan hanya langganan yang aktif.")

    sub.add_parser("total", help="Tampilkan total biaya per bulan dan per tahun.")

    p_ingat = sub.add_parser("ingat", help="Pengingat tagihan yang segera jatuh tempo.")
    p_ingat.add_argument("--hari", type=int, default=HARI_INGAT,
                         help=f"Jarak hari pengingat (default: {HARI_INGAT}).")

    p_bayar = sub.add_parser("bayar", help="Catat pembayaran dan majukan tanggal tagih.")
    p_bayar.add_argument("langganan", help="Id atau nama langganan.")
    p_bayar.add_argument("--tanggal", default=None,
                         help="Tanggal bayar (YYYY-MM-DD, default: hari ini).")

    sub.add_parser("statistik", help="Tampilkan statistik langganan.")
    sub.add_parser("contoh", help="Tambah 6 langganan contoh.")

    p_nonaktif = sub.add_parser("nonaktif", help="Nonaktifkan langganan.")
    p_nonaktif.add_argument("langganan", help="Id atau nama langganan.")

    p_aktifkan = sub.add_parser("aktifkan", help="Aktifkan kembali langganan.")
    p_aktifkan.add_argument("langganan", help="Id atau nama langganan.")

    p_hapus = sub.add_parser("hapus", help="Hapus langganan beserta riwayat pembayarannya.")
    p_hapus.add_argument("langganan", help="Id atau nama langganan.")
    p_hapus.add_argument("--ya", action="store_true", help="Konfirmasi hapus tanpa ditanya.")

    parser.add_argument("--daftar", action="store_true",
                        help="Tampilkan daftar perintah dan kategori.")
    return parser


def tampilkan_daftar_perintah():
    """Tampilkan ringkasan semua perintah yang tersedia."""
    print("Perintah yang tersedia:")
    print("  tambah \"Nama\" --kategori streaming --biaya 54000 --siklus bulanan --tagih 2026-12-10")
    print("         Tambah langganan baru")
    print("  daftar [--kategori musik] [--aktif]    Daftar langganan + tagih berikut")
    print("  total                                  Total biaya per bulan/tahun")
    print("  ingat [--hari 7]                       Pengingat tagihan jatuh tempo")
    print("  bayar 1 [--tanggal 2026-12-06]         Catat pembayaran, majukan tagih")
    print("  statistik                              Statistik langganan")
    print("  contoh                                 Tambah 6 langganan contoh")
    print("  nonaktif 1                             Nonaktifkan langganan")
    print("  aktifkan 1                             Aktifkan kembali langganan")
    print("  hapus 1 --ya                           Hapus langganan + riwayatnya")
    print()
    print("Kategori:", ", ".join(KATEGORI))
    print("Siklus: bulanan (tagih tiap 1 bulan) atau tahunan (tagih tiap 12 bulan).")


def main(argv=None):
    parser = buat_parser()
    args = parser.parse_args(argv)

    if args.daftar:
        tampilkan_daftar_perintah()
        return 0

    if args.perintah is None:
        menu_interaktif()
        return 0

    data = muat_data()
    try:
        if args.perintah == "tambah":
            langganan = tambah_langganan(
                data, args.nama, args.kategori, args.biaya, args.siklus,
                parse_tanggal(args.tagih, boleh_kosong=False), args.catatan,
            )
            print(
                f"Langganan '{langganan['nama']}' ditambahkan (id {langganan['id']}, "
                f"{format_rupiah(langganan['biaya'])}/{langganan['siklus']}, "
                f"tagih {langganan['tagih_berikutnya']})."
            )
        elif args.perintah == "daftar":
            tampilkan_daftar(data, args.kategori, args.aktif)
        elif args.perintah == "total":
            tampilkan_total(data)
        elif args.perintah == "ingat":
            if args.hari < 0:
                raise ValueError("Jarak hari pengingat tidak boleh negatif.")
            tampilkan_ingat(data, args.hari)
        elif args.perintah == "bayar":
            tanggal = parse_tanggal(args.tanggal) if args.tanggal else None
            langganan, tanggal_bayar, berikutnya = bayar_langganan(data, args.langganan, tanggal)
            print(
                f"Pembayaran {langganan['nama']} {format_rupiah(langganan['biaya'])} "
                f"pada {tanggal_bayar.isoformat()} tercatat. "
                f"Tagih berikutnya: {berikutnya.isoformat()}."
            )
        elif args.perintah == "statistik":
            tampilkan_statistik(data)
        elif args.perintah == "contoh":
            tambah_contoh(data)
        elif args.perintah == "nonaktif":
            ubah_status(data, args.langganan, False)
        elif args.perintah == "aktifkan":
            ubah_status(data, args.langganan, True)
        elif args.perintah == "hapus":
            if not args.ya:
                yakin = input("Hapus langganan beserta riwayat pembayarannya? (y/tidak): ").strip().lower()
                if yakin != "y":
                    print("Dibatalkan.")
                    return 0
            hapus_langganan(data, args.langganan)
    except ValueError as err:
        print(f"Terjadi kesalahan: {err}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
