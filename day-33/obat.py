#!/usr/bin/env python3
"""Pencatat Jadwal Minum Obat — Day 33 Daily Project 1.

Catat obat beserta jadwal minumnya, lalu program mengingatkan obat
mana yang sudah waktunya diminum hari ini, mana yang sudah diminum,
dan mana yang terlewat. Cocok untuk obat harian yang diminum
berkali-kali sehari, obat dengan durasi tertentu (misalnya 7 hari
antibiotik), atau obat jangka panjang tanpa batas waktu.

Fitur:

    - Tambah obat dengan dosis, jam minum per hari (boleh lebih
      dari satu), tanggal mulai, durasi hari, dan catatan.
    - Daftar obat beserta jadwalnya dan sisa hari pengobatan.
    - Jadwal hari ini: tiap jam minum berstatus sudah diminum,
      segera diminum, waktunya sekarang, atau terlewat.
    - Tandai obat sudah diminum per jam jadwal (atau sekaligus
      semua jadwal yang sudah lewat).
    - Pengingat: obat yang belum diminum hari ini, termasuk yang
      sudah terlewat berapa jam.
    - Riwayat minum obat dan statistik kepatuhan 7 hari terakhir.
    - Nonaktifkan obat yang sudah selesai diminum; hapus obat.

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

Cara menjalankan:

    python3 obat.py
    python3 obat.py tambah "Amoxicillin" --dosis "500 mg" \\
        --jam 08:00,14:00,20:00 --durasi 7
    python3 obat.py daftar
    python3 obat.py jadwal
    python3 obat.py minum 1 --jam 08:00
    python3 obat.py ingat
    python3 obat.py statistik
"""

import argparse
import json
import os
import sys
from datetime import date, datetime, timedelta

DATA_FILE = "obat.json"

WAKTU_SEGERA_MENIT = 60  # jadwal dalam 60 menit ke depan = "segera"


# ---------------------------------------------------------------- data

def muat_data():
    """Muat data dari berkas JSON; kembalikan struktur kosong bila belum ada."""
    if not os.path.exists(DATA_FILE):
        return {"obat": [], "riwayat": []}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as berkas:
            data = json.load(berkas)
    except (json.JSONDecodeError, OSError):
        print("Peringatan: berkas data rusak atau tidak bisa dibaca; memakai data kosong.")
        return {"obat": [], "riwayat": []}
    data.setdefault("obat", [])
    data.setdefault("riwayat", [])
    return data


def simpan_data(data):
    """Simpan data ke berkas JSON."""
    with open(DATA_FILE, "w", encoding="utf-8") as berkas:
        json.dump(data, berkas, ensure_ascii=False, indent=2)


def id_berikutnya(data):
    """Nomor id baru: satu lebih besar dari id terbesar yang ada."""
    if not data["obat"]:
        return 1
    return max(obat["id"] for obat in data["obat"]) + 1


# ---------------------------------------------------------------- util

def parse_tanggal(teks):
    """Ubah teks YYYY-MM-DD menjadi date; None bila tidak valid."""
    try:
        return datetime.strptime(teks, "%Y-%m-%d").date()
    except ValueError:
        return None


def parse_jam(teks):
    """Ubah teks HH:MM menjadi (jam, menit); None bila tidak valid."""
    try:
        jam, menit = teks.split(":")
        jam, menit = int(jam), int(menit)
        if 0 <= jam <= 23 and 0 <= menit <= 59:
            return jam, menit
    except ValueError:
        pass
    return None


def parse_daftar_jam(teks):
    """Ubah teks '08:00,14:00' menjadi daftar jam terurut tanpa duplikat."""
    hasil = []
    for bagian in teks.split(","):
        bagian = bagian.strip()
        parsed = parse_jam(bagian)
        if parsed is None:
            return None
        if parsed not in hasil:
            hasil.append(parsed)
    return sorted(hasil)


def format_jam(jam_menit):
    """Format (jam, menit) menjadi 'HH:MM'."""
    return "%02d:%02d" % jam_menit


def cari_obat(data, kunci):
    """Cari obat berdasarkan id (angka) atau nama (teks, tanpa huruf besar)."""
    kunci = kunci.strip()
    if kunci.isdigit():
        for obat in data["obat"]:
            if obat["id"] == int(kunci):
                return obat
    kunci_bawah = kunci.lower()
    cocok = [o for o in data["obat"] if o["nama"].lower() == kunci_bawah]
    if len(cocok) == 1:
        return cocok[0]
    cocok = [o for o in data["obat"] if kunci_bawah in o["nama"].lower()]
    if len(cocok) == 1:
        return cocok[0]
    if len(cocok) > 1:
        print("Ada beberapa obat yang cocok: %s" % ", ".join(
            "%d. %s" % (o["id"], o["nama"]) for o in cocok))
        print("Sebutkan id atau nama lengkapnya.")
        return None
    return None


def obat_berlaku_hari_ini(obat, hari):
    """True bila obat dijadwalkan diminum pada tanggal `hari`."""
    if not obat.get("aktif", True):
        return False
    mulai = parse_tanggal(obat["mulai"])
    if mulai is None or hari < mulai:
        return False
    durasi = obat.get("durasi_hari", 0)
    if durasi and durasi > 0:
        if hari > mulai + timedelta(days=durasi - 1):
            return False
    return True


def sisa_hari(obat, hari):
    """Sisa hari pengobatan dari tanggal `hari`; None bila tanpa batas."""
    durasi = obat.get("durasi_hari", 0)
    if not durasi or durasi <= 0:
        return None
    mulai = parse_tanggal(obat["mulai"])
    if mulai is None:
        return None
    akhir = mulai + timedelta(days=durasi - 1)
    return (akhir - hari).days


def sudah_diminum(data, obat_id, tanggal, jam_teks):
    """True bila jadwal (obat, tanggal, jam) sudah dicatat diminum."""
    for entri in data["riwayat"]:
        if (entri["obat_id"] == obat_id and entri["tanggal"] == tanggal
                and entri["jam"] == jam_teks):
            return True
    return False


def status_jadwal(data, obat, hari, jam_menit, sekarang=None):
    """Status satu jam jadwal pada tanggal `hari`.

    Mengembalikan: 'diminum', 'sekarang', 'segera', 'terlewat', atau
    'mendatang'. Bila `hari` bukan hari ini, status waktu tidak dihitung.
    """
    jam_teks = format_jam(jam_menit)
    tanggal_teks = hari.isoformat()
    if sudah_diminum(data, obat["id"], tanggal_teks, jam_teks):
        return "diminum"
    if hari != date.today():
        return "mendatang"
    sekarang = sekarang or datetime.now()
    jadwal_dt = datetime.combine(hari, datetime.min.time()).replace(
        hour=jam_menit[0], minute=jam_menit[1])
    selisih = (jadwal_dt - sekarang).total_seconds() / 60
    if selisih < 0:
        return "terlewat"
    if selisih <= WAKTU_SEGERA_MENIT:
        return "segera"
    if selisih <= 15:
        return "sekarang"
    return "mendatang"


STATUS_LABEL = {
    "diminum": "sudah diminum",
    "sekarang": "waktunya sekarang",
    "segera": "segera diminum",
    "terlewat": "TERLEWAT",
    "mendatang": "nanti",
}


def jadwal_hari(data, hari):
    """Daftar (obat, jam, status) semua jadwal pada tanggal `hari`."""
    hasil = []
    for obat in sorted(data["obat"], key=lambda o: o["id"]):
        if not obat_berlaku_hari_ini(obat, hari):
            continue
        for jam in obat["jam"]:
            jam_menit = tuple(jam)
            hasil.append((obat, jam_menit, status_jadwal(data, obat, hari, jam_menit)))
    hasil.sort(key=lambda item: (item[1], item[0]["id"]))
    return hasil


# ---------------------------------------------------------------- perintah

def perintah_tambah(args):
    data = muat_data()
    jam_list = parse_daftar_jam(args.jam)
    if jam_list is None:
        print("Jam tidak valid. Contoh: --jam 08:00,14:00,20:00")
        return 1
    mulai = parse_tanggal(args.mulai) if args.mulai else date.today()
    if mulai is None:
        print("Tanggal mulai tidak valid. Pakai format YYYY-MM-DD, contoh 2026-12-03.")
        return 1
    if args.durasi < 0:
        print("Durasi tidak boleh negatif.")
        return 1
    obat = {
        "id": id_berikutnya(data),
        "nama": args.nama,
        "dosis": args.dosis,
        "jam": [list(j) for j in jam_list],
        "mulai": mulai.isoformat(),
        "durasi_hari": args.durasi,
        "catatan": args.catatan or "",
        "aktif": True,
        "dibuat": date.today().isoformat(),
    }
    data["obat"].append(obat)
    simpan_data(data)
    jam_teks = ", ".join(format_jam(j) for j in jam_list)
    print("Obat ditambahkan (id %d): %s — %s" % (obat["id"], obat["nama"], obat["dosis"]))
    print("Jadwal minum: %s setiap hari, mulai %s" % (jam_teks, mulai.isoformat()))
    if args.durasi:
        akhir = mulai + timedelta(days=args.durasi - 1)
        print("Durasi %d hari, sampai %s." % (args.durasi, akhir.isoformat()))
    else:
        print("Tanpa batas durasi.")
    return 0


def perintah_daftar(args):
    data = muat_data()
    hari = date.today()
    daftar = data["obat"]
    if args.status == "aktif":
        daftar = [o for o in daftar if o.get("aktif", True)]
    elif args.status == "nonaktif":
        daftar = [o for o in daftar if not o.get("aktif", True)]
    if not daftar:
        print("Belum ada obat yang dicatat. Tambah dengan: python3 obat.py tambah \"Nama Obat\" --dosis \"500 mg\" --jam 08:00")
        return 0
    print("Daftar obat (%d):" % len(daftar))
    for obat in sorted(daftar, key=lambda o: o["id"]):
        jam_teks = ", ".join(format_jam(tuple(j)) for j in obat["jam"])
        keadaan = "aktif" if obat.get("aktif", True) else "nonaktif"
        baris = "%d. %s — %s | %s | mulai %s" % (
            obat["id"], obat["nama"], obat["dosis"], jam_teks, obat["mulai"])
        if obat.get("durasi_hari"):
            sisa = sisa_hari(obat, hari)
            if sisa is not None and sisa >= 0 and obat.get("aktif", True):
                baris += " | sisa %d hari" % sisa
            elif sisa is not None and sisa < 0:
                baris += " | masa minum sudah habis"
        baris += " | %s" % keadaan
        if obat.get("catatan"):
            baris += " | %s" % obat["catatan"]
        print(baris)
    return 0


def perintah_jadwal(args):
    data = muat_data()
    hari = parse_tanggal(args.tanggal) if args.tanggal else date.today()
    if hari is None:
        print("Tanggal tidak valid. Pakai format YYYY-MM-DD.")
        return 1
    jadwal = jadwal_hari(data, hari)
    if not jadwal:
        print("Tidak ada jadwal minum obat pada %s." % hari.isoformat())
        return 0
    label_hari = "hari ini" if hari == date.today() else hari.isoformat()
    print("Jadwal minum obat %s (%d jadwal):" % (label_hari, len(jadwal)))
    for obat, jam_menit, status in jadwal:
        print("%s  %s — %s (%s)" % (
            format_jam(jam_menit), obat["nama"], obat["dosis"],
            STATUS_LABEL[status]))
    return 0


def perintah_ingat(args):
    data = muat_data()
    hari = date.today()
    sekarang = datetime.now()
    jadwal = jadwal_hari(data, hari)
    belum = []
    for obat, jam_menit, status in jadwal:
        if status in ("terlewat", "sekarang", "segera"):
            jadwal_dt = datetime.combine(hari, datetime.min.time()).replace(
                hour=jam_menit[0], minute=jam_menit[1])
            telat_menit = int((sekarang - jadwal_dt).total_seconds() // 60)
            belum.append((obat, jam_menit, status, telat_menit))
    if not belum:
        print("Tidak ada obat yang perlu diminum sekarang. Semua jadwal hari ini sudah diminum atau masih nanti.")
        return 0
    print("Pengingat minum obat hari ini (%d):" % len(belum))
    for obat, jam_menit, status, telat_menit in belum:
        if status == "terlewat":
            jam = telat_menit // 60
            menit = telat_menit % 60
            if jam:
                keterangan = "terlewat %d jam %d menit" % (jam, menit)
            else:
                keterangan = "terlewat %d menit" % menit
            print("%s  %s — %s (%s)" % (
                format_jam(jam_menit), obat["nama"], obat["dosis"], keterangan))
        elif status == "sekarang":
            print("%s  %s — %s (waktunya sekarang)" % (
                format_jam(jam_menit), obat["nama"], obat["dosis"]))
        else:
            print("%s  %s — %s (segera, kurang dari 1 jam lagi)" % (
                format_jam(jam_menit), obat["nama"], obat["dosis"]))
    return 0


def perintah_minum(args):
    data = muat_data()
    obat = cari_obat(data, args.kunci)
    if obat is None:
        print("Obat tidak ditemukan: %s" % args.kunci)
        return 1
    hari = date.today()
    if not obat_berlaku_hari_ini(obat, hari):
        print("%s tidak dijadwalkan diminum hari ini." % obat["nama"])
        return 1
    if args.jam:
        jam_menit = parse_jam(args.jam)
        if jam_menit is None:
            print("Jam tidak valid. Pakai format HH:MM, contoh 08:00.")
            return 1
        if list(jam_menit) not in obat["jam"]:
            print("%s tidak dijadwalkan diminum pukul %s." % (obat["nama"], args.jam))
            print("Jadwalnya: %s" % ", ".join(
                format_jam(tuple(j)) for j in obat["jam"]))
            return 1
        target = [jam_menit]
    else:
        # Tanpa --jam: tandai jadwal yang sudah lewat atau sudah waktunya.
        sekarang = datetime.now()
        target = []
        for jam in obat["jam"]:
            jadwal_dt = datetime.combine(hari, datetime.min.time()).replace(
                hour=jam[0], minute=jam[1])
            if jadwal_dt <= sekarang:
                target.append(tuple(jam))
        if not target:
            print("Belum ada jadwal %s yang waktunya tiba hari ini." % obat["nama"])
            print("Jadwalnya: %s" % ", ".join(
                format_jam(tuple(j)) for j in obat["jam"]))
            return 1
    dicatat = 0
    for jam_menit in target:
        jam_teks = format_jam(jam_menit)
        if sudah_diminum(data, obat["id"], hari.isoformat(), jam_teks):
            print("%s pukul %s sudah dicatat diminum sebelumnya." % (obat["nama"], jam_teks))
            continue
        data["riwayat"].append({
            "obat_id": obat["id"],
            "nama": obat["nama"],
            "tanggal": hari.isoformat(),
            "jam": jam_teks,
            "dicatat": datetime.now().strftime("%Y-%m-%d %H:%M"),
        })
        print("Dicatat: %s diminum pukul %s hari ini." % (obat["nama"], jam_teks))
        dicatat += 1
    if dicatat:
        simpan_data(data)
    return 0


def perintah_riwayat(args):
    data = muat_data()
    riwayat = data["riwayat"]
    if args.kunci:
        obat = cari_obat(data, args.kunci)
        if obat is None:
            print("Obat tidak ditemukan: %s" % args.kunci)
            return 1
        riwayat = [r for r in riwayat if r["obat_id"] == obat["id"]]
        judul = "Riwayat minum %s" % obat["nama"]
    else:
        judul = "Riwayat minum obat"
    if not riwayat:
        print("Belum ada riwayat minum obat.")
        return 0
    riwayat = sorted(riwayat, key=lambda r: (r["tanggal"], r["jam"]), reverse=True)
    batas = args.batas
    print("%s (%d entri%s):" % (
        judul, len(riwayat), ", menampilkan %d terakhir" % batas if batas < len(riwayat) else ""))
    for entri in riwayat[:batas]:
        print("%s %s  %s (dicatat %s)" % (
            entri["tanggal"], entri["jam"], entri["nama"], entri["dicatat"]))
    return 0


def perintah_statistik(args):
    data = muat_data()
    hari_ini = date.today()
    awal = hari_ini - timedelta(days=6)
    print("Statistik kepatuhan minum obat 7 hari terakhir (%s s.d. %s):"
          % (awal.isoformat(), hari_ini.isoformat()))
    total_jadwal = 0
    total_diminum = 0
    per_obat = {}
    for selisih in range(7):
        hari = awal + timedelta(days=selisih)
        for obat, jam_menit, status in jadwal_hari(data, hari):
            total_jadwal += 1
            diminum = status == "diminum"
            if diminum:
                total_diminum += 1
            kunci = obat["nama"]
            jadwal_obat, minum_obat = per_obat.get(kunci, (0, 0))
            per_obat[kunci] = (jadwal_obat + 1, minum_obat + (1 if diminum else 0))
    if total_jadwal == 0:
        print("Tidak ada jadwal minum obat dalam 7 hari terakhir.")
        return 0
    persen = total_diminum * 100.0 / total_jadwal
    print("Total jadwal: %d, diminum: %d, terlewat/belum: %d" % (
        total_jadwal, total_diminum, total_jadwal - total_diminum))
    print("Kepatuhan: %.0f%%" % persen)
    if persen >= 90:
        print("Kepatuhan sangat baik — pertahankan.")
    elif persen >= 70:
        print("Kepatuhan cukup baik — masih ada jadwal yang terlewat.")
    else:
        print("Kepatuhan rendah — coba pasang alarm di tiap jam minum.")
    print()
    print("Per obat:")
    for nama in sorted(per_obat):
        jadwal_obat, minum_obat = per_obat[nama]
        persen_obat = minum_obat * 100.0 / jadwal_obat if jadwal_obat else 0
        print("- %s: %d dari %d jadwal diminum (%.0f%%)" % (
            nama, minum_obat, jadwal_obat, persen_obat))
    # Obat yang paling sering terlewat.
    terlewat = sorted(
        ((nama, j - m) for nama, (j, m) in per_obat.items() if j - m > 0),
        key=lambda item: item[1], reverse=True)
    if terlewat:
        print()
        print("Paling sering terlewat: %s (%d kali)" % (terlewat[0][0], terlewat[0][1]))
    return 0


def perintah_selesai(args):
    data = muat_data()
    obat = cari_obat(data, args.kunci)
    if obat is None:
        print("Obat tidak ditemukan: %s" % args.kunci)
        return 1
    if not obat.get("aktif", True):
        print("%s sudah nonaktif." % obat["nama"])
        return 0
    obat["aktif"] = False
    simpan_data(data)
    print("%s dinonaktifkan — tidak lagi muncul di jadwal harian." % obat["nama"])
    return 0


def perintah_hapus(args):
    data = muat_data()
    obat = cari_obat(data, args.kunci)
    if obat is None:
        print("Obat tidak ditemukan: %s" % args.kunci)
        return 1
    if not args.ya:
        print("Hapus %s (%s) beserta seluruh riwayatnya? Jalankan lagi dengan --ya untuk mengonfirmasi." % (
            obat["nama"], obat["dosis"]))
        return 0
    data["obat"] = [o for o in data["obat"] if o["id"] != obat["id"]]
    data["riwayat"] = [r for r in data["riwayat"] if r["obat_id"] != obat["id"]]
    simpan_data(data)
    print("%s dihapus beserta riwayatnya." % obat["nama"])
    return 0


def perintah_daftar_perintah(args):
    print("Perintah yang tersedia:")
    print("  tambah NAMA --dosis DOSIS --jam HH:MM[,HH:MM] [--mulai YYYY-MM-DD] [--durasi N] [--catatan TEKS]")
    print("  daftar [--status aktif|nonaktif|semua]")
    print("  jadwal [--tanggal YYYY-MM-DD]")
    print("  ingat")
    print("  minum KUNCI [--jam HH:MM]")
    print("  riwayat [KUNCI] [--batas N]")
    print("  statistik")
    print("  selesai KUNCI")
    print("  hapus KUNCI [--ya]")
    print("  --daftar   (menampilkan daftar ini)")
    print()
    print("KUNCI bisa berupa nomor id atau nama obat.")
    print("Contoh: python3 obat.py tambah \"Amoxicillin\" --dosis \"500 mg\" --jam 08:00,14:00,20:00 --durasi 7")
    return 0


# ---------------------------------------------------------------- interaktif

def menu_interaktif():
    print("=== Pencatat Jadwal Minum Obat ===")
    print("Ketik nomor menu, atau 'q' untuk keluar.")
    while True:
        print()
        print("1. Tambah obat")
        print("2. Daftar obat")
        print("3. Jadwal hari ini")
        print("4. Pengingat (yang belum diminum)")
        print("5. Tandai sudah diminum")
        print("6. Riwayat minum obat")
        print("7. Statistik kepatuhan")
        print("8. Nonaktifkan obat (selesai)")
        print("9. Hapus obat")
        print("q. Keluar")
        pilihan = input("Pilihan: ").strip().lower()
        if pilihan == "q":
            print("Sampai jumpa, semoga lekas sehat.")
            return 0
        if pilihan == "1":
            nama = input("Nama obat: ").strip()
            if not nama:
                print("Nama obat tidak boleh kosong.")
                continue
            dosis = input("Dosis (contoh: 500 mg): ").strip() or "-"
            jam = input("Jam minum, pisahkan koma (contoh: 08:00,20:00): ").strip()
            mulai = input("Tanggal mulai YYYY-MM-DD (kosong = hari ini): ").strip()
            durasi = input("Durasi hari (kosong = tanpa batas): ").strip()
            catatan = input("Catatan (opsional): ").strip()
            ns = argparse.Namespace(
                nama=nama, dosis=dosis, jam=jam,
                mulai=mulai or None,
                durasi=int(durasi) if durasi.isdigit() else 0,
                catatan=catatan or None)
            perintah_tambah(ns)
        elif pilihan == "2":
            perintah_daftar(argparse.Namespace(status="semua"))
        elif pilihan == "3":
            perintah_jadwal(argparse.Namespace(tanggal=None))
        elif pilihan == "4":
            perintah_ingat(argparse.Namespace())
        elif pilihan == "5":
            kunci = input("Nama atau id obat: ").strip()
            if not kunci:
                print("Masukkan nama atau id obat.")
                continue
            jam = input("Jam jadwal HH:MM (kosong = semua jadwal yang sudah waktunya): ").strip()
            perintah_minum(argparse.Namespace(kunci=kunci, jam=jam or None))
        elif pilihan == "6":
            kunci = input("Nama atau id obat (kosong = semua): ").strip()
            perintah_riwayat(argparse.Namespace(kunci=kunci or None, batas=20))
        elif pilihan == "7":
            perintah_statistik(argparse.Namespace())
        elif pilihan == "8":
            kunci = input("Nama atau id obat: ").strip()
            if kunci:
                perintah_selesai(argparse.Namespace(kunci=kunci))
        elif pilihan == "9":
            kunci = input("Nama atau id obat: ").strip()
            if kunci:
                perintah_hapus(argparse.Namespace(kunci=kunci, ya=False))
        else:
            print("Pilihan tidak dikenal.")


# ---------------------------------------------------------------- utama

def bangun_parser():
    parser = argparse.ArgumentParser(
        description="Pencatat Jadwal Minum Obat — catat obat dan jadwal minumnya.")
    parser.add_argument("--daftar", action="store_true",
                        help="tampilkan daftar perintah")
    sub = parser.add_subparsers(dest="perintah")

    p_tambah = sub.add_parser("tambah", help="tambah obat baru")
    p_tambah.add_argument("nama", help="nama obat")
    p_tambah.add_argument("--dosis", required=True, help="dosis, contoh: 500 mg")
    p_tambah.add_argument("--jam", required=True,
                          help="jam minum, pisahkan koma. Contoh: 08:00,14:00,20:00")
    p_tambah.add_argument("--mulai", help="tanggal mulai YYYY-MM-DD (bawaan: hari ini)")
    p_tambah.add_argument("--durasi", type=int, default=0,
                          help="durasi pengobatan dalam hari (0 = tanpa batas)")
    p_tambah.add_argument("--catatan", help="catatan, contoh: diminum sesudah makan")
    p_tambah.set_defaults(fungsi=perintah_tambah)

    p_daftar = sub.add_parser("daftar", help="daftar obat")
    p_daftar.add_argument("--status", choices=["aktif", "nonaktif", "semua"],
                          default="semua", help="saring berdasarkan status")
    p_daftar.set_defaults(fungsi=perintah_daftar)

    p_jadwal = sub.add_parser("jadwal", help="jadwal minum obat pada tanggal tertentu")
    p_jadwal.add_argument("--tanggal", help="tanggal YYYY-MM-DD (bawaan: hari ini)")
    p_jadwal.set_defaults(fungsi=perintah_jadwal)

    p_ingat = sub.add_parser("ingat", help="pengingat obat yang belum diminum hari ini")
    p_ingat.set_defaults(fungsi=perintah_ingat)

    p_minum = sub.add_parser("minum", help="tandai obat sudah diminum")
    p_minum.add_argument("kunci", help="nomor id atau nama obat")
    p_minum.add_argument("--jam", help="jam jadwal HH:MM (bawaan: semua jadwal yang sudah waktunya)")
    p_minum.set_defaults(fungsi=perintah_minum)

    p_riwayat = sub.add_parser("riwayat", help="riwayat minum obat")
    p_riwayat.add_argument("kunci", nargs="?", help="nomor id atau nama obat (opsional)")
    p_riwayat.add_argument("--batas", type=int, default=20,
                           help="jumlah entri terbaru yang ditampilkan")
    p_riwayat.set_defaults(fungsi=perintah_riwayat)

    p_statistik = sub.add_parser("statistik", help="statistik kepatuhan 7 hari terakhir")
    p_statistik.set_defaults(fungsi=perintah_statistik)

    p_selesai = sub.add_parser("selesai", help="nonaktifkan obat yang pengobatannya selesai")
    p_selesai.add_argument("kunci", help="nomor id atau nama obat")
    p_selesai.set_defaults(fungsi=perintah_selesai)

    p_hapus = sub.add_parser("hapus", help="hapus obat beserta riwayatnya")
    p_hapus.add_argument("kunci", help="nomor id atau nama obat")
    p_hapus.add_argument("--ya", action="store_true", help="konfirmasi penghapusan")
    p_hapus.set_defaults(fungsi=perintah_hapus)

    return parser


def main(argv=None):
    parser = bangun_parser()
    args = parser.parse_args(argv)
    if args.daftar:
        return perintah_daftar_perintah(args)
    if not getattr(args, "fungsi", None):
        return menu_interaktif()
    return args.fungsi(args)


if __name__ == "__main__":
    sys.exit(main())
