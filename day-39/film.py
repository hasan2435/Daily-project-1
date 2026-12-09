#!/usr/bin/env python3
"""Pencatat Film & Serial di terminal.

Catat film dan serial yang ingin ditonton, sedang ditonton, atau
sudah ditonton. Beri rating 1-10 dan ulasan singkat, cari berdasarkan
judul atau genre, dan pantau statistik tontonan: total judul,
rata-rata rating, genre favorit, dan progres target tontonan bulanan.

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

Cara memakai:
    python3 film.py                      (mode interaktif)
    python3 film.py tambah --judul "Dune" --jenis film --genre fiksi-ilmiah --tahun 2021
    python3 film.py daftar
    python3 film.py daftar --status sudah --urut rating
    python3 film.py cari dune
    python3 film.py tonton 1 --rating 9 --ulasan "Sangat seru"
    python3 film.py rating 2 8.5
    python3 film.py ubah 3
    python3 film.py hapus 4 --ya
    python3 film.py statistik
    python3 film.py target 6
    python3 film.py reset --ya
    python3 film.py --daftar
"""

import argparse
import json
import os
import sys
from datetime import date

DATA_FILE = "film.json"

JENIS = ("film", "serial")
STATUS = ("ingin", "sedang", "sudah")
LABEL_STATUS = {
    "ingin": "Ingin ditonton",
    "sedang": "Sedang ditonton",
    "sudah": "Sudah ditonton",
}
LABEL_JENIS = {"film": "Film", "serial": "Serial"}
TARGET_DEFAULT = 4


def muat_data():
    """Baca data dari berkas JSON; kembalikan struktur data baru bila belum ada."""
    if not os.path.exists(DATA_FILE):
        return {"target_bulanan": TARGET_DEFAULT, "entri": []}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        print(f"Peringatan: {DATA_FILE} rusak atau tidak bisa dibaca; memakai data kosong.")
        return {"target_bulanan": TARGET_DEFAULT, "entri": []}
    if not isinstance(data, dict):
        return {"target_bulanan": TARGET_DEFAULT, "entri": []}
    data.setdefault("target_bulanan", TARGET_DEFAULT)
    data.setdefault("entri", [])
    return data


def simpan_data(data):
    """Tulis data ke berkas JSON."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def id_berikutnya(entri):
    """Nomor id baru: satu lebih besar dari id terbesar yang ada."""
    return max((e["id"] for e in entri), default=0) + 1


def cari_entri(entri, entri_id):
    """Kembalikan entri dengan id tertentu, atau None bila tidak ada."""
    for e in entri:
        if e["id"] == entri_id:
            return e
    return None


def validasi_rating(teks):
    """Ubah teks menjadi rating 0-10, atau None bila tidak valid."""
    try:
        nilai = float(teks.replace(",", "."))
    except (ValueError, AttributeError):
        return None
    if 0 <= nilai <= 10:
        return nilai
    return None


def validasi_tanggal(teks):
    """Periksa format tanggal YYYY-MM-DD; kembalikan teks atau None."""
    if not teks:
        return None
    try:
        tahun, bulan, hari = (int(b) for b in teks.split("-"))
        date(tahun, bulan, hari)
    except (ValueError, TypeError):
        return None
    return teks


def validasi_tahun(teks):
    """Ubah teks menjadi tahun yang masuk akal, atau None."""
    if teks is None or teks == "":
        return None
    try:
        tahun = int(teks)
    except ValueError:
        return None
    if 1888 <= tahun <= date.today().year + 2:
        return tahun
    return None


def format_rating(entri):
    """Tampilkan rating sebagai '8,5/10' atau '-' bila belum ada."""
    if entri.get("rating") is None:
        return "-"
    nilai = entri["rating"]
    teks = f"{nilai:g}".replace(".", ",")
    return f"{teks}/10"


def format_entri(e):
    """Satu baris ringkas untuk satu entri."""
    tahun = f" ({e['tahun']})" if e.get("tahun") else ""
    return (
        f"[{e['id']}] {e['judul']}{tahun} — {LABEL_JENIS[e['jenis']]} "
        f"| {e['genre']} | {LABEL_STATUS[e['status']]} "
        f"| Rating: {format_rating(e)}"
    )


def tampilkan_detail(e):
    """Tampilkan semua detail satu entri."""
    print(f"\n[{e['id']}] {e['judul']}")
    print(f"  Jenis   : {LABEL_JENIS[e['jenis']]}")
    print(f"  Genre   : {e['genre']}")
    print(f"  Tahun   : {e['tahun'] if e.get('tahun') else '-'}")
    print(f"  Status  : {LABEL_STATUS[e['status']]}")
    print(f"  Rating  : {format_rating(e)}")
    print(f"  Ulasan  : {e['ulasan'] if e.get('ulasan') else '-'}")
    tanggal = e.get("tanggal_tonton")
    print(f"  Ditonton: {tanggal if tanggal else '-'}")
    print(f"  Ditambahkan: {e['ditambahkan']}")


def tambah_entri(data, args):
    """Tambah satu film atau serial baru."""
    judul = (args.judul or "").strip()
    if not judul:
        judul = input("Judul film/serial: ").strip()
    if not judul:
        print("Judul tidak boleh kosong.")
        return 1

    jenis = (args.jenis or "").lower()
    if jenis not in JENIS:
        pilihan = input("Jenis (film/serial) [film]: ").strip().lower() or "film"
        jenis = pilihan if pilihan in JENIS else "film"

    genre = (args.genre or "").strip()
    if not genre:
        genre = input("Genre (mis. drama, komedi, aksi): ").strip() or "Lainnya"

    tahun = validasi_tahun(args.tahun)
    if args.tahun and tahun is None:
        print(f"Tahun '{args.tahun}' tidak valid; disimpan tanpa tahun.")
    if tahun is None and not args.judul:
        teks_tahun = input("Tahun rilis (kosongkan bila tidak tahu): ").strip()
        tahun = validasi_tahun(teks_tahun)

    status = (args.status or "").lower()
    if status not in STATUS:
        status = "ingin"

    entri = {
        "id": id_berikutnya(data["entri"]),
        "judul": judul,
        "jenis": jenis,
        "genre": genre,
        "tahun": tahun,
        "status": status,
        "rating": None,
        "ulasan": "",
        "tanggal_tonton": None,
        "ditambahkan": date.today().isoformat(),
    }
    data["entri"].append(entri)
    simpan_data(data)
    print(f"\nDitambahkan: {format_entri(entri)}")
    return 0


def daftar_entri(data, args):
    """Tampilkan daftar entri, dengan filter dan pengurutan."""
    hasil = list(data["entri"])
    if args.status:
        status = args.status.lower()
        if status not in STATUS:
            print(f"Status tidak dikenal: {args.status} (pilih: ingin, sedang, sudah).")
            return 1
        hasil = [e for e in hasil if e["status"] == status]
    if args.jenis:
        jenis = args.jenis.lower()
        if jenis not in JENIS:
            print(f"Jenis tidak dikenal: {args.jenis} (pilih: film, serial).")
            return 1
        hasil = [e for e in hasil if e["jenis"] == jenis]
    if args.genre:
        kata = args.genre.lower()
        hasil = [e for e in hasil if kata in e["genre"].lower()]

    urut = (args.urut or "terbaru").lower()
    if urut == "judul":
        hasil.sort(key=lambda e: e["judul"].lower())
    elif urut == "rating":
        hasil.sort(key=lambda e: (e["rating"] is None, -(e["rating"] or 0)))
    elif urut == "tahun":
        hasil.sort(key=lambda e: (e["tahun"] is None, e["tahun"] or 0), reverse=True)
    else:  # terbaru: id terbesar dulu
        hasil.sort(key=lambda e: e["id"], reverse=True)

    if not hasil:
        print("Belum ada entri yang cocok. Tambah dulu dengan perintah 'tambah'.")
        return 0
    print(f"\n{len(hasil)} judul:")
    for e in hasil:
        print("  " + format_entri(e))
    return 0


def cari_judul(data, args):
    """Cari entri berdasarkan judul atau genre."""
    kata = (args.kata or "").strip().lower()
    if not kata:
        print("Berikan kata kunci pencarian, contoh: film.py cari dune")
        return 1
    hasil = [
        e for e in data["entri"]
        if kata in e["judul"].lower() or kata in e["genre"].lower()
    ]
    if not hasil:
        print(f"Tidak ditemukan judul atau genre yang mengandung '{args.kata}'.")
        return 0
    print(f"\nDitemukan {len(hasil)} judul:")
    for e in hasil:
        print("  " + format_entri(e))
    return 0


def tandai_tonton(data, args):
    """Tandai entri sudah ditonton, lengkap dengan rating dan ulasan."""
    entri = cari_entri(data["entri"], args.id)
    if entri is None:
        print(f"Tidak ada entri dengan id {args.id}.")
        return 1
    rating = None
    if args.rating is not None:
        rating = validasi_rating(str(args.rating))
        if rating is None:
            print(f"Rating '{args.rating}' tidak valid (harus 0-10).")
            return 1
    tanggal = args.tanggal or date.today().isoformat()
    if validasi_tanggal(tanggal) is None:
        print(f"Tanggal '{tanggal}' tidak valid (format: YYYY-MM-DD).")
        return 1
    entri["status"] = "sudah"
    entri["tanggal_tonton"] = tanggal
    if rating is not None:
        entri["rating"] = rating
    if args.ulasan:
        entri["ulasan"] = args.ulasan.strip()
    simpan_data(data)
    print(f"\nDitandai sudah ditonton: {format_entri(entri)}")
    if entri.get("ulasan"):
        print(f"  Ulasan: {entri['ulasan']}")
    return 0


def beri_rating(data, args):
    """Beri atau ubah rating dan ulasan satu entri."""
    entri = cari_entri(data["entri"], args.id)
    if entri is None:
        print(f"Tidak ada entri dengan id {args.id}.")
        return 1
    rating = validasi_rating(str(args.nilai))
    if rating is None:
        print(f"Rating '{args.nilai}' tidak valid (harus 0-10).")
        return 1
    entri["rating"] = rating
    if args.ulasan:
        entri["ulasan"] = args.ulasan.strip()
    if entri["status"] != "sudah":
        entri["status"] = "sudah"
    if not entri.get("tanggal_tonton"):
        entri["tanggal_tonton"] = date.today().isoformat()
    simpan_data(data)
    print(f"\nRating disimpan: {format_entri(entri)}")
    return 0


def ubah_entri(data, args):
    """Ubah data satu entri secara interaktif."""
    entri = cari_entri(data["entri"], args.id)
    if entri is None:
        print(f"Tidak ada entri dengan id {args.id}.")
        return 1
    print("\nKosongkan jawaban untuk mempertahankan nilai lama.")
    tampilkan_detail(entri)

    judul = input(f"Judul [{entri['judul']}]: ").strip()
    if judul:
        entri["judul"] = judul
    jenis = input(f"Jenis (film/serial) [{entri['jenis']}]: ").strip().lower()
    if jenis in JENIS:
        entri["jenis"] = jenis
    genre = input(f"Genre [{entri['genre']}]: ").strip()
    if genre:
        entri["genre"] = genre
    tahun_teks = input(f"Tahun [{entri['tahun'] or ''}]: ").strip()
    if tahun_teks:
        tahun = validasi_tahun(tahun_teks)
        if tahun is not None:
            entri["tahun"] = tahun
        else:
            print(f"Tahun '{tahun_teks}' tidak valid; tahun tidak diubah.")
    status = input(f"Status (ingin/sedang/sudah) [{entri['status']}]: ").strip().lower()
    if status in STATUS:
        entri["status"] = status
        if status == "sudah" and not entri.get("tanggal_tonton"):
            entri["tanggal_tonton"] = date.today().isoformat()
    rating_teks = input(f"Rating 0-10 [{format_rating(entri)}]: ").strip()
    if rating_teks:
        rating = validasi_rating(rating_teks)
        if rating is not None:
            entri["rating"] = rating
        else:
            print(f"Rating '{rating_teks}' tidak valid; rating tidak diubah.")
    ulasan = input(f"Ulasan [{entri['ulasan'] or ''}]: ").strip()
    if ulasan:
        entri["ulasan"] = ulasan
    simpan_data(data)
    print("\nEntri diperbarui:")
    tampilkan_detail(entri)
    return 0


def hapus_entri(data, args):
    """Hapus satu entri berdasarkan id."""
    entri = cari_entri(data["entri"], args.id)
    if entri is None:
        print(f"Tidak ada entri dengan id {args.id}.")
        return 1
    if not args.ya:
        tampilkan_detail(entri)
        jawab = input("\nHapus entri ini? (y/n): ").strip().lower()
        if jawab not in ("y", "ya"):
            print("Dibatalkan.")
            return 0
    data["entri"] = [e for e in data["entri"] if e["id"] != args.id]
    simpan_data(data)
    print(f"Entri '{entri['judul']}' sudah dihapus.")
    return 0


def atur_target(data, args):
    """Atur target jumlah tontonan per bulan."""
    if args.jumlah < 0 or args.jumlah > 100:
        print("Target harus antara 0 dan 100 judul per bulan.")
        return 1
    data["target_bulanan"] = args.jumlah
    simpan_data(data)
    if args.jumlah == 0:
        print("Target bulanan dimatikan.")
    else:
        print(f"Target tontonan: {args.jumlah} judul per bulan.")
    return 0


def tampilkan_statistik(data, args):
    """Tampilkan statistik tontonan dan progres target bulan berjalan."""
    entri = data["entri"]
    hari_ini = date.today()
    bulan = args.bulan or hari_ini.strftime("%Y-%m")
    try:
        tahun_b, bulan_b = (int(b) for b in bulan.split("-"))
        date(tahun_b, bulan_b, 1)
    except (ValueError, TypeError):
        print(f"Bulan '{bulan}' tidak valid (format: YYYY-MM).")
        return 1

    sudah = [e for e in entri if e["status"] == "sudah"]
    sedang = [e for e in entri if e["status"] == "sedang"]
    ingin = [e for e in entri if e["status"] == "ingin"]
    berating = [e for e in sudah if e.get("rating") is not None]
    rata = sum(e["rating"] for e in berating) / len(berating) if berating else None

    print("\n=== Statistik Tontonan ===")
    print(f"Total judul        : {len(entri)}")
    print(f"Sudah ditonton     : {len(sudah)}")
    print(f"Sedang ditonton    : {len(sedang)}")
    print(f"Ingin ditonton     : {len(ingin)}")
    if rata is not None:
        print(f"Rata-rata rating   : {rata:.1f}/10 dari {len(berating)} judul".replace(".", ","))
    else:
        print("Rata-rata rating   : - (belum ada rating)")

    if sudah:
        # Genre dengan judul sudah ditonton terbanyak.
        hitung_genre = {}
        for e in sudah:
            hitung_genre[e["genre"]] = hitung_genre.get(e["genre"], 0) + 1
        favorit = sorted(hitung_genre.items(), key=lambda kv: (-kv[1], kv[0].lower()))
        print("Genre teratas      : " + ", ".join(f"{g} ({n})" for g, n in favorit[:3]))
        # Judul dengan rating tertinggi.
        terbaik = sorted(berating, key=lambda e: (-e["rating"], e["judul"].lower()))[:3]
        print("Rating tertinggi   :")
        for e in terbaik:
            print(f"  - {e['judul']} ({format_rating(e)})")

    # Progres target bulan berjalan.
    target = data.get("target_bulanan", TARGET_DEFAULT)
    bulan_ini = [e for e in sudah
                 if (e.get("tanggal_tonton") or "").startswith(bulan)]
    print(f"\nTarget bulan {bulan}: {len(bulan_ini)} dari {target} judul")
    if target > 0:
        persen = min(100, len(bulan_ini) * 100 // target)
        bar = "#" * (persen // 10) + "-" * (10 - persen // 10)
        print(f"[{bar}] {persen}%")
        if len(bulan_ini) >= target:
            print("Target bulan ini tercapai!")
        else:
            print(f"Kurang {target - len(bulan_ini)} judul lagi.")
    return 0


def menu_interaktif(data):
    """Menu angka untuk pemakaian interaktif."""
    while True:
        print("\n=== Pencatat Film & Serial ===")
        print("1. Tambah film/serial")
        print("2. Lihat daftar")
        print("3. Cari judul/genre")
        print("4. Tandai sudah ditonton")
        print("5. Beri rating")
        print("6. Ubah entri")
        print("7. Hapus entri")
        print("8. Statistik & target bulanan")
        print("9. Atur target bulanan")
        print("0. Keluar")
        pilihan = input("Pilih menu (0-9): ").strip()
        if pilihan == "0":
            print("Sampai jumpa!")
            return 0
        if pilihan == "1":
            tambah_entri(data, argparse.Namespace(
                judul=None, jenis=None, genre=None, tahun=None, status=None))
        elif pilihan == "2":
            daftar_entri(data, argparse.Namespace(
                status=None, jenis=None, genre=None, urut="terbaru"))
        elif pilihan == "3":
            kata = input("Kata kunci judul/genre: ").strip()
            cari_judul(data, argparse.Namespace(kata=kata))
        elif pilihan == "4":
            try:
                entri_id = int(input("Id entri: ").strip())
            except ValueError:
                print("Id harus berupa angka.")
                continue
            rating = input("Rating 0-10 (kosongkan bila belum mau menilai): ").strip()
            ulasan = input("Ulasan singkat (boleh kosong): ").strip()
            tandai_tonton(data, argparse.Namespace(
                id=entri_id,
                rating=rating if rating else None,
                ulasan=ulasan or None,
                tanggal=None))
        elif pilihan == "5":
            try:
                entri_id = int(input("Id entri: ").strip())
                nilai = input("Rating 0-10: ").strip()
            except ValueError:
                print("Id dan rating harus berupa angka.")
                continue
            ulasan = input("Ulasan singkat (boleh kosong): ").strip()
            beri_rating(data, argparse.Namespace(
                id=entri_id, nilai=nilai, ulasan=ulasan or None))
        elif pilihan == "6":
            try:
                entri_id = int(input("Id entri: ").strip())
            except ValueError:
                print("Id harus berupa angka.")
                continue
            ubah_entri(data, argparse.Namespace(id=entri_id))
        elif pilihan == "7":
            try:
                entri_id = int(input("Id entri: ").strip())
            except ValueError:
                print("Id harus berupa angka.")
                continue
            hapus_entri(data, argparse.Namespace(id=entri_id, ya=False))
        elif pilihan == "8":
            tampilkan_statistik(data, argparse.Namespace(bulan=None))
        elif pilihan == "9":
            try:
                jumlah = int(input("Target judul per bulan (0 untuk mematikan): ").strip())
            except ValueError:
                print("Target harus berupa angka.")
                continue
            atur_target(data, argparse.Namespace(jumlah=jumlah))
        else:
            print("Pilihan tidak dikenal; pilih 0-9.")


def buat_parser():
    """Bangun parser perintah baris."""
    parser = argparse.ArgumentParser(
        description="Pencatat Film & Serial di terminal.")
    parser.add_argument("--daftar", action="store_true",
                        help="tampilkan daftar perintah lalu keluar")
    sub = parser.add_subparsers(dest="perintah")

    p = sub.add_parser("tambah", help="tambah film atau serial baru")
    p.add_argument("--judul")
    p.add_argument("--jenis", choices=JENIS)
    p.add_argument("--genre")
    p.add_argument("--tahun")
    p.add_argument("--status", choices=STATUS)

    p = sub.add_parser("daftar", help="lihat daftar film dan serial")
    p.add_argument("--status", choices=STATUS)
    p.add_argument("--jenis", choices=JENIS)
    p.add_argument("--genre")
    p.add_argument("--urut", choices=("terbaru", "judul", "rating", "tahun"),
                   default="terbaru")

    p = sub.add_parser("cari", help="cari berdasarkan judul atau genre")
    p.add_argument("kata")

    p = sub.add_parser("tonton", help="tandai sudah ditonton")
    p.add_argument("id", type=int)
    p.add_argument("--rating")
    p.add_argument("--ulasan")
    p.add_argument("--tanggal", help="format YYYY-MM-DD, default hari ini")

    p = sub.add_parser("rating", help="beri atau ubah rating")
    p.add_argument("id", type=int)
    p.add_argument("nilai")
    p.add_argument("--ulasan")

    p = sub.add_parser("ubah", help="ubah entri secara interaktif")
    p.add_argument("id", type=int)

    p = sub.add_parser("hapus", help="hapus satu entri")
    p.add_argument("id", type=int)
    p.add_argument("--ya", action="store_true",
                   help="hapus tanpa konfirmasi")

    p = sub.add_parser("statistik", help="tampilkan statistik tontonan")
    p.add_argument("--bulan", help="bulan target, format YYYY-MM")

    p = sub.add_parser("target", help="atur target tontonan per bulan")
    p.add_argument("jumlah", type=int)

    p = sub.add_parser("reset", help="hapus semua data tersimpan")
    p.add_argument("--ya", action="store_true",
                   help="reset tanpa konfirmasi")

    return parser


def tampilkan_daftar_perintah(parser):
    """Tampilkan ringkasan perintah yang tersedia."""
    print("Perintah yang tersedia:")
    print("  tambah    --judul ... --jenis film/serial --genre ... --tahun ... --status ingin/sedang/sudah")
    print("  daftar    [--status ingin/sedang/sudah] [--jenis film/serial] [--genre ...] [--urut terbaru/judul/rating/tahun]")
    print("  cari      <kata>")
    print("  tonton    <id> [--rating 0-10] [--ulasan ...] [--tanggal YYYY-MM-DD]")
    print("  rating    <id> <nilai 0-10> [--ulasan ...]")
    print("  ubah      <id>")
    print("  hapus     <id> [--ya]")
    print("  statistik [--bulan YYYY-MM]")
    print("  target    <jumlah>")
    print("  reset     --ya")
    print("Jalankan tanpa argumen untuk mode interaktif.")


def main(argv=None):
    parser = buat_parser()
    args = parser.parse_args(argv)
    if args.daftar:
        tampilkan_daftar_perintah(parser)
        return 0

    data = muat_data()

    if args.perintah is None:
        return menu_interaktif(data)
    if args.perintah == "tambah":
        return tambah_entri(data, args)
    if args.perintah == "daftar":
        return daftar_entri(data, args)
    if args.perintah == "cari":
        return cari_judul(data, args)
    if args.perintah == "tonton":
        return tandai_tonton(data, args)
    if args.perintah == "rating":
        return beri_rating(data, args)
    if args.perintah == "ubah":
        return ubah_entri(data, args)
    if args.perintah == "hapus":
        return hapus_entri(data, args)
    if args.perintah == "statistik":
        return tampilkan_statistik(data, args)
    if args.perintah == "target":
        return atur_target(data, args)
    if args.perintah == "reset":
        if not args.ya:
            jawab = input("Hapus SEMUA data film dan serial? (y/n): ").strip().lower()
            if jawab not in ("y", "ya"):
                print("Dibatalkan.")
                return 0
        simpan_data({"target_bulanan": TARGET_DEFAULT, "entri": []})
        print("Semua data sudah dihapus.")
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
