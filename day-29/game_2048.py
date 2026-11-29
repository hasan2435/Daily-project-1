#!/usr/bin/env python3
"""Permainan 2048 — Day 29 Daily Project 1.

Main 2048 di terminal: geser semua ubin ke satu arah, ubin bernilai
sama yang bertabrakan akan bergabung menjadi satu ubin bernilai
dua kali lipat. Tujuannya mencapai ubin 2048 sebelum papan penuh
dan tidak ada lagi langkah yang bisa dilakukan.

Aturan mainnya:

    - Ketik W untuk geser ke atas, A ke kiri, S ke bawah, D ke kanan.
    - Setiap geseran yang mengubah papan memunculkan satu ubin baru
      (angka 2 dengan peluang 90%, angka 4 dengan peluang 10%)
      di kotak kosong acak.
    - Ubin yang bergabung memberi skor sebesar nilai ubin hasilnya.
    - Ketik U untuk membatalkan satu langkah terakhir (undo).
    - Menang bila muncul ubin 2048; boleh lanjut main untuk skor
      yang lebih besar.
    - Kalah bila papan penuh dan tidak ada ubin yang bisa bergabung.

Ada tiga ukuran papan: 3x3 (cepat), 4x4 (klasik), dan 5x5 (lega).
Skor terbaik, ubin tertinggi, dan riwayat 20 permainan terakhir
disimpan otomatis.

Python standar saja, tanpa library tambahan.

Cara pakai:
    python3 game_2048.py
    python3 game_2048.py main
    python3 game_2048.py main --ukuran 5
    python3 game_2048.py main --ukuran 3 --benih 7
    python3 game_2048.py demo
    python3 game_2048.py demo --ukuran 4 --benih 42
    python3 game_2048.py statistik
    python3 game_2048.py riwayat
    python3 game_2048.py riwayat --jumlah 5
    python3 game_2048.py reset --ya
    python3 game_2048.py --daftar

Jalankan tanpa argumen untuk mode interaktif (menu angka).

Data disimpan di berkas `game_2048.json` pada folder tempat program
dijalankan. Berkas data itu milik pengguna, bukan bagian dari proyek.
"""

import argparse
import json
import os
import random
import sys
import time
from datetime import datetime

BERKAS_DATA = "game_2048.json"
RIWAYAT_MAKS = 20
TARGET_MENANG = 2048

# Ukuran papan -> label.
UKURAN = {
    3: "3x3 (cepat)",
    4: "4x4 (klasik)",
    5: "5x5 (lega)",
}

# Tombol -> arah geser.
ARAH = {
    "w": "atas",
    "a": "kiri",
    "s": "bawah",
    "d": "kanan",
}

# Arah -> (baris tambah, kolom tambah) untuk geseran, tidak dipakai
# langsung; penggabungan dilakukan per baris/kolom lewat putaran papan.


def papan_kosong(ukuran):
    """Buat papan kosong ukuran x ukuran."""
    return [[0 for _ in range(ukuran)] for _ in range(ukuran)]


def kotak_kosong(papan):
    """Daftar (baris, kolom) kotak yang masih kosong."""
    kosong = []
    for b, baris in enumerate(papan):
        for k, nilai in enumerate(baris):
            if nilai == 0:
                kosong.append((b, k))
    return kosong


def tambah_ubin_acak(papan, rng):
    """Letakkan satu ubin baru (2 atau 4) di kotak kosong acak.

    Mengembalikan True bila berhasil, False bila papan sudah penuh.
    """
    kosong = kotak_kosong(papan)
    if not kosong:
        return False
    b, k = rng.choice(kosong)
    papan[b][k] = 4 if rng.random() < 0.1 else 2
    return True


def geser_gabung(baris):
    """Geser satu baris ke kiri lalu gabungkan ubin yang sama.

    Mengembalikan (baris_baru, poin). Satu ubin hanya boleh
    bergabung sekali dalam satu geseran.
    """
    tanpa_nol = [nilai for nilai in baris if nilai != 0]
    hasil = []
    poin = 0
    i = 0
    while i < len(tanpa_nol):
        if i + 1 < len(tanpa_nol) and tanpa_nol[i] == tanpa_nol[i + 1]:
            gabung = tanpa_nol[i] * 2
            hasil.append(gabung)
            poin += gabung
            i += 2
        else:
            hasil.append(tanpa_nol[i])
            i += 1
    hasil += [0] * (len(baris) - len(hasil))
    return hasil, poin


def putar_kiri(papan):
    """Putar papan 90 derajat berlawanan arah jarum jam."""
    ukuran = len(papan)
    return [[papan[k][ukuran - 1 - b] for k in range(ukuran)]
            for b in range(ukuran)]


def gerak(papan, arah):
    """Geser papan ke arah yang diminta.

    Mengembalikan (papan_baru, poin, berubah). Papan lama tidak diubah.
    """
    # Banyaknya putaran kiri supaya arah yang diminta menjadi "kiri".
    putaran = {"kiri": 0, "atas": 1, "kanan": 2, "bawah": 3}[arah]
    kerja = [baris[:] for baris in papan]
    for _ in range(putaran):
        kerja = putar_kiri(kerja)
    poin_total = 0
    baru = []
    for baris in kerja:
        baris_baru, poin = geser_gabung(baris)
        baru.append(baris_baru)
        poin_total += poin
    for _ in range((4 - putaran) % 4):
        baru = putar_kiri(baru)
    berubah = baru != papan
    return baru, poin_total, berubah


def ubin_tertinggi(papan):
    """Nilai ubin terbesar di papan."""
    return max(nilai for baris in papan for nilai in baris)


def ada_langkah(papan):
    """True bila masih ada kotak kosong atau ubin yang bisa bergabung."""
    ukuran = len(papan)
    if kotak_kosong(papan):
        return True
    for b in range(ukuran):
        for k in range(ukuran):
            if k + 1 < ukuran and papan[b][k] == papan[b][k + 1]:
                return True
            if b + 1 < ukuran and papan[b][k] == papan[b + 1][k]:
                return True
    return False


def format_papan(papan):
    """Papan sebagai teks dengan kolom rata kanan."""
    ukuran = len(papan)
    lebar = max(len(str(nilai)) for baris in papan for nilai in baris)
    lebar = max(lebar, 4)
    garis = "+" + ("-" * (lebar + 2) + "+") * ukuran
    baris_teks = [garis]
    for baris in papan:
        isi = "|".join(
            (" " + (str(nilai) if nilai else ".").rjust(lebar) + " ")
            for nilai in baris
        )
        baris_teks.append("|" + isi + "|")
        baris_teks.append(garis)
    return "\n".join(baris_teks)


def muat_data():
    """Muat statistik dan riwayat dari berkas data."""
    data = {"statistik": {}, "riwayat": []}
    if os.path.exists(BERKAS_DATA):
        try:
            with open(BERKAS_DATA, "r", encoding="utf-8") as f:
                isi = json.load(f)
            if isinstance(isi, dict):
                data["statistik"] = isi.get("statistik", {})
                data["riwayat"] = isi.get("riwayat", [])
        except (json.JSONDecodeError, OSError):
            pass
    return data


def simpan_data(data):
    """Simpan statistik dan riwayat ke berkas data."""
    try:
        with open(BERKAS_DATA, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except OSError as e:
        print(f"Tidak bisa menyimpan data: {e}", file=sys.stderr)


def catat_permainan(data, ukuran, skor, ubin, menang, langkah, durasi):
    """Catat satu permainan selesai ke statistik dan riwayat."""
    kunci = str(ukuran)
    stat = data["statistik"].setdefault(kunci, {
        "main": 0, "menang": 0, "skor_terbaik": 0, "ubin_tertinggi": 0,
    })
    stat["main"] += 1
    if menang:
        stat["menang"] += 1
    stat["skor_terbaik"] = max(stat["skor_terbaik"], skor)
    stat["ubin_tertinggi"] = max(stat["ubin_tertinggi"], ubin)
    data["riwayat"].insert(0, {
        "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "ukuran": ukuran,
        "skor": skor,
        "ubin": ubin,
        "menang": menang,
        "langkah": langkah,
        "durasi_detik": round(durasi),
    })
    data["riwayat"] = data["riwayat"][:RIWAYAT_MAKS]
    simpan_data(data)


def tampilkan_statistik():
    """Tampilkan tabel statistik permainan."""
    data = muat_data()
    print("=== Statistik 2048 ===")
    print(f"{'Papan':<8} {'Main':>5} {'Menang':>6} {'Win rate':>9}"
          f" {'Skor terbaik':>13} {'Ubin tertinggi':>14}")
    print("-" * 63)
    total_main = 0
    total_menang = 0
    for ukuran in sorted(UKURAN):
        stat = data["statistik"].get(str(ukuran))
        if not stat:
            print(f"{UKURAN[ukuran]:<8} {0:>5} {0:>6} {'-':>9}"
                  f" {0:>13} {0:>14}")
            continue
        main = stat["main"]
        menang = stat["menang"]
        total_main += main
        total_menang += menang
        rate = f"{100.0 * menang / main:.1f}%" if main else "-"
        print(f"{UKURAN[ukuran]:<8} {main:>5} {menang:>6} {rate:>9}"
              f" {stat['skor_terbaik']:>13} {stat['ubin_tertinggi']:>14}")
    print("-" * 63)
    if total_main:
        print(f"Total: {total_main} permainan, {total_menang} menang"
              f" ({100.0 * total_menang / total_main:.1f}%).")
    else:
        print("Belum ada permainan yang tercatat.")


def tampilkan_riwayat(jumlah):
    """Tampilkan riwayat permainan terakhir."""
    data = muat_data()
    if not data["riwayat"]:
        print("Belum ada riwayat permainan.")
        return
    print(f"=== Riwayat {min(jumlah, len(data['riwayat']))} permainan"
          " terakhir ===")
    for entri in data["riwayat"][:jumlah]:
        hasil = "MENANG" if entri["menang"] else "kalah"
        menit, detik = divmod(entri["durasi_detik"], 60)
        print(f"{entri['tanggal']} | {entri['ukuran']}x{entri['ukuran']}"
              f" | skor {entri['skor']} | ubin {entri['ubin']}"
              f" | {entri['langkah']} langkah | {menit:02d}:{detik:02d}"
              f" | {hasil}")


def tampilkan_daftar():
    """Tampilkan daftar ukuran papan dan tombol."""
    print("=== Ukuran papan ===")
    for ukuran, label in UKURAN.items():
        print(f"  {ukuran}: {label}")
    print()
    print("=== Tombol ===")
    print("  W / A / S / D : geser atas / kiri / bawah / kanan")
    print("  U             : batalkan satu langkah terakhir (undo)")
    print("  R             : mulai lagi dari awal")
    print("  Q             : keluar")
    print()
    print(f"Menang bila muncul ubin {TARGET_MENANG}.")


def mainkan(ukuran, benih=None, interaktif=True, langkah_otomatis=None):
    """Jalankan satu permainan 2048.

    Bila langkah_otomatis berisi daftar tombol, permainan berjalan
    sendiri mengikuti daftar itu (dipakai mode demo). Mengembalikan
    dict ringkasan permainan.
    """
    rng = random.Random(benih)
    papan = papan_kosong(ukuran)
    tambah_ubin_acak(papan, rng)
    tambah_ubin_acak(papan, rng)
    skor = 0
    langkah = 0
    menang = False
    sudah_menang = False
    berakhir_alami = False
    riwayat_undo = []
    mulai = time.time()
    otomatis = list(langkah_otomatis) if langkah_otomatis else None

    def tampilkan():
        print(f"\n=== 2048 — {UKURAN[ukuran]} ===")
        print(format_papan(papan))
        data = muat_data()
        terbaik = data["statistik"].get(str(ukuran), {}).get(
            "skor_terbaik", 0)
        print(f"Skor: {skor}  |  Skor terbaik: {max(terbaik, skor)}"
              f"  |  Ubin tertinggi: {ubin_tertinggi(papan)}"
              f"  |  Langkah: {langkah}")
        if interaktif:
            print("Tombol: W/A/S/D geser, U undo, R baru, Q keluar")

    while True:
        if not ada_langkah(papan):
            tampilkan()
            print("\nTidak ada lagi langkah. Permainan berakhir.")
            berakhir_alami = True
            break
        if ubin_tertinggi(papan) >= TARGET_MENANG and not sudah_menang:
            sudah_menang = True
            menang = True
            tampilkan()
            print(f"\nSelamat! Kamu mencapai ubin {TARGET_MENANG}!")
            if interaktif:
                jawab = input("Lanjut main untuk skor lebih besar? (y/n): "
                              ).strip().lower()
                if jawab == "y":
                    print("Lanjut main, semoga sampai 4096!")
                else:
                    berakhir_alami = True
                    break
            else:
                berakhir_alami = True
                break
        tampilkan()
        if otomatis is not None:
            if not otomatis:
                print("\nDemo selesai (daftar langkah habis).")
                break
            tombol = otomatis.pop(0)
            print(f"> {tombol}")
        else:
            try:
                tombol = input("> ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                print("\nPermainan dihentikan.")
                break
        if tombol in ("q", "keluar"):
            print("Permainan dihentikan.")
            break
        if tombol in ("r", "baru"):
            print("Mulai lagi dari awal.")
            return mainkan(ukuran, benih=benih, interaktif=interaktif,
                           langkah_otomatis=None)
        if tombol == "u":
            if riwayat_undo:
                papan, skor, langkah = riwayat_undo.pop()
                print("Langkah dibatalkan.")
            else:
                print("Belum ada langkah yang bisa dibatalkan.")
            continue
        if tombol not in ARAH:
            print("Tombol tidak dikenal. Pakai W/A/S/D, U, R, atau Q.")
            continue
        papan_baru, poin, berubah = gerak(papan, ARAH[tombol])
        if not berubah:
            print("Geseran itu tidak mengubah papan. Coba arah lain.")
            continue
        riwayat_undo.append(
            ([baris[:] for baris in papan], skor, langkah))
        papan = papan_baru
        skor += poin
        langkah += 1
        tambah_ubin_acak(papan, rng)

    durasi = time.time() - mulai
    ringkasan = {
        "ukuran": ukuran,
        "skor": skor,
        "ubin": ubin_tertinggi(papan),
        "menang": menang,
        "langkah": langkah,
        "durasi": durasi,
    }
    if interaktif or langkah_otomatis is not None:
        print(f"\nSkor akhir: {skor} | Ubin tertinggi:"
              f" {ringkasan['ubin']} | Langkah: {langkah}")
    # Permainan yang dihentikan di tengah jalan (tombol Q, Ctrl+C,
    # atau langkah demo habis) tidak dicatat sebagai kalah.
    if berakhir_alami:
        catat_permainan(muat_data(), ukuran, skor, ringkasan["ubin"],
                        menang, langkah, durasi)
    return ringkasan


def demo(ukuran, benih, jumlah_langkah=500):
    """Komputer bermain sendiri dengan langkah acak."""
    rng = random.Random(benih)
    langkah = [rng.choice(list(ARAH)) for _ in range(jumlah_langkah)]
    print(f"=== Demo 2048 — {UKURAN[ukuran]} (benih {benih}) ===")
    ringkasan = mainkan(ukuran, benih=benih, interaktif=False,
                        langkah_otomatis=langkah)
    print(f"Demo selesai: skor {ringkasan['skor']}, ubin tertinggi"
          f" {ringkasan['ubin']}, {ringkasan['langkah']} langkah.")


def menu_interaktif():
    """Menu angka saat program dijalankan tanpa argumen."""
    while True:
        print("\n=== Permainan 2048 ===")
        print("1. Main baru")
        print("2. Demo komputer bermain sendiri")
        print("3. Statistik")
        print("4. Riwayat")
        print("5. Daftar ukuran papan dan tombol")
        print("0. Keluar")
        try:
            pilihan = input("Pilih (0-5): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSampai jumpa!")
            return
        if pilihan == "0":
            print("Sampai jumpa!")
            return
        if pilihan == "1":
            ukuran = pilih_ukuran()
            mainkan(ukuran)
        elif pilihan == "2":
            ukuran = pilih_ukuran()
            demo(ukuran, benih=None)
        elif pilihan == "3":
            tampilkan_statistik()
        elif pilihan == "4":
            tampilkan_riwayat(RIWAYAT_MAKS)
        elif pilihan == "5":
            tampilkan_daftar()
        else:
            print("Pilihan tidak dikenal.")


def pilih_ukuran():
    """Minta pengguna memilih ukuran papan."""
    print("Pilih ukuran papan:")
    for ukuran, label in UKURAN.items():
        print(f"  {ukuran}. {label}")
    try:
        jawab = input("Ukuran (3/4/5, default 4): ").strip()
    except (EOFError, KeyboardInterrupt):
        return 4
    if jawab == "":
        return 4
    try:
        ukuran = int(jawab)
    except ValueError:
        print("Bukan angka, memakai 4x4.")
        return 4
    if ukuran not in UKURAN:
        print("Ukuran tidak tersedia, memakai 4x4.")
        return 4
    return ukuran


def main(argv=None):
    """Titik masuk program."""
    parser = argparse.ArgumentParser(
        description="Permainan 2048 di terminal.")
    parser.add_argument("--daftar", action="store_true",
                        help="tampilkan ukuran papan dan tombol")
    sub = parser.add_subparsers(dest="perintah")

    p_main = sub.add_parser("main", help="mulai permainan baru")
    p_main.add_argument("--ukuran", type=int, default=4, choices=[3, 4, 5],
                        help="ukuran papan (default 4)")
    p_main.add_argument("--benih", type=int, default=None,
                        help="benih acak supaya papan bisa diulang")

    p_demo = sub.add_parser("demo", help="komputer bermain sendiri")
    p_demo.add_argument("--ukuran", type=int, default=4, choices=[3, 4, 5],
                        help="ukuran papan (default 4)")
    p_demo.add_argument("--benih", type=int, default=None,
                        help="benih acak")
    p_demo.add_argument("--langkah", type=int, default=500,
                        help="jumlah langkah demo (default 500)")

    sub.add_parser("statistik", help="tampilkan statistik permainan")
    p_riwayat = sub.add_parser("riwayat", help="tampilkan riwayat")
    p_riwayat.add_argument("--jumlah", type=int, default=RIWAYAT_MAKS,
                           help="jumlah entri riwayat (default 20)")
    p_reset = sub.add_parser("reset", help="hapus statistik dan riwayat")
    p_reset.add_argument("--ya", action="store_true",
                         help="konfirmasi penghapusan")

    args = parser.parse_args(argv)

    if args.daftar:
        tampilkan_daftar()
        return 0
    if args.perintah == "main":
        mainkan(args.ukuran, benih=args.benih)
    elif args.perintah == "demo":
        demo(args.ukuran, args.benih, jumlah_langkah=args.langkah)
    elif args.perintah == "statistik":
        tampilkan_statistik()
    elif args.perintah == "riwayat":
        tampilkan_riwayat(args.jumlah)
    elif args.perintah == "reset":
        if not args.ya:
            print("Tambahkan --ya untuk mengonfirmasi penghapusan.")
            return 1
        if os.path.exists(BERKAS_DATA):
            os.remove(BERKAS_DATA)
        print("Statistik dan riwayat sudah dihapus.")
    else:
        menu_interaktif()
    return 0


if __name__ == "__main__":
    sys.exit(main())
