#!/usr/bin/env python3
"""Pencatat Tanaman — Day 32 Daily Project 1.

Catat tanaman hias di rumah beserta jadwal perawatannya: kapan
terakhir disiram dan dipupuk, lalu program mengingatkan tanaman
mana yang sudah waktunya disiram atau dipupuk hari ini.

Fitur:

    - Tambah tanaman dengan jenis, lokasi, dan interval siram
      (dalam hari) serta interval pupuk (dalam hari, opsional).
    - Catat siram dan pupuk; jadwal berikutnya dihitung otomatis
      dari tanggal terakhir disiram/dipupuk.
    - Daftar tanaman beserta statusnya: sehat, segera disiram,
      atau sudah lewat jadwal.
    - Pengingat harian: tanaman yang perlu disiram atau dipupuk
      hari ini, termasuk yang sudah telat berapa hari.
    - Detail per tanaman, riwayat perawatan, dan statistik
      (tanaman terbanyak disiram, rata-rata interval, dan lain-lain).

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

Cara menjalankan:

    python3 tanaman.py
    python3 tanaman.py tambah "Monstera" --jenis "Monstera deliciosa" \\
        --lokasi "Ruang tamu" --siram 7 --pupuk 30
    python3 tanaman.py daftar
    python3 tanaman.py siram 1
    python3 tanaman.py jadwal
    python3 tanaman.py ingat

Data disimpan di berkas `tanaman.json` pada folder tempat program
dijalankan; berkas data itu milik pengguna, bukan bagian dari proyek.
"""

import argparse
import json
import sys
from datetime import date, timedelta
from pathlib import Path

DATA_FILE = "tanaman.json"
MAX_RIWAYAT = 50

# Interval siram umum (hari) untuk beberapa jenis tanaman populer,
# sekadar saran awal — sesuaikan dengan kondisi rumah masing-masing.
SARAN_SIRAM = {
    "kaktus": 14,
    "sukulen": 14,
    "lidah mertua": 14,
    "sansiviera": 14,
    "monstera": 7,
    "pothos": 7,
    "sirih gading": 7,
    "philodendron": 7,
    "calathea": 4,
    "aglonema": 7,
    "palem": 7,
    "pakis": 3,
    "anggrek": 7,
    "mawar": 3,
    "cabai": 2,
    "tomat": 2,
    "selada": 2,
    "bayam": 2,
    "kangkung": 2,
}


def hari_ini():
    return date.today()


def parse_tanggal(teks):
    """Ubah teks YYYY-MM-DD menjadi date, atau None bila tidak valid."""
    try:
        tahun, bulan, hari = (int(bagian) for bagian in teks.split("-"))
        return date(tahun, bulan, hari)
    except (ValueError, AttributeError):
        return None


def format_tanggal(tanggal):
    return tanggal.isoformat() if tanggal else "-"


def format_rupiah(nilai):
    return f"Rp{nilai:,}".replace(",", ".")


# ---------------------------------------------------------------------------
# Penyimpanan data
# ---------------------------------------------------------------------------

def muat_data():
    if not Path(DATA_FILE).exists():
        return {"tanaman": [], "riwayat": []}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as berkas:
            data = json.load(berkas)
    except (json.JSONDecodeError, OSError):
        print(f"Peringatan: {DATA_FILE} rusak, memakai data kosong.")
        return {"tanaman": [], "riwayat": []}
    data.setdefault("tanaman", [])
    data.setdefault("riwayat", [])
    return data


def simpan_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as berkas:
        json.dump(data, berkas, ensure_ascii=False, indent=2)


def id_berikutnya(data):
    dipakai = [t["id"] for t in data["tanaman"]]
    return max(dipakai, default=0) + 1


def cari_tanaman(data, pengenal):
    """Cari tanaman berdasarkan nomor id atau nama (sebagian, tak peduli huruf)."""
    try:
        nomor = int(pengenal)
    except (TypeError, ValueError):
        nomor = None
    if nomor is not None:
        for tanaman in data["tanaman"]:
            if tanaman["id"] == nomor:
                return tanaman
    kunci = str(pengenal).strip().lower()
    cocok = [t for t in data["tanaman"] if kunci in t["nama"].lower()]
    if len(cocok) == 1:
        return cocok[0]
    if len(cocok) > 1:
        print(f"Ada {len(cocok)} tanaman yang cocok dengan '{pengenal}':")
        for tanaman in cocok:
            print(f"  {tanaman['id']}. {tanaman['nama']}")
        print("Sebutkan nomor id-nya.")
        return None
    return None


def catat_riwayat(data, tanaman_id, aksi, tanggal):
    data["riwayat"].insert(0, {
        "tanaman_id": tanaman_id,
        "aksi": aksi,
        "tanggal": tanggal.isoformat(),
    })
    data["riwayat"] = data["riwayat"][:MAX_RIWAYAT]


# ---------------------------------------------------------------------------
# Logika jadwal
# ---------------------------------------------------------------------------

def tanggal_berikutnya(tanggal_terakhir, interval):
    """Tanggal perawatan berikutnya, atau None bila interval 0."""
    if not tanggal_terakhir or not interval:
        return None
    return parse_tanggal(tanggal_terakhir) + timedelta(days=interval)


def status_siram(tanaman, hari):
    """Kembalikan (label, selisih_hari) untuk jadwal siram.

    selisih_hari positif = masih tersisa sekian hari, negatif =
    sudah telat sekian hari, 0 = jatuh tempo hari ini.
    """
    berikut = tanggal_berikutnya(tanaman.get("terakhir_siram"),
                                 tanaman.get("interval_siram", 0))
    if berikut is None:
        return ("belum ada jadwal", None)
    selisih = (berikut - hari).days
    if selisih < 0:
        return ("telat disiram", selisih)
    if selisih == 0:
        return ("siram hari ini", 0)
    if selisih <= 2:
        return ("segera disiram", selisih)
    return ("sehat", selisih)


def status_pupuk(tanaman, hari):
    interval = tanaman.get("interval_pupuk", 0)
    if not interval:
        return ("tidak dipupuk", None)
    berikut = tanggal_berikutnya(tanaman.get("terakhir_pupuk"), interval)
    if berikut is None:
        return ("belum pernah dipupuk", None)
    selisih = (berikut - hari).days
    if selisih < 0:
        return ("telat dipupuk", selisih)
    if selisih == 0:
        return ("pupuk hari ini", 0)
    if selisih <= 7:
        return ("segera dipupuk", selisih)
    return ("sehat", selisih)


def label_selisih(selisih):
    if selisih is None:
        return "-"
    if selisih < 0:
        return f"telat {-selisih} hari"
    if selisih == 0:
        return "hari ini"
    return f"{selisih} hari lagi"


# ---------------------------------------------------------------------------
# Perintah
# ---------------------------------------------------------------------------

def perintah_tambah(args):
    data = muat_data()
    nama = args.nama.strip()
    if not nama:
        print("Nama tanaman tidak boleh kosong.")
        return 1
    if any(t["nama"].lower() == nama.lower() for t in data["tanaman"]):
        print(f"Tanaman '{nama}' sudah ada. Pakai nama lain atau edit yang lama.")
        return 1
    if args.siram < 1:
        print("Interval siram minimal 1 hari.")
        return 1
    if args.pupuk < 0:
        print("Interval pupuk tidak boleh negatif (0 = tidak dipupuk).")
        return 1
    hari = hari_ini()
    terakhir_siram = args.terakhir_siram or hari.isoformat()
    if parse_tanggal(terakhir_siram) is None:
        print("Tanggal terakhir disiram tidak valid. Pakai format YYYY-MM-DD.")
        return 1
    if parse_tanggal(terakhir_siram) > hari:
        print("Tanggal terakhir disiram tidak boleh di masa depan.")
        return 1
    terakhir_pupuk = args.terakhir_pupuk
    if terakhir_pupuk and parse_tanggal(terakhir_pupuk) is None:
        print("Tanggal terakhir dipupuk tidak valid. Pakai format YYYY-MM-DD.")
        return 1
    if terakhir_pupuk and parse_tanggal(terakhir_pupuk) > hari:
        print("Tanggal terakhir dipupuk tidak boleh di masa depan.")
        return 1
    ditanam = args.ditanam or hari.isoformat()
    if parse_tanggal(ditanam) is None:
        print("Tanggal tanam tidak valid. Pakai format YYYY-MM-DD.")
        return 1
    tanaman = {
        "id": id_berikutnya(data),
        "nama": nama,
        "jenis": args.jenis.strip() or "-",
        "lokasi": args.lokasi.strip() or "-",
        "interval_siram": args.siram,
        "terakhir_siram": terakhir_siram,
        "interval_pupuk": args.pupuk,
        "terakhir_pupuk": terakhir_pupuk,
        "ditanam": ditanam,
        "catatan": args.catatan.strip() if args.catatan else "",
    }
    data["tanaman"].append(tanaman)
    simpan_data(data)
    berikut = tanggal_berikutnya(terakhir_siram, args.siram)
    print(f"Tanaman ditambahkan: {tanaman['id']}. {nama}")
    print(f"  Jenis: {tanaman['jenis']} | Lokasi: {tanaman['lokasi']}")
    print(f"  Siram tiap {args.siram} hari, berikutnya {format_tanggal(berikut)}")
    if args.pupuk:
        berikut_pupuk = tanggal_berikutnya(terakhir_pupuk, args.pupuk)
        print(f"  Pupuk tiap {args.pupuk} hari"
              + (f", berikutnya {format_tanggal(berikut_pupuk)}"
                 if berikut_pupuk else " (belum pernah dipupuk)"))
    return 0


def perintah_daftar(args):
    data = muat_data()
    hari = hari_ini()
    if not data["tanaman"]:
        print("Belum ada tanaman. Tambah dulu:")
        print('  python3 tanaman.py tambah "Monstera" --siram 7')
        return 0
    tanaman_list = sorted(data["tanaman"], key=lambda t: t["nama"].lower())
    if args.status == "perlu":
        tanaman_list = [t for t in tanaman_list
                        if status_siram(t, hari)[1] is not None
                        and status_siram(t, hari)[1] <= 0]
    elif args.status == "telat":
        tanaman_list = [t for t in tanaman_list
                        if status_siram(t, hari)[1] is not None
                        and status_siram(t, hari)[1] < 0]
    elif args.status == "sehat":
        tanaman_list = [t for t in tanaman_list
                        if status_siram(t, hari)[1] is not None
                        and status_siram(t, hari)[1] > 2]
    if args.urut == "siram":
        tanaman_list.sort(key=lambda t: (
            tanggal_berikutnya(t.get("terakhir_siram"),
                               t.get("interval_siram", 0)) or date.max))
    if not tanaman_list:
        print("Tidak ada tanaman dengan status itu.")
        return 0
    print(f"Daftar tanaman ({len(tanaman_list)}):")
    print(f"{'ID':>3}  {'Nama':<18} {'Lokasi':<14} {'Siram':<16} {'Pupuk':<16}")
    print("-" * 75)
    for tanaman in tanaman_list:
        label, selisih = status_siram(tanaman, hari)
        label_pupuk, selisih_pupuk = status_pupuk(tanaman, hari)
        print(f"{tanaman['id']:>3}  {tanaman['nama']:<18} "
              f"{tanaman['lokasi']:<14} "
              f"{label + ' (' + label_selisih(selisih) + ')':<16} "
              f"{label_pupuk + ' (' + label_selisih(selisih_pupuk) + ')':<16}")
    return 0


def perintah_siram(args):
    data = muat_data()
    tanaman = cari_tanaman(data, args.pengenal)
    if tanaman is None:
        print(f"Tanaman '{args.pengenal}' tidak ditemukan.")
        return 1
    tanggal = args.tanggal or hari_ini().isoformat()
    tanggal_obj = parse_tanggal(tanggal)
    if tanggal_obj is None:
        print("Tanggal tidak valid. Pakai format YYYY-MM-DD.")
        return 1
    if tanggal_obj > hari_ini():
        print("Tanggal siram tidak boleh di masa depan.")
        return 1
    tanaman["terakhir_siram"] = tanggal
    catat_riwayat(data, tanaman["id"], "siram", tanggal_obj)
    simpan_data(data)
    berikut = tanggal_berikutnya(tanggal, tanaman["interval_siram"])
    print(f"{tanaman['nama']} sudah disiram ({tanggal}).")
    print(f"Siram berikutnya: {format_tanggal(berikut)} "
          f"(tiap {tanaman['interval_siram']} hari).")
    return 0


def perintah_pupuk(args):
    data = muat_data()
    tanaman = cari_tanaman(data, args.pengenal)
    if tanaman is None:
        print(f"Tanaman '{args.pengenal}' tidak ditemukan.")
        return 1
    if not tanaman.get("interval_pupuk"):
        print(f"{tanaman['nama']} tidak dijadwalkan dipupuk. "
              "Atur dulu interval pupuknya:")
        print(f"  python3 tanaman.py edit {tanaman['id']} --pupuk 30")
        return 1
    tanggal = args.tanggal or hari_ini().isoformat()
    tanggal_obj = parse_tanggal(tanggal)
    if tanggal_obj is None:
        print("Tanggal tidak valid. Pakai format YYYY-MM-DD.")
        return 1
    if tanggal_obj > hari_ini():
        print("Tanggal pupuk tidak boleh di masa depan.")
        return 1
    tanaman["terakhir_pupuk"] = tanggal
    catat_riwayat(data, tanaman["id"], "pupuk", tanggal_obj)
    simpan_data(data)
    berikut = tanggal_berikutnya(tanggal, tanaman["interval_pupuk"])
    print(f"{tanaman['nama']} sudah dipupuk ({tanggal}).")
    print(f"Pupuk berikutnya: {format_tanggal(berikut)} "
          f"(tiap {tanaman['interval_pupuk']} hari).")
    return 0


def perintah_jadwal(args):
    data = muat_data()
    hari = hari_ini()
    if not data["tanaman"]:
        print("Belum ada tanaman.")
        return 0
    batas = hari + timedelta(days=args.hari)
    print(f"Jadwal siram {hari.isoformat()} s.d. {batas.isoformat()}:")
    ada = False
    for tanaman in sorted(
            data["tanaman"],
            key=lambda t: tanggal_berikutnya(t.get("terakhir_siram"),
                                             t.get("interval_siram", 0))
            or date.max):
        berikut = tanggal_berikutnya(tanaman.get("terakhir_siram"),
                                     tanaman.get("interval_siram", 0))
        if berikut is None or berikut > batas:
            continue
        ada = True
        label, selisih = status_siram(tanaman, hari)
        print(f"  {format_tanggal(berikut)} — {tanaman['nama']} "
              f"({label}, {label_selisih(selisih)})")
    if not ada:
        print("  Tidak ada jadwal siram dalam rentang ini. Semua aman.")
    print()
    print(f"Jadwal pupuk {hari.isoformat()} s.d. {batas.isoformat()}:")
    ada = False
    for tanaman in sorted(
            data["tanaman"],
            key=lambda t: tanggal_berikutnya(t.get("terakhir_pupuk"),
                                             t.get("interval_pupuk", 0))
            or date.max):
        berikut = tanggal_berikutnya(tanaman.get("terakhir_pupuk"),
                                     tanaman.get("interval_pupuk", 0))
        if berikut is None or berikut > batas:
            continue
        ada = True
        label, selisih = status_pupuk(tanaman, hari)
        print(f"  {format_tanggal(berikut)} — {tanaman['nama']} "
              f"({label}, {label_selisih(selisih)})")
    if not ada:
        print("  Tidak ada jadwal pupuk dalam rentang ini.")
    return 0


def perintah_ingat(args):
    data = muat_data()
    hari = hari_ini()
    if not data["tanaman"]:
        print("Belum ada tanaman.")
        return 0
    perlu_siram = []
    perlu_pupuk = []
    for tanaman in data["tanaman"]:
        label, selisih = status_siram(tanaman, hari)
        if selisih is not None and selisih <= 0:
            perlu_siram.append((tanaman, selisih))
        label_p, selisih_p = status_pupuk(tanaman, hari)
        if selisih_p is not None and selisih_p <= 0:
            perlu_pupuk.append((tanaman, selisih_p))
    print(f"Pengingat perawatan — {hari.isoformat()}")
    print()
    if perlu_siram:
        print(f"Perlu disiram ({len(perlu_siram)}):")
        for tanaman, selisih in sorted(perlu_siram, key=lambda x: x[1]):
            print(f"  - {tanaman['nama']} ({tanaman['lokasi']}): "
                  f"{label_selisih(selisih)}")
    else:
        print("Tidak ada tanaman yang perlu disiram hari ini. Semua aman.")
    print()
    if perlu_pupuk:
        print(f"Perlu dipupuk ({len(perlu_pupuk)}):")
        for tanaman, selisih in sorted(perlu_pupuk, key=lambda x: x[1]):
            print(f"  - {tanaman['nama']} ({tanaman['lokasi']}): "
                  f"{label_selisih(selisih)}")
    else:
        print("Tidak ada tanaman yang perlu dipupuk hari ini.")
    return 0


def perintah_detail(args):
    data = muat_data()
    tanaman = cari_tanaman(data, args.pengenal)
    if tanaman is None:
        print(f"Tanaman '{args.pengenal}' tidak ditemukan.")
        return 1
    hari = hari_ini()
    label, selisih = status_siram(tanaman, hari)
    label_p, selisih_p = status_pupuk(tanaman, hari)
    ditanam = parse_tanggal(tanaman.get("ditanam", ""))
    umur = (hari - ditanam).days if ditanam else None
    print(f"{tanaman['nama']} (id {tanaman['id']})")
    print(f"  Jenis    : {tanaman['jenis']}")
    print(f"  Lokasi   : {tanaman['lokasi']}")
    if umur is not None:
        print(f"  Umur     : {umur} hari (ditanam {tanaman['ditanam']})")
    print(f"  Siram    : tiap {tanaman['interval_siram']} hari, "
          f"terakhir {tanaman['terakhir_siram']}, "
          f"berikutnya {format_tanggal(tanggal_berikutnya(tanaman['terakhir_siram'], tanaman['interval_siram']))} "
          f"— {label} ({label_selisih(selisih)})")
    if tanaman.get("interval_pupuk"):
        print(f"  Pupuk    : tiap {tanaman['interval_pupuk']} hari, "
              f"terakhir {tanaman.get('terakhir_pupuk') or '-'}, "
              f"berikutnya {format_tanggal(tanggal_berikutnya(tanaman.get('terakhir_pupuk'), tanaman['interval_pupuk']))} "
              f"— {label_p} ({label_selisih(selisih_p)})")
    else:
        print("  Pupuk    : tidak dijadwalkan")
    if tanaman.get("catatan"):
        print(f"  Catatan  : {tanaman['catatan']}")
    riwayat = [r for r in data["riwayat"]
               if r["tanaman_id"] == tanaman["id"]][:5]
    if riwayat:
        print("  Riwayat  :")
        for entri in riwayat:
            print(f"    {entri['tanggal']} — {entri['aksi']}")
    return 0


def perintah_edit(args):
    data = muat_data()
    tanaman = cari_tanaman(data, args.pengenal)
    if tanaman is None:
        print(f"Tanaman '{args.pengenal}' tidak ditemukan.")
        return 1
    berubah = []
    if args.nama:
        tanaman["nama"] = args.nama.strip()
        berubah.append("nama")
    if args.jenis:
        tanaman["jenis"] = args.jenis.strip()
        berubah.append("jenis")
    if args.lokasi:
        tanaman["lokasi"] = args.lokasi.strip()
        berubah.append("lokasi")
    if args.siram is not None:
        if args.siram < 1:
            print("Interval siram minimal 1 hari.")
            return 1
        tanaman["interval_siram"] = args.siram
        berubah.append("interval siram")
    if args.pupuk is not None:
        if args.pupuk < 0:
            print("Interval pupuk tidak boleh negatif (0 = tidak dipupuk).")
            return 1
        tanaman["interval_pupuk"] = args.pupuk
        berubah.append("interval pupuk")
    if args.catatan is not None:
        tanaman["catatan"] = args.catatan.strip()
        berubah.append("catatan")
    if not berubah:
        print("Tidak ada yang diubah. Contoh:")
        print(f"  python3 tanaman.py edit {tanaman['id']} --siram 5 --lokasi \"Teras\"")
        return 1
    simpan_data(data)
    print(f"{tanaman['nama']} diperbarui: {', '.join(berubah)}.")
    return 0


def perintah_hapus(args):
    data = muat_data()
    tanaman = cari_tanaman(data, args.pengenal)
    if tanaman is None:
        print(f"Tanaman '{args.pengenal}' tidak ditemukan.")
        return 1
    if not args.ya:
        jawab = input(f"Hapus {tanaman['nama']} beserta riwayatnya? (y/n) ")
        if jawab.strip().lower() not in ("y", "ya"):
            print("Dibatalkan.")
            return 0
    data["tanaman"] = [t for t in data["tanaman"] if t["id"] != tanaman["id"]]
    data["riwayat"] = [r for r in data["riwayat"]
                       if r["tanaman_id"] != tanaman["id"]]
    simpan_data(data)
    print(f"{tanaman['nama']} dihapus.")
    return 0


def perintah_statistik(args):
    data = muat_data()
    hari = hari_ini()
    if not data["tanaman"]:
        print("Belum ada tanaman.")
        return 0
    total = len(data["tanaman"])
    telat = sum(1 for t in data["tanaman"]
                if (status_siram(t, hari)[1] or 99) < 0)
    perlu_hari_ini = sum(1 for t in data["tanaman"]
                         if status_siram(t, hari)[1] == 0)
    lokasi = {}
    for tanaman in data["tanaman"]:
        lokasi[tanaman["lokasi"]] = lokasi.get(tanaman["lokasi"], 0) + 1
    lokasi_terbanyak = max(lokasi.items(), key=lambda x: x[1])
    hitung_siram = {}
    hitung_pupuk = {}
    for entri in data["riwayat"]:
        if entri["aksi"] == "siram":
            hitung_siram[entri["tanaman_id"]] = \
                hitung_siram.get(entri["tanaman_id"], 0) + 1
        elif entri["aksi"] == "pupuk":
            hitung_pupuk[entri["tanaman_id"]] = \
                hitung_pupuk.get(entri["tanaman_id"], 0) + 1
    nama = {t["id"]: t["nama"] for t in data["tanaman"]}
    print("Statistik tanaman:")
    print(f"  Total tanaman        : {total}")
    print(f"  Perlu disiram hari ini: {perlu_hari_ini}")
    print(f"  Telat disiram        : {telat}")
    print(f"  Lokasi terbanyak     : {lokasi_terbanyak[0]} "
          f"({lokasi_terbanyak[1]} tanaman)")
    if hitung_siram:
        terbanyak = max(hitung_siram.items(), key=lambda x: x[1])
        print(f"  Paling sering disiram: {nama.get(terbanyak[0], '?')} "
              f"({terbanyak[1]}x tercatat)")
    if hitung_pupuk:
        terbanyak = max(hitung_pupuk.items(), key=lambda x: x[1])
        print(f"  Paling sering dipupuk: {nama.get(terbanyak[0], '?')} "
              f"({terbanyak[1]}x tercatat)")
    interval_rata = sum(t["interval_siram"] for t in data["tanaman"]) / total
    print(f"  Rata-rata interval siram: {interval_rata:.1f} hari")
    return 0


def perintah_riwayat(args):
    data = muat_data()
    if not data["riwayat"]:
        print("Belum ada riwayat perawatan.")
        return 0
    nama = {t["id"]: t["nama"] for t in data["tanaman"]}
    print(f"Riwayat perawatan ({args.jumlah} terakhir):")
    for entri in data["riwayat"][:args.jumlah]:
        print(f"  {entri['tanggal']} — {nama.get(entri['tanaman_id'], '?')} "
              f"({entri['aksi']})")
    return 0


def perintah_saran(args):
    jenis = args.jenis.strip().lower()
    if jenis in SARAN_SIRAM:
        print(f"Saran interval siram untuk {args.jenis}: "
              f"tiap {SARAN_SIRAM[jenis]} hari.")
        print("Ini hanya saran awal — sesuaikan dengan cahaya, pot, "
              "dan media tanam di rumahmu.")
    else:
        print(f"Belum ada saran untuk '{args.jenis}'. Daftar jenis yang dikenal:")
        print("  " + ", ".join(sorted(SARAN_SIRAM)))
    return 0


def perintah_reset(args):
    if not args.ya:
        jawab = input("Hapus SEMUA tanaman dan riwayat? (y/n) ")
        if jawab.strip().lower() not in ("y", "ya"):
            print("Dibatalkan.")
            return 0
    simpan_data({"tanaman": [], "riwayat": []})
    print("Semua data tanaman dihapus.")
    return 0


def perintah_daftar_perintah(args):
    print("Perintah yang tersedia:")
    print()
    print("  tambah \"Nama\" --jenis ... --lokasi ... --siram N [--pupuk N]")
    print("      Tambah tanaman baru (interval siram dalam hari).")
    print("  daftar [--status perlu|telat|sehat] [--urut siram]")
    print("      Lihat semua tanaman beserta status siram dan pupuknya.")
    print("  siram <id/nama> [--tanggal YYYY-MM-DD]")
    print("      Catat tanaman sudah disiram.")
    print("  pupuk <id/nama> [--tanggal YYYY-MM-DD]")
    print("      Catat tanaman sudah dipupuk.")
    print("  jadwal [--hari N]")
    print("      Jadwal siram dan pupuk N hari ke depan (default 7).")
    print("  ingat")
    print("      Pengingat tanaman yang perlu disiram/dipupuk hari ini.")
    print("  detail <id/nama>")
    print("      Detail satu tanaman beserta riwayat terakhirnya.")
    print("  edit <id/nama> [--nama ...] [--jenis ...] [--lokasi ...]")
    print("      [--siram N] [--pupuk N] [--catatan ...]")
    print("  hapus <id/nama> [--ya]")
    print("      Hapus tanaman beserta riwayatnya.")
    print("  statistik")
    print("      Ringkasan jumlah tanaman, yang telat, dan lokasi terbanyak.")
    print("  riwayat [--jumlah N]")
    print("      Riwayat perawatan terakhir.")
    print("  saran \"jenis tanaman\"")
    print("      Saran interval siram untuk jenis tanaman yang dikenal.")
    print("  reset [--ya]")
    print("      Hapus semua data tanaman.")
    print()
    print("Tanaman bisa dipanggil dengan nomor id atau namanya, misal:")
    print('  python3 tanaman.py siram Monstera')
    return 0


# ---------------------------------------------------------------------------
# Mode interaktif
# ---------------------------------------------------------------------------

def baca_teks(prompt, default=""):
    teks = input(prompt).strip()
    return teks if teks else default


def baca_int(prompt, default=None, minimum=None):
    while True:
        teks = input(prompt).strip()
        if not teks and default is not None:
            return default
        try:
            nilai = int(teks)
        except ValueError:
            print("Masukkan angka bulat.")
            continue
        if minimum is not None and nilai < minimum:
            print(f"Minimal {minimum}.")
            continue
        return nilai


def menu_interaktif():
    while True:
        print()
        print("=== Pencatat Tanaman ===")
        print("1. Tambah tanaman")
        print("2. Daftar tanaman")
        print("3. Catat siram")
        print("4. Catat pupuk")
        print("5. Jadwal perawatan")
        print("6. Pengingat hari ini")
        print("7. Detail tanaman")
        print("8. Statistik")
        print("9. Riwayat perawatan")
        print("10. Saran interval siram")
        print("0. Keluar")
        pilihan = input("Pilih (0-10): ").strip()
        if pilihan == "0":
            print("Sampai jumpa, jangan lupa siram tanamanmu!")
            return 0
        if pilihan == "1":
            nama = baca_teks("Nama tanaman: ")
            jenis = baca_teks("Jenis (boleh kosong): ")
            lokasi = baca_teks("Lokasi (boleh kosong): ")
            siram = baca_int("Interval siram (hari): ", minimum=1)
            pupuk = baca_int("Interval pupuk (hari, 0 = tidak dipupuk): ",
                             default=0, minimum=0)
            args = argparse.Namespace(
                nama=nama, jenis=jenis, lokasi=lokasi, siram=siram,
                pupuk=pupuk, terakhir_siram=None, terakhir_pupuk=None,
                ditanam=None, catatan="")
            perintah_tambah(args)
        elif pilihan == "2":
            perintah_daftar(argparse.Namespace(status="semua", urut="nama"))
        elif pilihan == "3":
            pengenal = baca_teks("Nomor/nama tanaman: ")
            perintah_siram(argparse.Namespace(pengenal=pengenal,
                                              tanggal=None))
        elif pilihan == "4":
            pengenal = baca_teks("Nomor/nama tanaman: ")
            perintah_pupuk(argparse.Namespace(pengenal=pengenal,
                                              tanggal=None))
        elif pilihan == "5":
            hari = baca_int("Lihat jadwal berapa hari ke depan? ",
                            default=7, minimum=1)
            perintah_jadwal(argparse.Namespace(hari=hari))
        elif pilihan == "6":
            perintah_ingat(argparse.Namespace())
        elif pilihan == "7":
            pengenal = baca_teks("Nomor/nama tanaman: ")
            perintah_detail(argparse.Namespace(pengenal=pengenal))
        elif pilihan == "8":
            perintah_statistik(argparse.Namespace())
        elif pilihan == "9":
            perintah_riwayat(argparse.Namespace(jumlah=10))
        elif pilihan == "10":
            jenis = baca_teks("Jenis tanaman: ")
            perintah_saran(argparse.Namespace(jenis=jenis))
        else:
            print("Pilihan tidak dikenal, coba lagi.")
    return 0


# ---------------------------------------------------------------------------
# Argumen baris perintah
# ---------------------------------------------------------------------------

def bangun_parser():
    parser = argparse.ArgumentParser(
        description="Pencatat Tanaman — jadwal siram dan pupuk tanaman hias.")
    parser.add_argument("--daftar", action="store_true",
                        help="tampilkan daftar perintah lalu keluar")
    sub = parser.add_subparsers(dest="perintah")

    p_tambah = sub.add_parser("tambah", help="tambah tanaman baru")
    p_tambah.add_argument("nama", help="nama tanaman")
    p_tambah.add_argument("--jenis", default="",
                          help="jenis tanaman, misal Monstera deliciosa")
    p_tambah.add_argument("--lokasi", default="",
                          help="lokasi tanaman, misal Ruang tamu")
    p_tambah.add_argument("--siram", type=int, default=7,
                          help="interval siram dalam hari (default 7)")
    p_tambah.add_argument("--pupuk", type=int, default=0,
                          help="interval pupuk dalam hari, 0 = tidak dipupuk")
    p_tambah.add_argument("--terakhir-siram", default=None,
                          help="tanggal terakhir disiram YYYY-MM-DD")
    p_tambah.add_argument("--terakhir-pupuk", default=None,
                          help="tanggal terakhir dipupuk YYYY-MM-DD")
    p_tambah.add_argument("--ditanam", default=None,
                          help="tanggal tanam YYYY-MM-DD")
    p_tambah.add_argument("--catatan", default="",
                          help="catatan tentang tanaman ini")
    p_tambah.set_defaults(func=perintah_tambah)

    p_daftar = sub.add_parser("daftar", help="daftar tanaman")
    p_daftar.add_argument("--status", choices=["semua", "perlu", "telat",
                                               "sehat"], default="semua")
    p_daftar.add_argument("--urut", choices=["nama", "siram"], default="nama")
    p_daftar.set_defaults(func=perintah_daftar)

    p_siram = sub.add_parser("siram", help="catat tanaman sudah disiram")
    p_siram.add_argument("pengenal", help="nomor id atau nama tanaman")
    p_siram.add_argument("--tanggal", default=None,
                         help="tanggal siram YYYY-MM-DD (default hari ini)")
    p_siram.set_defaults(func=perintah_siram)

    p_pupuk = sub.add_parser("pupuk", help="catat tanaman sudah dipupuk")
    p_pupuk.add_argument("pengenal", help="nomor id atau nama tanaman")
    p_pupuk.add_argument("--tanggal", default=None,
                         help="tanggal pupuk YYYY-MM-DD (default hari ini)")
    p_pupuk.set_defaults(func=perintah_pupuk)

    p_jadwal = sub.add_parser("jadwal", help="jadwal perawatan ke depan")
    p_jadwal.add_argument("--hari", type=int, default=7,
                          help="rentang hari ke depan (default 7)")
    p_jadwal.set_defaults(func=perintah_jadwal)

    p_ingat = sub.add_parser("ingat", help="pengingat perawatan hari ini")
    p_ingat.set_defaults(func=perintah_ingat)

    p_detail = sub.add_parser("detail", help="detail satu tanaman")
    p_detail.add_argument("pengenal", help="nomor id atau nama tanaman")
    p_detail.set_defaults(func=perintah_detail)

    p_edit = sub.add_parser("edit", help="ubah data tanaman")
    p_edit.add_argument("pengenal", help="nomor id atau nama tanaman")
    p_edit.add_argument("--nama", default=None)
    p_edit.add_argument("--jenis", default=None)
    p_edit.add_argument("--lokasi", default=None)
    p_edit.add_argument("--siram", type=int, default=None,
                        help="interval siram baru dalam hari")
    p_edit.add_argument("--pupuk", type=int, default=None,
                        help="interval pupuk baru dalam hari, 0 = tidak dipupuk")
    p_edit.add_argument("--catatan", default=None)
    p_edit.set_defaults(func=perintah_edit)

    p_hapus = sub.add_parser("hapus", help="hapus tanaman")
    p_hapus.add_argument("pengenal", help="nomor id atau nama tanaman")
    p_hapus.add_argument("--ya", action="store_true",
                         help="hapus tanpa konfirmasi")
    p_hapus.set_defaults(func=perintah_hapus)

    p_stat = sub.add_parser("statistik", help="statistik tanaman")
    p_stat.set_defaults(func=perintah_statistik)

    p_riwayat = sub.add_parser("riwayat", help="riwayat perawatan")
    p_riwayat.add_argument("--jumlah", type=int, default=10)
    p_riwayat.set_defaults(func=perintah_riwayat)

    p_saran = sub.add_parser("saran", help="saran interval siram")
    p_saran.add_argument("jenis", help="jenis tanaman")
    p_saran.set_defaults(func=perintah_saran)

    p_reset = sub.add_parser("reset", help="hapus semua data tanaman")
    p_reset.add_argument("--ya", action="store_true",
                         help="hapus tanpa konfirmasi")
    p_reset.set_defaults(func=perintah_reset)

    return parser


def main(argv=None):
    parser = bangun_parser()
    args = parser.parse_args(argv)
    if args.daftar:
        return perintah_daftar_perintah(args)
    if not getattr(args, "func", None):
        return menu_interaktif()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
