#!/usr/bin/env python3
"""Latihan Berhitung Cepat di terminal.

Asah kemampuan berhitung tanpa kalkulator: tambah, kurang, kali,
bagi, atau campuran. Ada tiga tingkat kesulitan, mode latihan
(sejumlah soal) dan mode sprint (soal sebanyak-banyaknya dalam waktu
tertentu). Skor, streak, dan riwayat sesi tersimpan supaya kemajuan
bisa dipantau dari hari ke hari.

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

Cara memakai:
    python3 berhitung.py                  (mode interaktif)
    python3 berhitung.py latihan
    python3 berhitung.py latihan --operasi kali --kesulitan sedang
    python3 berhitung.py latihan --jumlah 20 --benih 7
    python3 berhitung.py sprint
    python3 berhitung.py sprint --detik 30
    python3 berhitung.py statistik
    python3 berhitung.py riwayat
    python3 berhitung.py reset --ya
    python3 berhitung.py --daftar
"""

import argparse
import json
import os
import random
import sys
import time
from datetime import datetime

DATA_FILE = "berhitung.json"
MAX_RIWAYAT = 50

OPERASI = {
    "tambah": "+",
    "kurang": "-",
    "kali": "x",
    "bagi": ":",
    "campuran": "?",
}

KESULITAN = ("mudah", "sedang", "sulit")

# Rentang angka per tingkat kesulitan.
# tambah/kurang: (min, maks) untuk tiap operand.
# kali: (min, maks) untuk tiap faktor.
# bagi: (min_hasil, maks_hasil) dan (min_pembagi, maks_pembagi);
# soal bagi selalu habis dibagi.
RENTANG = {
    "mudah": {
        "tambah": (1, 20),
        "kurang": (1, 20),
        "kali": (2, 9),
        "bagi_hasil": (2, 9),
        "bagi_pembagi": (2, 9),
    },
    "sedang": {
        "tambah": (10, 99),
        "kurang": (10, 99),
        "kali": (3, 15),
        "bagi_hasil": (3, 15),
        "bagi_pembagi": (3, 12),
    },
    "sulit": {
        "tambah": (100, 999),
        "kurang": (100, 999),
        "kali": (6, 25),
        "bagi_hasil": (6, 30),
        "bagi_pembagi": (4, 12),
    },
}

DESKRIPSI_KESULITAN = {
    "mudah": "angka kecil (tambah/kurang 1-20, kali 2-9)",
    "sedang": "angka dua digit (tambah/kurang 10-99, kali 3-15)",
    "sulit": "angka besar (tambah/kurang 100-999, kali 6-25)",
}


def muat_data():
    """Muat riwayat sesi dari berkas JSON; kembalikan dict kosong bila belum ada."""
    if not os.path.exists(DATA_FILE):
        return {"sesi": []}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict) or not isinstance(data.get("sesi"), list):
            return {"sesi": []}
        return data
    except (json.JSONDecodeError, OSError):
        return {"sesi": []}


def simpan_data(data):
    """Simpan riwayat sesi ke berkas JSON."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def simpan_sesi(operasi, kesulitan, jumlah, benar, detik_total, mode):
    """Tambahkan satu sesi ke riwayat dan simpan (maksimal MAX_RIWAYAT sesi)."""
    data = muat_data()
    data["sesi"].append(
        {
            "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "mode": mode,
            "operasi": operasi,
            "kesulitan": kesulitan,
            "soal": jumlah,
            "benar": benar,
            "detik": round(detik_total, 1),
        }
    )
    data["sesi"] = data["sesi"][-MAX_RIWAYAT:]
    simpan_data(data)


def buat_soal(operasi, kesulitan, rng):
    """Buat satu soal. Kembalikan (teks_soal, jawaban).

    Operasi 'campuran' memilih acak tambah/kurang/kali/bagi.
    Pengurangan dibuat supaya hasilnya tidak negatif, dan pembagian
    selalu habis dibagi.
    """
    if operasi == "campuran":
        operasi = rng.choice(["tambah", "kurang", "kali", "bagi"])

    batas = RENTANG[kesulitan]

    if operasi == "tambah":
        a = rng.randint(*batas["tambah"])
        b = rng.randint(*batas["tambah"])
        return "%d + %d" % (a, b), a + b
    if operasi == "kurang":
        a = rng.randint(*batas["kurang"])
        b = rng.randint(*batas["kurang"])
        if b > a:
            a, b = b, a
        return "%d - %d" % (a, b), a - b
    if operasi == "kali":
        a = rng.randint(*batas["kali"])
        b = rng.randint(*batas["kali"])
        return "%d x %d" % (a, b), a * b
    # bagi: pilih hasil dan pembagi dulu, lalu hitung yang dibagi.
    hasil = rng.randint(*batas["bagi_hasil"])
    pembagi = rng.randint(*batas["bagi_pembagi"])
    return "%d : %d" % (hasil * pembagi, pembagi), hasil


def tanya_jawaban(teks_soal, nomor=None):
    """Tampilkan satu soal dan baca jawaban.

    Kembalikan jawaban sebagai int, atau None bila pengguna menekan
    Enter pada baris kosong.
    """
    awalan = ("Soal %d: " % nomor) if nomor else ""
    try:
        mentah = input("%s%s = ? " % (awalan, teks_soal))
    except (EOFError, KeyboardInterrupt):
        raise
    mentah = mentah.strip()
    if mentah == "":
        return None
    try:
        return int(mentah)
    except ValueError:
        return "bukan-angka"


def jalankan_latihan(operasi, kesulitan, jumlah, benih):
    """Mode latihan: jawab sejumlah soal, lalu tampilkan hasil."""
    rng = random.Random(benih)
    benar = 0
    streak = 0
    streak_terbaik = 0
    mulai = time.perf_counter()
    try:
        for nomor in range(1, jumlah + 1):
            teks, jawaban = buat_soal(operasi, kesulitan, rng)
            jawaban_user = tanya_jawaban(teks, nomor)
            if jawaban_user is None:
                print("  (dilewati, dihitung salah)")
                streak = 0
            elif jawaban_user == jawaban:
                benar += 1
                streak += 1
                streak_terbaik = max(streak_terbaik, streak)
                print("  Benar!")
            else:
                streak = 0
                if jawaban_user == "bukan-angka":
                    print("  Salah — jawaban harus berupa angka. Jawaban: %d" % jawaban)
                else:
                    print("  Salah. Jawaban: %d" % jawaban)
    except (EOFError, KeyboardInterrupt):
        print("\nLatihan dibatalkan.")
        return

    total = time.perf_counter() - mulai
    print()
    print("=== Hasil Latihan ===")
    print("Operasi   : %s (%s)" % (operasi, kesulitan))
    print("Benar     : %d dari %d soal (%.0f%%)" % (benar, jumlah, 100.0 * benar / jumlah))
    print("Waktu     : %.1f detik (rata-rata %.1f detik/soal)" % (total, total / jumlah))
    print("Streak terbaik: %d jawaban benar beruntun" % streak_terbaik)
    if benar == jumlah:
        print("Sempurna! Semua jawaban benar.")
    elif benar * 2 >= jumlah:
        print("Bagus, lebih dari separuh benar. Terus latih yang masih salah.")
    else:
        print("Jangan menyerah — ulangi dengan tingkat mudah dulu.")
    simpan_sesi(operasi, kesulitan, jumlah, benar, total, "latihan")


def jalankan_sprint(operasi, kesulitan, detik, benih):
    """Mode sprint: jawab soal sebanyak-banyaknya sebelum waktu habis."""
    rng = random.Random(benih)
    benar = 0
    dijawab = 0
    mulai = time.perf_counter()
    print("Sprint %d detik — operasi %s (%s)." % (detik, operasi, kesulitan))
    print("Tekan Enter pada baris kosong untuk berhenti lebih awal.")
    print()
    try:
        while True:
            sisa = detik - (time.perf_counter() - mulai)
            if sisa <= 0:
                break
            teks, jawaban = buat_soal(operasi, kesulitan, rng)
            print("[sisa %.0f dtk] " % sisa, end="")
            jawaban_user = tanya_jawaban(teks)
            if jawaban_user is None:
                break
            dijawab += 1
            if jawaban_user == jawaban:
                benar += 1
                print("  Benar!")
            else:
                if jawaban_user == "bukan-angka":
                    print("  Salah — jawaban harus berupa angka. Jawaban: %d" % jawaban)
                else:
                    print("  Salah. Jawaban: %d" % jawaban)
    except (EOFError, KeyboardInterrupt):
        print("\nSprint dibatalkan.")
        return

    total = time.perf_counter() - mulai
    print()
    print("=== Hasil Sprint ===")
    print("Operasi   : %s (%s)" % (operasi, kesulitan))
    print("Dijawab   : %d soal dalam %.1f detik" % (dijawab, total))
    print("Benar     : %d (%.0f%%)" % (benar, 100.0 * benar / dijawab if dijawab else 0))
    if dijawab:
        print("Kecepatan : %.1f detik/soal" % (total / dijawab))
    simpan_sesi(operasi, kesulitan, dijawab, benar, total, "sprint")


def tampilkan_statistik():
    """Tampilkan statistik gabungan dan skor terbaik per kombinasi."""
    data = muat_data()
    sesi = data["sesi"]
    if not sesi:
        print("Belum ada sesi latihan. Jalankan 'latihan' atau 'sprint' dulu.")
        return

    total_soal = sum(s["soal"] for s in sesi)
    total_benar = sum(s["benar"] for s in sesi)
    total_detik = sum(s["detik"] for s in sesi)
    print("=== Statistik ===")
    print("Total sesi  : %d" % len(sesi))
    print("Total soal  : %d" % total_soal)
    print("Total benar : %d (%.0f%%)" % (total_benar, 100.0 * total_benar / total_soal if total_soal else 0))
    if total_soal:
        print("Rata-rata   : %.1f detik/soal" % (total_detik / total_soal))
    print()
    print("Skor terbaik per operasi dan kesulitan")
    print("(sesi dengan akurasi tertinggi; bila seri, yang tercepat):")
    terbaik = {}
    for s in sesi:
        kunci = (s["operasi"], s["kesulitan"])
        if s["soal"] == 0:
            continue
        akurasi = s["benar"] / s["soal"]
        rata = s["detik"] / s["soal"]
        lama = terbaik.get(kunci)
        if lama is None or akurasi > lama[0] or (akurasi == lama[0] and rata < lama[1]):
            terbaik[kunci] = (akurasi, rata, s)
    if not terbaik:
        print("  (belum ada sesi dengan soal terjawab)")
        return
    for (operasi, kesulitan) in sorted(terbaik):
        akurasi, rata, s = terbaik[(operasi, kesulitan)]
        print("  %-9s %-7s : %d/%d benar (%.0f%%), %.1f dtk/soal — %s"
              % (operasi, kesulitan, s["benar"], s["soal"], 100 * akurasi, rata, s["tanggal"]))


def tampilkan_riwayat(jumlah):
    """Tampilkan sejumlah sesi terakhir, dari yang terbaru."""
    data = muat_data()
    sesi = data["sesi"]
    if not sesi:
        print("Belum ada sesi latihan. Jalankan 'latihan' atau 'sprint' dulu.")
        return
    print("=== Riwayat (%d sesi terakhir) ===" % min(jumlah, len(sesi)))
    for s in reversed(sesi[-jumlah:]):
        akurasi = 100.0 * s["benar"] / s["soal"] if s["soal"] else 0
        print("%s | %-7s | %-9s %-7s | %2d/%2d benar (%3.0f%%) | %5.1f dtk"
              % (s["tanggal"], s["mode"], s["operasi"], s["kesulitan"],
                 s["benar"], s["soal"], akurasi, s["detik"]))


def reset_data(ya):
    """Hapus semua data sesi yang tersimpan (butuh --ya)."""
    if not ya:
        print("Perintah ini menghapus semua riwayat latihan.")
        print("Jalankan lagi dengan --ya bila sudah yakin:")
        print("  python3 berhitung.py reset --ya")
        return
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)
    print("Semua riwayat latihan sudah dihapus.")


def pilih_dari_daftar(judul, pilihan, bawaan=None):
    """Minta pengguna memilih satu dari daftar bernomor; kembalikan pilihan."""
    print(judul)
    for i, p in enumerate(pilihan, 1):
        print("  %d. %s" % (i, p))
    petunjuk = "Pilihan [1-%d]" % len(pilihan)
    if bawaan:
        petunjuk += " (Enter = %s)" % bawaan
    petunjuk += ": "
    while True:
        try:
            mentah = input(petunjuk).strip()
        except (EOFError, KeyboardInterrupt):
            raise
        if mentah == "" and bawaan:
            return bawaan
        if mentah.isdigit() and 1 <= int(mentah) <= len(pilihan):
            return pilihan[int(mentah) - 1]
        print("Pilihan tidak dikenal, coba lagi.")


def minta_angka(judul, bawaan, minimum, maksimum):
    """Minta pengguna memasukkan angka dalam rentang; Enter memakai bawaan."""
    while True:
        try:
            mentah = input("%s [%d-%d, Enter = %d]: " % (judul, minimum, maksimum, bawaan)).strip()
        except (EOFError, KeyboardInterrupt):
            raise
        if mentah == "":
            return bawaan
        if mentah.isdigit() and minimum <= int(mentah) <= maksimum:
            return int(mentah)
        print("Masukkan angka %d sampai %d." % (minimum, maksimum))


def mode_interaktif():
    """Menu angka: latihan, sprint, statistik, riwayat, atau reset."""
    print("=== Latihan Berhitung Cepat ===")
    print("Asah kemampuan berhitung tanpa kalkulator.")
    while True:
        print()
        print("1. Latihan (sejumlah soal)")
        print("2. Sprint (soal sebanyak-banyaknya dalam waktu tertentu)")
        print("3. Statistik")
        print("4. Riwayat")
        print("5. Reset data")
        print("0. Keluar")
        try:
            pilihan = input("Pilihan: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSampai jumpa!")
            return
        if pilihan == "0":
            print("Sampai jumpa!")
            return
        if pilihan == "1":
            try:
                operasi = pilih_dari_daftar(
                    "Operasi apa?", list(OPERASI), bawaan="campuran")
                kesulitan = pilih_dari_daftar(
                    "Tingkat kesulitan?",
                    ["%s (%s)" % (k, DESKRIPSI_KESULITAN[k]) for k in KESULITAN],
                    bawaan=None)
                kesulitan = kesulitan.split(" ")[0]
                jumlah = minta_angka("Berapa soal", 10, 5, 50)
            except (EOFError, KeyboardInterrupt):
                print("\nDibatalkan.")
                continue
            print()
            jalankan_latihan(operasi, kesulitan, jumlah, None)
        elif pilihan == "2":
            try:
                operasi = pilih_dari_daftar(
                    "Operasi apa?", list(OPERASI), bawaan="campuran")
                kesulitan = pilih_dari_daftar(
                    "Tingkat kesulitan?",
                    ["%s (%s)" % (k, DESKRIPSI_KESULITAN[k]) for k in KESULITAN],
                    bawaan=None)
                kesulitan = kesulitan.split(" ")[0]
                detik = minta_angka("Berapa detik", 60, 10, 300)
            except (EOFError, KeyboardInterrupt):
                print("\nDibatalkan.")
                continue
            print()
            jalankan_sprint(operasi, kesulitan, detik, None)
        elif pilihan == "3":
            print()
            tampilkan_statistik()
        elif pilihan == "4":
            print()
            tampilkan_riwayat(10)
        elif pilihan == "5":
            print()
            reset_data(False)
        else:
            print("Pilihan tidak dikenal.")


def angka_dalam_rentang(minimum, maksimum):
    """Kembalikan fungsi type argparse yang menolak angka di luar rentang."""
    def periksa(teks):
        try:
            nilai = int(teks)
        except ValueError:
            raise argparse.ArgumentTypeError("harus berupa angka")
        if not minimum <= nilai <= maksimum:
            raise argparse.ArgumentTypeError(
                "harus %d sampai %d" % (minimum, maksimum))
        return nilai
    return periksa


def buat_parser():
    parser = argparse.ArgumentParser(
        prog="berhitung.py",
        description="Latihan berhitung cepat di terminal: tambah, kurang, "
                    "kali, bagi, atau campuran.",
    )
    parser.add_argument(
        "--daftar", action="store_true",
        help="tampilkan daftar perintah dan keluar")
    sub = parser.add_subparsers(dest="perintah")

    p_latihan = sub.add_parser("latihan", help="jawab sejumlah soal")
    p_latihan.add_argument("--operasi", choices=list(OPERASI),
                           default="campuran",
                           help="operasi hitung (bawaan: campuran)")
    p_latihan.add_argument("--kesulitan", choices=KESULITAN,
                           default="mudah",
                           help="tingkat kesulitan (bawaan: mudah)")
    p_latihan.add_argument("--jumlah",
                           type=angka_dalam_rentang(5, 50), default=10,
                           help="jumlah soal, 5-50 (bawaan: 10)")
    p_latihan.add_argument("--benih", type=int, default=None,
                           help="benih acak supaya soal bisa diulang")

    p_sprint = sub.add_parser(
        "sprint", help="jawab soal sebanyak-banyaknya sebelum waktu habis")
    p_sprint.add_argument("--operasi", choices=list(OPERASI),
                          default="campuran",
                          help="operasi hitung (bawaan: campuran)")
    p_sprint.add_argument("--kesulitan", choices=KESULITAN,
                          default="mudah",
                          help="tingkat kesulitan (bawaan: mudah)")
    p_sprint.add_argument("--detik",
                          type=angka_dalam_rentang(10, 300), default=60,
                          help="durasi sprint dalam detik, 10-300 (bawaan: 60)")
    p_sprint.add_argument("--benih", type=int, default=None,
                          help="benih acak supaya soal bisa diulang")

    sub.add_parser("statistik", help="tampilkan statistik dan skor terbaik")

    p_riwayat = sub.add_parser("riwayat", help="tampilkan sesi terakhir")
    p_riwayat.add_argument("--jumlah",
                           type=angka_dalam_rentang(1, 50), default=10,
                           help="jumlah sesi, 1-50 (bawaan: 10)")

    p_reset = sub.add_parser("reset", help="hapus semua riwayat latihan")
    p_reset.add_argument("--ya", action="store_true",
                         help="konfirmasi penghapusan")

    return parser


def tampilkan_daftar():
    print("Perintah yang tersedia:")
    print("  python3 berhitung.py                     (mode interaktif)")
    print("  python3 berhitung.py latihan [--operasi OPERASI]")
    print("           [--kesulitan KESULITAN] [--jumlah N] [--benih N]")
    print("  python3 berhitung.py sprint [--operasi OPERASI]")
    print("           [--kesulitan KESULITAN] [--detik N] [--benih N]")
    print("  python3 berhitung.py statistik")
    print("  python3 berhitung.py riwayat [--jumlah N]")
    print("  python3 berhitung.py reset --ya")
    print()
    print("Operasi: tambah, kurang, kali, bagi, campuran.")
    print("Kesulitan: mudah, sedang, sulit.")


def main(argv=None):
    parser = buat_parser()
    args = parser.parse_args(argv)
    if args.daftar:
        tampilkan_daftar()
        return 0
    if args.perintah is None:
        mode_interaktif()
        return 0
    if args.perintah == "latihan":
        jalankan_latihan(args.operasi, args.kesulitan, args.jumlah, args.benih)
    elif args.perintah == "sprint":
        jalankan_sprint(args.operasi, args.kesulitan, args.detik, args.benih)
    elif args.perintah == "statistik":
        tampilkan_statistik()
    elif args.perintah == "riwayat":
        tampilkan_riwayat(args.jumlah)
    elif args.perintah == "reset":
        reset_data(args.ya)
    return 0


if __name__ == "__main__":
    sys.exit(main())
