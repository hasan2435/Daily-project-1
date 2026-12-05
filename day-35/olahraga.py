#!/usr/bin/env python3
"""Pencatat Jadwal Olahraga — Day 35 Daily Project 1.

Catat latihan dan sesi olahraga di terminal: tambah latihan dengan
kategori ototnya, catat tiap set (repetisi x beban), pantau rekor
pribadi (PR) tiap latihan, dan lihat statistik — total volume,
streak hari latihan, dan ringkasan mingguan.

Fitur:

    - Tambah latihan dengan kategori otot (dada, punggung, kaki,
      bahu, lengan, perut, kardio, lainnya) dan catatan.
    - Catat sesi latihan: pilih latihan, masukkan set demi set
      dalam format `repetisixbeban` (misal `10x20`), tanggal
      otomatis hari ini atau tanggal lain.
    - Daftar latihan lengkap dengan PR (beban terberat) tiap latihan.
    - Daftar sesi, filter per latihan atau per tanggal.
    - Statistik: total sesi, total volume (repetisi x beban),
      streak hari latihan beruntun, latihan terfavorit, dan
      ringkasan 7 hari terakhir.
    - Pengingat latihan yang belum dilakukan minggu ini berdasarkan
      target mingguan tiap latihan.
    - Hapus latihan atau sesi tertentu.

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

Cara menjalankan:

    python3 olahraga.py
    python3 olahraga.py tambah "Bench Press" --kategori dada
    python3 olahraga.py catat 1 --set 10x20,8x25,6x30
    python3 olahraga.py catat "Squat" --set 12x40,10x50 --tanggal 2026-12-04
    python3 olahraga.py daftar
    python3 olahraga.py sesi
    python3 olahraga.py pr 1
    python3 olahraga.py statistik
    python3 olahraga.py ingat

Data disimpan di `olahraga.json` pada folder tempat program
dijalankan; berkas data itu milik pengguna, bukan bagian dari
proyek.
"""

import argparse
import json
import os
import sys
from datetime import date, timedelta

DATA_FILE = "olahraga.json"

KATEGORI = [
    "dada",
    "punggung",
    "kaki",
    "bahu",
    "lengan",
    "perut",
    "kardio",
    "lainnya",
]

# Volume set yang wajar, dipakai untuk validasi masukan.
MAKS_REPETISI = 200
MAKS_BEBAN_KG = 1000


def muat_data():
    """Muat data dari berkas JSON; kembalikan struktur kosong bila belum ada."""
    if not os.path.exists(DATA_FILE):
        return {"latihan": [], "sesi": [], "berikutnya_latihan": 1, "berikutnya_sesi": 1}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as berkas:
            data = json.load(berkas)
    except (json.JSONDecodeError, OSError):
        print("Peringatan: berkas data rusak atau tidak bisa dibaca; memakai data kosong.")
        return {"latihan": [], "sesi": [], "berikutnya_latihan": 1, "berikutnya_sesi": 1}
    data.setdefault("latihan", [])
    data.setdefault("sesi", [])
    data.setdefault("berikutnya_latihan", 1)
    data.setdefault("berikutnya_sesi", 1)
    return data


def simpan_data(data):
    """Simpan data ke berkas JSON."""
    with open(DATA_FILE, "w", encoding="utf-8") as berkas:
        json.dump(data, berkas, ensure_ascii=False, indent=2)


def format_angka(nilai):
    """Format angka: hilangkan .0 bila bilangan bulat."""
    if float(nilai).is_integer():
        return str(int(nilai))
    return f"{nilai:g}"


def format_rupiah(nilai):
    """Format angka dengan pemisah ribuan titik."""
    return f"{nilai:,.0f}".replace(",", ".")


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


def parse_set(teks):
    """Ubah teks set `repxbeban` dipisah koma menjadi daftar dict.

    Contoh: "10x20,8x25,6x30" -> [{"repetisi": 10, "beban": 20}, ...]
    Beban 0 berarti latihan tanpa beban (bodyweight / kardio).
    """
    hasil = []
    for bagian in teks.split(","):
        bagian = bagian.strip().lower()
        if not bagian:
            continue
        if "x" not in bagian:
            raise ValueError(
                f"Format set tidak valid: '{bagian}' (pakai repetisi x beban, contoh 10x20)."
            )
        rep_teks, beban_teks = bagian.split("x", 1)
        try:
            repetisi = int(rep_teks.strip())
            beban = float(beban_teks.strip())
        except ValueError:
            raise ValueError(f"Set tidak valid: '{bagian}' (repetisi dan beban harus angka).")
        if repetisi < 1 or repetisi > MAKS_REPETISI:
            raise ValueError(f"Repetisi harus 1-{MAKS_REPETISI}, dapat {repetisi}.")
        if beban < 0 or beban > MAKS_BEBAN_KG:
            raise ValueError(f"Beban harus 0-{MAKS_BEBAN_KG} kg, dapat {beban}.")
        hasil.append({"repetisi": repetisi, "beban": beban})
    if not hasil:
        raise ValueError("Tidak ada set yang valid. Contoh: --set 10x20,8x25,6x30")
    return hasil


def cari_latihan(data, kunci):
    """Cari latihan berdasarkan id (angka) atau nama (teks, tak peka huruf)."""
    kunci_teks = str(kunci).strip()
    if kunci_teks.isdigit():
        for latihan in data["latihan"]:
            if latihan["id"] == int(kunci_teks):
                return latihan
    cocok = [l for l in data["latihan"] if l["nama"].lower() == kunci_teks.lower()]
    if len(cocok) == 1:
        return cocok[0]
    if len(cocok) > 1:
        print(f"Nama '{kunci}' cocok dengan beberapa latihan; pakai nomor id.")
        return None
    return None


def volume_set(daftar_set):
    """Total volume satu sesi: jumlah repetisi x beban tiap set."""
    return sum(s["repetisi"] * s["beban"] for s in daftar_set)


def pr_latihan(data, id_latihan):
    """Rekor pribadi (beban terberat dalam satu set) untuk sebuah latihan."""
    pr = None
    for sesi in data["sesi"]:
        if sesi["latihan_id"] != id_latihan:
            continue
        for s in sesi["set"]:
            if pr is None or s["beban"] > pr["beban"]:
                pr = {"beban": s["beban"], "repetisi": s["repetisi"], "tanggal": sesi["tanggal"]}
    return pr


def total_repetisi_latihan(data, id_latihan):
    """Jumlah total repetisi yang pernah dicatat untuk sebuah latihan."""
    total = 0
    for sesi in data["sesi"]:
        if sesi["latihan_id"] == id_latihan:
            total += sum(s["repetisi"] for s in sesi["set"])
    return total


def tambah_latihan(data, nama, kategori, target=0, catatan=""):
    """Tambah latihan baru; kembalikan latihan yang dibuat."""
    nama = nama.strip()
    if not nama:
        raise ValueError("Nama latihan tidak boleh kosong.")
    if any(l["nama"].lower() == nama.lower() for l in data["latihan"]):
        raise ValueError(f"Latihan '{nama}' sudah ada.")
    if kategori not in KATEGORI:
        raise ValueError(f"Kategori tidak dikenal: {kategori} (lihat --daftar kategori).")
    if target < 0 or target > 7:
        raise ValueError("Target mingguan harus 0-7 kali per minggu (0 = tanpa target).")
    latihan = {
        "id": data["berikutnya_latihan"],
        "nama": nama,
        "kategori": kategori,
        "target_mingguan": target,
        "catatan": catatan.strip(),
    }
    data["latihan"].append(latihan)
    data["berikutnya_latihan"] += 1
    simpan_data(data)
    return latihan


def catat_sesi(data, kunci_latihan, daftar_set, tanggal=None, catatan=""):
    """Catat satu sesi latihan; kembalikan sesi yang dibuat."""
    latihan = cari_latihan(data, kunci_latihan)
    if latihan is None:
        raise ValueError(f"Latihan tidak ditemukan: {kunci_latihan}")
    tanggal_sesi = tanggal or date.today()
    if tanggal_sesi > date.today():
        raise ValueError("Tanggal sesi tidak boleh di masa depan.")
    sesi = {
        "id": data["berikutnya_sesi"],
        "latihan_id": latihan["id"],
        "tanggal": tanggal_sesi.isoformat(),
        "set": daftar_set,
        "catatan": catatan.strip(),
    }
    data["sesi"].append(sesi)
    data["berikutnya_sesi"] += 1
    simpan_data(data)
    return latihan, sesi


def tampilkan_latihan(data, kategori=None):
    """Tampilkan daftar latihan beserta PR dan total repetisinya."""
    daftar = data["latihan"]
    if kategori:
        daftar = [l for l in daftar if l["kategori"] == kategori]
    if not daftar:
        if data["latihan"]:
            print(f"Tidak ada latihan kategori '{kategori}'.")
        else:
            print("Belum ada latihan. Tambah dulu dengan perintah 'tambah'.")
        return
    print(f"{'ID':<4} {'Nama':<24} {'Kategori':<10} {'Target/mgg':<11} {'PR':<18} {'Total Rep':<10}")
    print("-" * 82)
    for l in daftar:
        pr = pr_latihan(data, l["id"])
        pr_teks = (
            f"{format_angka(pr['beban'])} kg x {pr['repetisi']} ({pr['tanggal']})"
            if pr
            else "-"
        )
        target = f"{l['target_mingguan']}x" if l["target_mingguan"] else "-"
        print(
            f"{l['id']:<4} {l['nama']:<24} {l['kategori']:<10} {target:<11} "
            f"{pr_teks:<18} {format_rupiah(total_repetisi_latihan(data, l['id'])):<10}"
        )
        if l["catatan"]:
            print(f"     Catatan: {l['catatan']}")


def tampilkan_sesi(data, kunci_latihan=None, tanggal=None, jumlah=None):
    """Tampilkan daftar sesi, terbaru dulu; bisa difilter per latihan/tanggal."""
    daftar = sorted(data["sesi"], key=lambda s: (s["tanggal"], s["id"]), reverse=True)
    if kunci_latihan is not None:
        latihan = cari_latihan(data, kunci_latihan)
        if latihan is None:
            print(f"Latihan tidak ditemukan: {kunci_latihan}")
            return
        daftar = [s for s in daftar if s["latihan_id"] == latihan["id"]]
        print(f"Sesi latihan: {latihan['nama']}")
    if tanggal is not None:
        daftar = [s for s in daftar if s["tanggal"] == tanggal.isoformat()]
        print(f"Sesi tanggal: {tanggal.isoformat()}")
    if jumlah:
        daftar = daftar[:jumlah]
    if not daftar:
        print("Belum ada sesi latihan yang cocok.")
        return
    nama_latihan = {l["id"]: l["nama"] for l in data["latihan"]}
    for s in daftar:
        set_teks = ", ".join(
            f"{x['repetisi']}x{format_angka(x['beban'])}" for x in s["set"]
        )
        print(
            f"#{s['id']} {s['tanggal']} — {nama_latihan.get(s['latihan_id'], '?')} "
            f"[{set_teks}] (volume {format_rupiah(volume_set(s['set']))} kg)"
        )
        if s["catatan"]:
            print(f"    Catatan: {s['catatan']}")


def tampilkan_pr(data, kunci_latihan=None):
    """Tampilkan rekor pribadi tiap latihan, atau satu latihan tertentu."""
    daftar = data["latihan"]
    if kunci_latihan is not None:
        latihan = cari_latihan(data, kunci_latihan)
        if latihan is None:
            print(f"Latihan tidak ditemukan: {kunci_latihan}")
            return
        daftar = [latihan]
    if not daftar:
        print("Belum ada latihan. Tambah dulu dengan perintah 'tambah'.")
        return
    for l in daftar:
        pr = pr_latihan(data, l["id"])
        if pr:
            print(
                f"{l['nama']}: PR {format_angka(pr['beban'])} kg x {pr['repetisi']} repetisi "
                f"pada {pr['tanggal']}"
            )
        else:
            print(f"{l['nama']}: belum ada sesi tercatat.")


def hitung_streak(data):
    """Jumlah hari latihan beruntun sampai hari ini (atau kemarin bila hari ini belum latihan)."""
    tanggal_latihan = sorted({s["tanggal"] for s in data["sesi"]}, reverse=True)
    if not tanggal_latihan:
        return 0
    tanggal_set = {parse_tanggal(t) for t in tanggal_latihan}
    hari_ini = date.today()
    # Streak dihitung dari hari latihan terakhir bila masih dalam 1 hari.
    mulai = hari_ini if hari_ini in tanggal_set else hari_ini - timedelta(days=1)
    if mulai not in tanggal_set:
        return 0
    streak = 0
    hari = mulai
    while hari in tanggal_set:
        streak += 1
        hari -= timedelta(days=1)
    return streak


def tampilkan_statistik(data):
    """Tampilkan ringkasan statistik latihan."""
    if not data["sesi"]:
        print("Belum ada sesi latihan. Catat sesi pertamamu dengan perintah 'catat'.")
        return
    total_sesi = len(data["sesi"])
    total_set = sum(len(s["set"]) for s in data["sesi"])
    total_rep = sum(x["repetisi"] for s in data["sesi"] for x in s["set"])
    total_volume = sum(volume_set(s["set"]) for s in data["sesi"])
    tanggal_latihan = sorted({s["tanggal"] for s in data["sesi"]})
    hari_latihan = len(tanggal_latihan)

    # Latihan yang paling sering dilakukan.
    hitung = {}
    for s in data["sesi"]:
        hitung[s["latihan_id"]] = hitung.get(s["latihan_id"], 0) + 1
    id_teratas = max(hitung, key=hitung.get)
    nama_latihan = {l["id"]: l["nama"] for l in data["latihan"]}
    terfavorit = nama_latihan.get(id_teratas, "?")

    # Ringkasan 7 hari terakhir.
    seminggu_lalu = date.today() - timedelta(days=6)
    sesi_minggu = [
        s for s in data["sesi"] if parse_tanggal(s["tanggal"]) >= seminggu_lalu
    ]
    volume_minggu = sum(volume_set(s["set"]) for s in sesi_minggu)

    print("=== Statistik Olahraga ===")
    print(f"Total sesi latihan : {total_sesi}")
    print(f"Total set          : {total_set}")
    print(f"Total repetisi     : {format_rupiah(total_rep)}")
    print(f"Total volume       : {format_rupiah(total_volume)} kg")
    print(f"Hari latihan       : {hari_latihan} hari (sejak {tanggal_latihan[0]})")
    print(f"Streak saat ini    : {hitung_streak(data)} hari beruntun")
    print(f"Latihan terfavorit : {terfavorit} ({hitung[id_teratas]} sesi)")
    print()
    print("7 hari terakhir:")
    print(f"  Sesi   : {len(sesi_minggu)}")
    print(f"  Volume : {format_rupiah(volume_minggu)} kg")


def tampilkan_ingat(data):
    """Pengingat latihan yang target mingguannya belum tercapai minggu ini."""
    if not data["latihan"]:
        print("Belum ada latihan. Tambah dulu dengan perintah 'tambah'.")
        return
    hari_ini = date.today()
    awal_minggu = hari_ini - timedelta(days=hari_ini.weekday())
    ada = False
    for l in data["latihan"]:
        if not l["target_mingguan"]:
            continue
        dilakukan = sum(
            1
            for s in data["sesi"]
            if s["latihan_id"] == l["id"]
            and parse_tanggal(s["tanggal"]) >= awal_minggu
        )
        sisa = l["target_mingguan"] - dilakukan
        if sisa > 0:
            ada = True
            print(
                f"{l['nama']} ({l['kategori']}): {dilakukan}/{l['target_mingguan']}x minggu ini, "
                f"kurang {sisa}x lagi."
            )
    if not ada:
        print("Semua target mingguan sudah tercapai. Kerja bagus!")


def hapus_latihan(data, kunci):
    """Hapus latihan beserta semua sesinya; kembalikan True bila berhasil."""
    latihan = cari_latihan(data, kunci)
    if latihan is None:
        print(f"Latihan tidak ditemukan: {kunci}")
        return False
    data["latihan"] = [l for l in data["latihan"] if l["id"] != latihan["id"]]
    jumlah_sesi = len([s for s in data["sesi"] if s["latihan_id"] == latihan["id"]])
    data["sesi"] = [s for s in data["sesi"] if s["latihan_id"] != latihan["id"]]
    simpan_data(data)
    print(f"Latihan '{latihan['nama']}' dihapus beserta {jumlah_sesi} sesinya.")
    return True


def hapus_sesi(data, id_sesi):
    """Hapus satu sesi berdasarkan id; kembalikan True bila berhasil."""
    for s in data["sesi"]:
        if s["id"] == id_sesi:
            data["sesi"].remove(s)
            simpan_data(data)
            print(f"Sesi #{id_sesi} dihapus.")
            return True
    print(f"Sesi #{id_sesi} tidak ditemukan.")
    return False


def tambah_contoh(data):
    """Tambah 5 latihan contoh beserta satu sesi contoh tiap latihan."""
    contoh = [
        ("Push Up", "dada", 3, "Tanpa beban, jaga punggung lurus."),
        ("Squat", "kaki", 2, "Turun sampai paha sejajar lantai."),
        ("Pull Up", "punggung", 2, "Tarik sampai dagu melewati palang."),
        ("Plank", "perut", 3, "Tahan posisi, beban 0 = hitung detik sebagai repetisi."),
        ("Lari Pagi", "kardio", 3, "Lari santai 20-30 menit."),
    ]
    ditambah = 0
    for nama, kategori, target, catatan in contoh:
        if any(l["nama"].lower() == nama.lower() for l in data["latihan"]):
            continue
        tambah_latihan(data, nama, kategori, target, catatan)
        ditambah += 1
    print(f"{ditambah} latihan contoh ditambahkan (yang sudah ada dilewati).")
    print("Catat sesi pertamamu, misal: python3 olahraga.py catat \"Push Up\" --set 12x0,10x0,8x0")


def menu_interaktif():
    """Mode interaktif berbasis menu angka."""
    data = muat_data()
    while True:
        print()
        print("=== Pencatat Jadwal Olahraga ===")
        print("1. Tambah latihan")
        print("2. Catat sesi latihan")
        print("3. Daftar latihan")
        print("4. Daftar sesi")
        print("5. Rekor pribadi (PR)")
        print("6. Statistik")
        print("7. Pengingat target mingguan")
        print("8. Tambah latihan contoh")
        print("9. Hapus latihan")
        print("10. Hapus sesi")
        print("0. Keluar")
        pilihan = input("Pilih menu (0-10): ").strip()
        try:
            if pilihan == "0":
                print("Sampai jumpa di sesi berikutnya!")
                break
            elif pilihan == "1":
                nama = input("Nama latihan: ").strip()
                print("Kategori:", ", ".join(KATEGORI))
                kategori = input("Kategori: ").strip().lower() or "lainnya"
                target_teks = input("Target per minggu (0-7, kosong = 0): ").strip()
                target = int(target_teks) if target_teks else 0
                catatan = input("Catatan (boleh kosong): ").strip()
                latihan = tambah_latihan(data, nama, kategori, target, catatan)
                print(f"Latihan '{latihan['nama']}' ditambahkan (id {latihan['id']}).")
            elif pilihan == "2":
                if not data["latihan"]:
                    print("Belum ada latihan. Tambah dulu lewat menu 1.")
                    continue
                tampilkan_latihan(data)
                kunci = input("Latihan (id atau nama): ").strip()
                set_teks = input("Set (format repetisi x beban, pisah koma, contoh 10x20,8x25): ").strip()
                tanggal_teks = input("Tanggal (YYYY-MM-DD, kosong = hari ini): ").strip()
                catatan = input("Catatan (boleh kosong): ").strip()
                latihan, sesi = catat_sesi(
                    data, kunci, parse_set(set_teks),
                    parse_tanggal(tanggal_teks) if tanggal_teks else None, catatan,
                )
                print(
                    f"Sesi #{sesi['id']} {latihan['nama']} tercatat: "
                    f"{len(sesi['set'])} set, volume {format_rupiah(volume_set(sesi['set']))} kg."
                )
            elif pilihan == "3":
                tampilkan_latihan(data)
            elif pilihan == "4":
                tampilkan_sesi(data)
            elif pilihan == "5":
                tampilkan_pr(data)
            elif pilihan == "6":
                tampilkan_statistik(data)
            elif pilihan == "7":
                tampilkan_ingat(data)
            elif pilihan == "8":
                tambah_contoh(data)
            elif pilihan == "9":
                tampilkan_latihan(data)
                kunci = input("Latihan yang dihapus (id atau nama): ").strip()
                yakin = input(f"Hapus '{kunci}' beserta semua sesinya? (y/tidak): ").strip().lower()
                if yakin == "y":
                    hapus_latihan(data, kunci)
            elif pilihan == "10":
                tampilkan_sesi(data, jumlah=10)
                id_teks = input("ID sesi yang dihapus: ").strip()
                if id_teks.isdigit():
                    hapus_sesi(data, int(id_teks))
                else:
                    print("ID sesi harus angka.")
            else:
                print("Pilihan tidak dikenal, pilih 0-10.")
        except ValueError as err:
            print(f"Terjadi kesalahan: {err}")
        except (EOFError, KeyboardInterrupt):
            print("\nSampai jumpa di sesi berikutnya!")
            break


def buat_parser():
    """Bangun parser argumen baris perintah."""
    parser = argparse.ArgumentParser(
        description="Pencatat Jadwal Olahraga — catat latihan dan sesi olahraga di terminal."
    )
    sub = parser.add_subparsers(dest="perintah")

    p_tambah = sub.add_parser("tambah", help="Tambah latihan baru.")
    p_tambah.add_argument("nama", help="Nama latihan, misal \"Bench Press\".")
    p_tambah.add_argument("--kategori", default="lainnya", choices=KATEGORI,
                          help="Kategori otot (default: lainnya).")
    p_tambah.add_argument("--target", type=int, default=0,
                          help="Target latihan per minggu, 0-7 (default: 0).")
    p_tambah.add_argument("--catatan", default="", help="Catatan latihan.")

    p_catat = sub.add_parser("catat", help="Catat satu sesi latihan.")
    p_catat.add_argument("latihan", help="Id atau nama latihan.")
    p_catat.add_argument("--set", required=True,
                         help="Set dalam format repetisi x beban, pisah koma. Contoh: 10x20,8x25")
    p_catat.add_argument("--tanggal", default=None,
                         help="Tanggal sesi (YYYY-MM-DD, default: hari ini).")
    p_catat.add_argument("--catatan", default="", help="Catatan sesi.")

    p_daftar = sub.add_parser("daftar", help="Tampilkan daftar latihan.")
    p_daftar.add_argument("--kategori", default=None, choices=KATEGORI,
                          help="Tampilkan hanya kategori tertentu.")

    p_sesi = sub.add_parser("sesi", help="Tampilkan daftar sesi latihan.")
    p_sesi.add_argument("--latihan", default=None, help="Filter per id/nama latihan.")
    p_sesi.add_argument("--tanggal", default=None, help="Filter per tanggal (YYYY-MM-DD).")
    p_sesi.add_argument("--jumlah", type=int, default=None, help="Batasi jumlah sesi.")

    p_pr = sub.add_parser("pr", help="Tampilkan rekor pribadi (PR).")
    p_pr.add_argument("latihan", nargs="?", default=None, help="Id/nama latihan (opsional).")

    sub.add_parser("statistik", help="Tampilkan statistik latihan.")
    sub.add_parser("ingat", help="Pengingat target mingguan yang belum tercapai.")
    sub.add_parser("contoh", help="Tambah 5 latihan contoh.")

    p_hapus = sub.add_parser("hapus", help="Hapus latihan beserta sesinya.")
    p_hapus.add_argument("latihan", help="Id atau nama latihan.")
    p_hapus.add_argument("--ya", action="store_true", help="Konfirmasi hapus tanpa ditanya.")

    p_hapus_sesi = sub.add_parser("hapus-sesi", help="Hapus satu sesi berdasarkan id.")
    p_hapus_sesi.add_argument("id", type=int, help="ID sesi.")
    p_hapus_sesi.add_argument("--ya", action="store_true", help="Konfirmasi hapus tanpa ditanya.")

    parser.add_argument("--daftar", action="store_true",
                        help="Tampilkan daftar perintah dan kategori.")
    return parser


def tampilkan_daftar_perintah():
    """Tampilkan ringkasan semua perintah yang tersedia."""
    print("Perintah yang tersedia:")
    print("  tambah \"Nama\" --kategori dada --target 3   Tambah latihan baru")
    print("  catat 1 --set 10x20,8x25                  Catat sesi latihan")
    print("  daftar [--kategori dada]                   Daftar latihan + PR")
    print("  sesi [--latihan 1] [--tanggal 2026-12-05]  Daftar sesi latihan")
    print("  pr [latihan]                               Rekor pribadi (PR)")
    print("  statistik                                  Statistik latihan")
    print("  ingat                                      Pengingat target mingguan")
    print("  contoh                                     Tambah 5 latihan contoh")
    print("  hapus 1 --ya                               Hapus latihan + sesinya")
    print("  hapus-sesi 3 --ya                          Hapus satu sesi")
    print()
    print("Kategori:", ", ".join(KATEGORI))
    print("Format set: repetisi x beban, pisah koma (beban 0 = tanpa beban).")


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
            latihan = tambah_latihan(data, args.nama, args.kategori, args.target, args.catatan)
            print(f"Latihan '{latihan['nama']}' ditambahkan (id {latihan['id']}, kategori {latihan['kategori']}).")
        elif args.perintah == "catat":
            tanggal = parse_tanggal(args.tanggal) if args.tanggal else None
            latihan, sesi = catat_sesi(data, args.latihan, parse_set(args.set), tanggal, args.catatan)
            print(
                f"Sesi #{sesi['id']} {latihan['nama']} pada {sesi['tanggal']} tercatat: "
                f"{len(sesi['set'])} set, volume {format_rupiah(volume_set(sesi['set']))} kg."
            )
        elif args.perintah == "daftar":
            tampilkan_latihan(data, args.kategori)
        elif args.perintah == "sesi":
            tanggal = parse_tanggal(args.tanggal) if args.tanggal else None
            tampilkan_sesi(data, args.latihan, tanggal, args.jumlah)
        elif args.perintah == "pr":
            tampilkan_pr(data, args.latihan)
        elif args.perintah == "statistik":
            tampilkan_statistik(data)
        elif args.perintah == "ingat":
            tampilkan_ingat(data)
        elif args.perintah == "contoh":
            tambah_contoh(data)
        elif args.perintah == "hapus":
            if not args.ya:
                yakin = input("Hapus latihan beserta semua sesinya? (y/tidak): ").strip().lower()
                if yakin != "y":
                    print("Dibatalkan.")
                    return 0
            hapus_latihan(data, args.latihan)
        elif args.perintah == "hapus-sesi":
            if not args.ya:
                yakin = input(f"Hapus sesi #{args.id}? (y/tidak): ").strip().lower()
                if yakin != "y":
                    print("Dibatalkan.")
                    return 0
            hapus_sesi(data, args.id)
    except ValueError as err:
        print(f"Terjadi kesalahan: {err}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
