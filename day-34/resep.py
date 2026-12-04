#!/usr/bin/env python3
"""Pencatat Resep Masakan — Day 34 Daily Project 1.

Catat resep masakan beserta bahan dan langkahnya, cari resep
berdasarkan nama atau bahan yang ada di dapur, ubah takaran bahan
sesuai jumlah porsi, dan buat daftar belanja gabungan dari beberapa
resep sekaligus.

Fitur:

    - Tambah resep dengan kategori, jumlah porsi, waktu masak,
      bahan (nama:jumlah:satuan), langkah, dan catatan.
    - Daftar resep, filter per kategori atau hanya yang favorit.
    - Lihat detail resep lengkap dengan bahan dan langkah.
    - Cari resep berdasarkan nama atau bahan.
    - Skala bahan otomatis sesuai jumlah porsi yang diinginkan.
    - Daftar belanja gabungan dari beberapa resep (bahan yang
      sama dengan satuan yang sama digabung jumlahnya).
    - Tandai resep favorit dan pilih resep acak untuk hari ini.
    - Tiga resep contoh siap ditambahkan dengan perintah `contoh`.
    - Statistik: jumlah resep per kategori, total bahan, dan
      resep favorit.

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

Cara menjalankan:

    python3 resep.py
    python3 resep.py tambah "Nasi Goreng" --kategori "makan malam" \\
        --porsi 2 --waktu 20 \\
        --bahan "Nasi putih:400:gram,Bawang merah:5:siung,Telur:2:butir" \\
        --langkah "Tumis bawang sampai harum|Masukkan telur, orak-arik|Masukkan nasi, aduk rata"
    python3 resep.py daftar
    python3 resep.py detail 1
    python3 resep.py cari ayam
    python3 resep.py skala 1 --porsi 4
    python3 resep.py belanja 1 2
    python3 resep.py acak
    python3 resep.py statistik
"""

import argparse
import json
import os
import random
import sys

DATA_FILE = "resep.json"

KATEGORI = [
    "sarapan",
    "makan siang",
    "makan malam",
    "camilan",
    "minuman",
    "dessert",
    "lainnya",
]

RESEP_CONTOH = [
    {
        "nama": "Nasi Goreng Sederhana",
        "kategori": "makan malam",
        "porsi": 2,
        "waktu": 20,
        "bahan": [
            {"nama": "Nasi putih", "jumlah": 400, "satuan": "gram"},
            {"nama": "Telur", "jumlah": 2, "satuan": "butir"},
            {"nama": "Bawang merah", "jumlah": 5, "satuan": "siung"},
            {"nama": "Bawang putih", "jumlah": 3, "satuan": "siung"},
            {"nama": "Kecap manis", "jumlah": 2, "satuan": "sdm"},
            {"nama": "Minyak goreng", "jumlah": 2, "satuan": "sdm"},
            {"nama": "Garam", "jumlah": None, "satuan": "secukupnya"},
            {"nama": "Daun bawang", "jumlah": 1, "satuan": "batang"},
        ],
        "langkah": [
            "Panaskan minyak, tumis bawang merah dan bawang putih sampai harum.",
            "Masukkan telur, orak-arik sampai setengah matang.",
            "Masukkan nasi putih, aduk rata dengan api besar.",
            "Tambahkan kecap manis dan garam, aduk sampai tercampur rata.",
            "Taburi daun bawang, sajikan selagi hangat.",
        ],
        "catatan": "Nasi sisa semalam lebih bagus karena tidak lembek.",
        "favorit": True,
    },
    {
        "nama": "Sayur Sop Ayam",
        "kategori": "makan siang",
        "porsi": 4,
        "waktu": 30,
        "bahan": [
            {"nama": "Ayam", "jumlah": 500, "satuan": "gram"},
            {"nama": "Wortel", "jumlah": 2, "satuan": "buah"},
            {"nama": "Kentang", "jumlah": 2, "satuan": "buah"},
            {"nama": "Buncis", "jumlah": 100, "satuan": "gram"},
            {"nama": "Bawang putih", "jumlah": 3, "satuan": "siung"},
            {"nama": "Daun bawang", "jumlah": 2, "satuan": "batang"},
            {"nama": "Seledri", "jumlah": 1, "satuan": "batang"},
            {"nama": "Garam", "jumlah": 1, "satuan": "sdt"},
            {"nama": "Merica", "jumlah": 0.5, "satuan": "sdt"},
            {"nama": "Air", "jumlah": 1500, "satuan": "ml"},
        ],
        "langkah": [
            "Rebus ayam dengan air sampai mendidih, buang busanya.",
            "Masukkan wortel dan kentang, masak sampai setengah empuk.",
            "Masukkan buncis, bawang putih, garam, dan merica.",
            "Masak sampai semua sayur empuk dan ayam matang.",
            "Taburi daun bawang dan seledri sebelum disajikan.",
        ],
        "catatan": "",
        "favorit": False,
    },
    {
        "nama": "Es Teh Manis",
        "kategori": "minuman",
        "porsi": 2,
        "waktu": 10,
        "bahan": [
            {"nama": "Teh celup", "jumlah": 2, "satuan": "kantong"},
            {"nama": "Gula pasir", "jumlah": 4, "satuan": "sdm"},
            {"nama": "Air panas", "jumlah": 400, "satuan": "ml"},
            {"nama": "Es batu", "jumlah": None, "satuan": "secukupnya"},
        ],
        "langkah": [
            "Seduh teh celup dengan air panas selama 3-5 menit.",
            "Angkat teh celup, larutkan gula pasir selagi masih panas.",
            "Diamkan sampai hangat, lalu tuang ke gelas berisi es batu.",
        ],
        "catatan": "Tambahkan perasan jeruk nipis bila suka rasa segar.",
        "favorit": False,
    },
]


# ---------------------------------------------------------------- data


def muat_data():
    """Muat daftar resep dari berkas JSON; kembalikan [] bila belum ada."""
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        print(f"Peringatan: {DATA_FILE} rusak atau tidak bisa dibaca; mulai dari kosong.")
        return []
    if not isinstance(data, list):
        return []
    return data


def simpan_data(data):
    """Simpan daftar resep ke berkas JSON."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def id_berikutnya(data):
    """Nomor id baru: satu lebih besar dari id terbesar yang ada."""
    return max((r["id"] for r in data), default=0) + 1


def cari_resep(data, target):
    """Cari resep berdasarkan id (angka) atau nama (teks, tak peduli huruf besar)."""
    target = str(target).strip()
    if target.isdigit():
        for r in data:
            if r["id"] == int(target):
                return r
    target_bawah = target.lower()
    cocok = [r for r in data if r["nama"].lower() == target_bawah]
    if cocok:
        return cocok[0]
    cocok = [r for r in data if target_bawah in r["nama"].lower()]
    if len(cocok) == 1:
        return cocok[0]
    if len(cocok) > 1:
        print(f"Ada {len(cocok)} resep yang cocok dengan '{target}':")
        for r in cocok:
            print(f"  {r['id']}. {r['nama']}")
        print("Sebutkan nama lengkap atau nomor id-nya.")
        return None
    return None


# ---------------------------------------------------------------- bahan


def parse_bahan(teks):
    """Ubah teks bahan menjadi daftar dict.

    Format tiap bahan: "Nama:jumlah:satuan", dipisah koma.
    Jumlah boleh kosong atau "secukupnya" (jumlah jadi None).
    Satuan boleh dikosongkan, misalnya "Telur:2".
    """
    bahan = []
    if not teks:
        return bahan
    for bagian in teks.split(","):
        bagian = bagian.strip()
        if not bagian:
            continue
        potong = [p.strip() for p in bagian.split(":")]
        nama = potong[0]
        jumlah = None
        satuan = ""
        if len(potong) >= 2 and potong[1]:
            try:
                jumlah = float(potong[1].replace(",", "."))
                if jumlah == int(jumlah):
                    jumlah = int(jumlah)
            except ValueError:
                jumlah = None
                satuan = potong[1]
        if len(potong) >= 3:
            satuan = potong[2]
        if len(potong) >= 2 and potong[1] and jumlah is None and not satuan:
            satuan = potong[1]
        bahan.append({"nama": nama, "jumlah": jumlah, "satuan": satuan})
    return bahan


def parse_langkah(teks):
    """Ubah teks langkah (dipisah '|') menjadi daftar langkah."""
    if not teks:
        return []
    return [l.strip() for l in teks.split("|") if l.strip()]


def format_jumlah(jumlah):
    """Format angka ala Indonesia: 2.5 jadi '2,5', 400 tetap '400'."""
    if jumlah is None:
        return ""
    if isinstance(jumlah, float) and jumlah == int(jumlah):
        jumlah = int(jumlah)
    teks = str(jumlah)
    return teks.replace(".", ",")


def format_bahan(bahan, faktor=1):
    """Format satu bahan jadi teks, dikali faktor bila bahan diskalakan."""
    jumlah = bahan["jumlah"]
    if jumlah is not None:
        jumlah = jumlah * faktor
        if isinstance(jumlah, float) and jumlah == int(jumlah):
            jumlah = int(jumlah)
        teks_jumlah = format_jumlah(jumlah)
    else:
        teks_jumlah = ""
    satuan = bahan["satuan"]
    if satuan.lower() == "secukupnya":
        return f"{bahan['nama']} secukupnya"
    if teks_jumlah and satuan:
        return f"{bahan['nama']} {teks_jumlah} {satuan}"
    if teks_jumlah:
        return f"{bahan['nama']} {teks_jumlah}"
    if satuan:
        return f"{bahan['nama']} {satuan}"
    return bahan["nama"]


def tampilkan_resep(resep, faktor=1, porsi_tampil=None):
    """Tampilkan satu resep lengkap dengan bahan dan langkah."""
    bintang = " ★" if resep.get("favorit") else ""
    porsi = porsi_tampil if porsi_tampil is not None else resep["porsi"]
    print(f"\n=== {resep['nama']}{bintang} ===")
    print(f"Kategori : {resep['kategori'].title()}")
    print(f"Porsi    : {porsi} orang")
    print(f"Waktu    : {resep['waktu']} menit")
    print("\nBahan:")
    for i, b in enumerate(resep["bahan"], 1):
        print(f"  {i}. {format_bahan(b, faktor)}")
    print("\nLangkah:")
    for i, langkah in enumerate(resep["langkah"], 1):
        print(f"  {i}. {langkah}")
    if resep.get("catatan"):
        print(f"\nCatatan  : {resep['catatan']}")


def tampilkan_daftar(data):
    """Tampilkan ringkasan daftar resep dalam bentuk tabel singkat."""
    print(f"\n{'ID':<4} {'Nama':<28} {'Kategori':<14} {'Porsi':<6} {'Waktu':<8} {'Fav'}")
    print("-" * 70)
    for r in data:
        fav = "★" if r.get("favorit") else ""
        print(
            f"{r['id']:<4} {r['nama'][:27]:<28} {r['kategori'][:13]:<14} "
            f"{r['porsi']:<6} {str(r['waktu']) + ' mnt':<8} {fav}"
        )
    print(f"\nTotal: {len(data)} resep.")


# ---------------------------------------------------------------- perintah


def perintah_tambah(args):
    data = muat_data()
    kategori = args.kategori.lower().strip()
    if kategori not in KATEGORI:
        print(f"Kategori tidak dikenal: {args.kategori}")
        print("Kategori yang tersedia: " + ", ".join(KATEGORI))
        return 1
    if args.porsi is not None and args.porsi < 1:
        print("Jumlah porsi minimal 1.")
        return 1
    if args.waktu is not None and args.waktu < 1:
        print("Waktu masak minimal 1 menit.")
        return 1
    bahan = parse_bahan(args.bahan)
    langkah = parse_langkah(args.langkah)
    resep = {
        "id": id_berikutnya(data),
        "nama": args.nama.strip(),
        "kategori": kategori,
        "porsi": args.porsi or 4,
        "waktu": args.waktu or 30,
        "bahan": bahan,
        "langkah": langkah,
        "catatan": args.catatan or "",
        "favorit": bool(args.favorit),
    }
    data.append(resep)
    simpan_data(data)
    print(f"Resep '{resep['nama']}' ditambahkan dengan id {resep['id']}.")
    if not bahan:
        print("Catatan: belum ada bahan. Tambah bahan saat menulis resep berikutnya, contoh:")
        print('  --bahan "Nasi putih:400:gram,Telur:2:butir"')
    if not langkah:
        print("Catatan: belum ada langkah. Contoh:")
        print('  --langkah "Tumis bawang|Masukkan nasi, aduk rata"')
    return 0


def perintah_daftar(args):
    data = muat_data()
    if not data:
        print("Belum ada resep. Tambah dulu dengan perintah 'tambah' atau 'contoh'.")
        return 0
    if args.kategori:
        kategori = args.kategori.lower().strip()
        data = [r for r in data if r["kategori"] == kategori]
        if not data:
            print(f"Tidak ada resep kategori '{kategori}'.")
            return 0
    if args.favorit:
        data = [r for r in data if r.get("favorit")]
        if not data:
            print("Belum ada resep favorit.")
            return 0
    tampilkan_daftar(data)
    return 0


def perintah_detail(args):
    data = muat_data()
    resep = cari_resep(data, args.target)
    if resep is None:
        print(f"Resep '{args.target}' tidak ditemukan.")
        return 1
    tampilkan_resep(resep)
    return 0


def perintah_cari(args):
    data = muat_data()
    kata = args.kata.lower().strip()
    hasil = []
    for r in data:
        nama_cocok = kata in r["nama"].lower()
        bahan_cocok = any(kata in b["nama"].lower() for b in r["bahan"])
        if args.bahan:
            if bahan_cocok:
                hasil.append(r)
        elif nama_cocok or bahan_cocok:
            hasil.append(r)
    if not hasil:
        if args.bahan:
            print(f"Tidak ada resep yang memakai bahan '{args.kata}'.")
        else:
            print(f"Tidak ada resep dengan nama atau bahan '{args.kata}'.")
        return 0
    print(f"\nDitemukan {len(hasil)} resep:")
    tampilkan_daftar(hasil)
    return 0


def perintah_skala(args):
    data = muat_data()
    resep = cari_resep(data, args.target)
    if resep is None:
        print(f"Resep '{args.target}' tidak ditemukan.")
        return 1
    if args.porsi < 1:
        print("Jumlah porsi minimal 1.")
        return 1
    faktor = args.porsi / resep["porsi"]
    print(
        f"\nBahan '{resep['nama']}' untuk {args.porsi} porsi "
        f"(resep asli {resep['porsi']} porsi, dikali {format_jumlah(faktor)}):"
    )
    tampilkan_resep(resep, faktor=faktor, porsi_tampil=args.porsi)
    return 0


def perintah_belanja(args):
    data = muat_data()
    dipilih = []
    for target in args.target:
        resep = cari_resep(data, target)
        if resep is None:
            print(f"Resep '{target}' tidak ditemukan, dilewati.")
            continue
        dipilih.append(resep)
    if not dipilih:
        print("Tidak ada resep yang bisa dibuatkan daftar belanja.")
        return 1
    gabung = {}
    urutan = []
    for resep in dipilih:
        for b in resep["bahan"]:
            kunci = (b["nama"].lower(), b["satuan"].lower())
            if kunci not in gabung:
                gabung[kunci] = {
                    "nama": b["nama"],
                    "jumlah": b["jumlah"],
                    "satuan": b["satuan"],
                    "tanpa_jumlah": b["jumlah"] is None,
                }
                urutan.append(kunci)
            else:
                lama = gabung[kunci]
                if b["jumlah"] is not None and lama["jumlah"] is not None:
                    lama["jumlah"] += b["jumlah"]
                else:
                    lama["tanpa_jumlah"] = True
    print("\n=== Daftar Belanja ===")
    print("Dari: " + ", ".join(r["nama"] for r in dipilih))
    for i, kunci in enumerate(urutan, 1):
        item = gabung[kunci]
        if item["jumlah"] is None:
            print(f"  {i}. {item['nama']} {item['satuan']}")
        else:
            teks = format_bahan(
                {"nama": item["nama"], "jumlah": item["jumlah"], "satuan": item["satuan"]}
            )
            tambahan = " (+ secukupnya)" if item["tanpa_jumlah"] else ""
            print(f"  {i}. {teks}{tambahan}")
    return 0


def perintah_favorit(args):
    data = muat_data()
    resep = cari_resep(data, args.target)
    if resep is None:
        print(f"Resep '{args.target}' tidak ditemukan.")
        return 1
    resep["favorit"] = not resep.get("favorit", False)
    simpan_data(data)
    if resep["favorit"]:
        print(f"'{resep['nama']}' ditandai sebagai favorit. ★")
    else:
        print(f"Tanda favorit '{resep['nama']}' dicabut.")
    return 0


def perintah_acak(args):
    data = muat_data()
    if args.kategori:
        kategori = args.kategori.lower().strip()
        data = [r for r in data if r["kategori"] == kategori]
        if not data:
            print(f"Tidak ada resep kategori '{kategori}'.")
            return 0
    if not data:
        print("Belum ada resep. Tambah dulu dengan perintah 'tambah' atau 'contoh'.")
        return 0
    resep = random.choice(data)
    print("Resep hari ini:")
    tampilkan_resep(resep)
    return 0


def perintah_contoh(args):
    data = muat_data()
    nama_ada = {r["nama"].lower() for r in data}
    ditambah = 0
    for contoh in RESEP_CONTOH:
        if contoh["nama"].lower() in nama_ada:
            print(f"'{contoh['nama']}' sudah ada, dilewati.")
            continue
        resep = dict(contoh)
        resep["id"] = id_berikutnya(data)
        data.append(resep)
        ditambah += 1
        print(f"'{resep['nama']}' ditambahkan dengan id {resep['id']}.")
    if ditambah:
        simpan_data(data)
        print(f"\n{ditambah} resep contoh ditambahkan.")
    else:
        print("Semua resep contoh sudah ada.")
    return 0


def perintah_statistik(args):
    data = muat_data()
    if not data:
        print("Belum ada resep.")
        return 0
    print("\n=== Statistik Resep ===")
    print(f"Total resep : {len(data)}")
    favorit = [r for r in data if r.get("favorit")]
    print(f"Favorit     : {len(favorit)} resep")
    if favorit:
        print("  " + ", ".join(r["nama"] for r in favorit))
    print("\nPer kategori:")
    for kategori in KATEGORI:
        jumlah = sum(1 for r in data if r["kategori"] == kategori)
        if jumlah:
            print(f"  {kategori.title():<14} {jumlah} resep")
    total_bahan = sum(len(r["bahan"]) for r in data)
    print(f"\nTotal bahan : {total_bahan} bahan dari semua resep")
    tercepat = min(data, key=lambda r: r["waktu"])
    print(f"Tercepat    : {tercepat['nama']} ({tercepat['waktu']} menit)")
    return 0


def perintah_hapus(args):
    data = muat_data()
    resep = cari_resep(data, args.target)
    if resep is None:
        print(f"Resep '{args.target}' tidak ditemukan.")
        return 1
    if not args.ya:
        jawab = input(f"Hapus resep '{resep['nama']}'? (y/n): ").strip().lower()
        if jawab not in ("y", "ya"):
            print("Dibatalkan.")
            return 0
    data.remove(resep)
    simpan_data(data)
    print(f"Resep '{resep['nama']}' dihapus.")
    return 0


# ---------------------------------------------------------------- interaktif


def menu_interaktif():
    print("=== Pencatat Resep Masakan ===")
    print("Catat resep, cari berdasarkan bahan, skala porsi, dan buat daftar belanja.")
    while True:
        print("\nMenu:")
        print("  1. Tambah resep")
        print("  2. Daftar resep")
        print("  3. Lihat detail resep")
        print("  4. Cari resep")
        print("  5. Skala bahan ke jumlah porsi lain")
        print("  6. Daftar belanja dari beberapa resep")
        print("  7. Resep acak hari ini")
        print("  8. Tandai/cabut favorit")
        print("  9. Statistik")
        print("  10. Tambah 3 resep contoh")
        print("  11. Hapus resep")
        print("  0. Keluar")
        pilihan = input("Pilih menu (0-11): ").strip()
        if pilihan == "0":
            print("Sampai jumpa, selamat memasak!")
            return 0
        if pilihan == "1":
            nama = input("Nama resep: ").strip()
            if not nama:
                print("Nama resep tidak boleh kosong.")
                continue
            print("Kategori: " + ", ".join(KATEGORI))
            kategori = input("Kategori (kosong = lainnya): ").strip().lower() or "lainnya"
            porsi = input("Jumlah porsi (kosong = 4): ").strip() or "4"
            waktu = input("Waktu masak menit (kosong = 30): ").strip() or "30"
            print("Bahan, format Nama:jumlah:satuan, dipisah koma.")
            print('Contoh: Nasi putih:400:gram,Telur:2:butir,Garam::secukupnya')
            bahan = input("Bahan: ").strip()
            print("Langkah, dipisah tanda |.")
            langkah = input("Langkah: ").strip()
            catatan = input("Catatan (boleh kosong): ").strip()
            try:
                porsi_n = int(porsi)
                waktu_n = int(waktu)
            except ValueError:
                print("Porsi dan waktu harus angka.")
                continue
            args = argparse.Namespace(
                nama=nama, kategori=kategori, porsi=porsi_n, waktu=waktu_n,
                bahan=bahan, langkah=langkah, catatan=catatan, favorit=False,
            )
            perintah_tambah(args)
        elif pilihan == "2":
            kategori = input("Filter kategori (kosong = semua): ").strip() or None
            args = argparse.Namespace(kategori=kategori, favorit=False)
            perintah_daftar(args)
        elif pilihan == "3":
            target = input("Nomor id atau nama resep: ").strip()
            perintah_detail(argparse.Namespace(target=target))
        elif pilihan == "4":
            kata = input("Cari nama atau bahan: ").strip()
            perintah_cari(argparse.Namespace(kata=kata, bahan=False))
        elif pilihan == "5":
            target = input("Nomor id atau nama resep: ").strip()
            porsi = input("Masak untuk berapa porsi? ").strip()
            try:
                porsi_n = int(porsi)
            except ValueError:
                print("Jumlah porsi harus angka.")
                continue
            perintah_skala(argparse.Namespace(target=target, porsi=porsi_n))
        elif pilihan == "6":
            teks = input("Nomor id atau nama resep, dipisah koma: ").strip()
            target = [t.strip() for t in teks.split(",") if t.strip()]
            if target:
                perintah_belanja(argparse.Namespace(target=target))
        elif pilihan == "7":
            kategori = input("Kategori (kosong = semua): ").strip() or None
            perintah_acak(argparse.Namespace(kategori=kategori))
        elif pilihan == "8":
            target = input("Nomor id atau nama resep: ").strip()
            perintah_favorit(argparse.Namespace(target=target))
        elif pilihan == "9":
            perintah_statistik(argparse.Namespace())
        elif pilihan == "10":
            perintah_contoh(argparse.Namespace())
        elif pilihan == "11":
            target = input("Nomor id atau nama resep: ").strip()
            perintah_hapus(argparse.Namespace(target=target, ya=False))
        else:
            print("Pilihan tidak dikenal, pilih 0-11.")


def daftar_perintah():
    print("Perintah yang tersedia:")
    print("  tambah NAMA --kategori K --porsi N --waktu M --bahan \"...\" --langkah \"...\"")
    print("  daftar [--kategori K] [--favorit]")
    print("  detail ID_ATAU_NAMA")
    print("  cari KATA [--bahan]")
    print("  skala ID_ATAU_NAMA --porsi N")
    print("  belanja ID_ATAU_NAMA [ID_ATAU_NAMA ...]")
    print("  favorit ID_ATAU_NAMA")
    print("  acak [--kategori K]")
    print("  contoh")
    print("  statistik")
    print("  hapus ID_ATAU_NAMA --ya")
    print("\nKategori: " + ", ".join(KATEGORI))
    print("Format bahan: \"Nama:jumlah:satuan\" dipisah koma, contoh:")
    print('  "Nasi putih:400:gram,Telur:2:butir,Garam::secukupnya"')


# ---------------------------------------------------------------- utama


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Pencatat Resep Masakan — catat resep, skala porsi, dan buat daftar belanja."
    )
    parser.add_argument("--daftar", action="store_true", help="tampilkan daftar perintah")
    sub = parser.add_subparsers(dest="perintah")

    p_tambah = sub.add_parser("tambah", help="tambah resep baru")
    p_tambah.add_argument("nama", help="nama resep")
    p_tambah.add_argument("--kategori", default="lainnya", help="kategori resep")
    p_tambah.add_argument("--porsi", type=int, default=None, help="jumlah porsi")
    p_tambah.add_argument("--waktu", type=int, default=None, help="waktu masak (menit)")
    p_tambah.add_argument("--bahan", default="", help='bahan "Nama:jumlah:satuan" dipisah koma')
    p_tambah.add_argument("--langkah", default="", help='langkah dipisah "|"')
    p_tambah.add_argument("--catatan", default="", help="catatan resep")
    p_tambah.add_argument("--favorit", action="store_true", help="tandai sebagai favorit")

    p_daftar = sub.add_parser("daftar", help="daftar resep")
    p_daftar.add_argument("--kategori", default=None, help="filter kategori")
    p_daftar.add_argument("--favorit", action="store_true", help="hanya resep favorit")

    p_detail = sub.add_parser("detail", help="lihat detail resep")
    p_detail.add_argument("target", help="nomor id atau nama resep")

    p_cari = sub.add_parser("cari", help="cari resep berdasarkan nama atau bahan")
    p_cari.add_argument("kata", help="kata kunci nama atau bahan")
    p_cari.add_argument("--bahan", action="store_true", help="cari hanya di bahan")

    p_skala = sub.add_parser("skala", help="tampilkan bahan yang diskalakan ke jumlah porsi lain")
    p_skala.add_argument("target", help="nomor id atau nama resep")
    p_skala.add_argument("--porsi", type=int, required=True, help="jumlah porsi yang diinginkan")

    p_belanja = sub.add_parser("belanja", help="daftar belanja gabungan dari beberapa resep")
    p_belanja.add_argument("target", nargs="+", help="nomor id atau nama resep")

    p_favorit = sub.add_parser("favorit", help="tandai atau cabut tanda favorit")
    p_favorit.add_argument("target", help="nomor id atau nama resep")

    p_acak = sub.add_parser("acak", help="pilih resep acak")
    p_acak.add_argument("--kategori", default=None, help="kategori resep")

    sub.add_parser("contoh", help="tambah 3 resep contoh")
    sub.add_parser("statistik", help="tampilkan statistik resep")

    p_hapus = sub.add_parser("hapus", help="hapus resep")
    p_hapus.add_argument("target", help="nomor id atau nama resep")
    p_hapus.add_argument("--ya", action="store_true", help="hapus tanpa konfirmasi")

    args = parser.parse_args(argv)

    if args.daftar:
        daftar_perintah()
        return 0
    if args.perintah is None:
        try:
            return menu_interaktif()
        except (EOFError, KeyboardInterrupt):
            print("\nSampai jumpa, selamat memasak!")
            return 0
    if args.perintah == "tambah":
        return perintah_tambah(args)
    if args.perintah == "daftar":
        return perintah_daftar(args)
    if args.perintah == "detail":
        return perintah_detail(args)
    if args.perintah == "cari":
        return perintah_cari(args)
    if args.perintah == "skala":
        return perintah_skala(args)
    if args.perintah == "belanja":
        return perintah_belanja(args)
    if args.perintah == "favorit":
        return perintah_favorit(args)
    if args.perintah == "acak":
        return perintah_acak(args)
    if args.perintah == "contoh":
        return perintah_contoh(args)
    if args.perintah == "statistik":
        return perintah_statistik(args)
    if args.perintah == "hapus":
        return perintah_hapus(args)
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
