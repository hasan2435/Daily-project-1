#!/usr/bin/env python3
"""Permainan Mastermind di terminal.

Komputer menyusun kode rahasia dari warna-warna, dan tugasmu
menebaknya sebelum jumlah tebakan habis. Setiap tebakan dibalas
petunjuk: tanda hitam berarti ada warna yang benar di posisi yang
benar, tanda putih berarti ada warna yang benar tapi di posisi
yang salah. Ada 3 tingkat kesulitan dan skor terbaik tiap
kesulitan tersimpan.

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

Cara memakai:
    python3 mastermind.py                        (mode interaktif)
    python3 mastermind.py --kesulitan mudah
    python3 mastermind.py --kesulitan sulit
    python3 mastermind.py --kode MKBH           (kode rahasia sendiri)
    python3 mastermind.py --daftar              (daftar warna)
    python3 mastermind.py --aturan              (cara bermain)
"""

import argparse
import json
import os
import random
import sys
from datetime import date

SKOR_FILE = "mastermind_skor.json"

# Huruf -> nama warna. Hurufnya unik supaya tebakan cukup ditulis
# dengan huruf, contoh "MKBH" untuk merah-kuning-biru-hijau.
WARNA = {
    "M": "merah",
    "K": "kuning",
    "H": "hijau",
    "B": "biru",
    "P": "putih",
    "O": "oranye",
    "U": "ungu",
    "C": "cokelat",
}

KESULITAN = {
    "mudah": {
        "label": "Mudah",
        "lubang": 4,
        "warna": ["M", "K", "H", "B", "P", "O"],
        "tebakan": 10,
    },
    "sedang": {
        "label": "Sedang",
        "lubang": 5,
        "warna": ["M", "K", "H", "B", "P", "O", "U", "C"],
        "tebakan": 12,
    },
    "sulit": {
        "label": "Sulit",
        "lubang": 6,
        "warna": ["M", "K", "H", "B", "P", "O", "U", "C"],
        "tebakan": 12,
    },
}

HITAM = "\u25cf"  # warna benar, posisi benar
PUTIH = "\u25cb"  # warna benar, posisi salah


def buat_kode(lubang, warna):
    """Susun kode rahasia acak; satu warna boleh muncul dua kali."""
    return [random.choice(warna) for _ in range(lubang)]


def nilai_tebakan(kode, tebakan):
    """Hitung petunjuk untuk satu tebakan.

    Mengembalikan (hitam, putih). Hitam dihitung dulu dari posisi
    yang sama persis, lalu putih dihitung dari sisa warna yang
    masih cocok, supaya warna yang sama tidak terhitung dua kali.
    """
    hitam = 0
    sisa_kode = []
    sisa_tebakan = []
    for k, t in zip(kode, tebakan):
        if k == t:
            hitam += 1
        else:
            sisa_kode.append(k)
            sisa_tebakan.append(t)
    putih = 0
    for t in sisa_tebakan:
        if t in sisa_kode:
            putih += 1
            sisa_kode.remove(t)
    return hitam, putih


def format_petunjuk(hitam, putih):
    """Tampilkan petunjuk sebagai rangkaian tanda hitam dan putih."""
    if hitam == 0 and putih == 0:
        return "-"
    return HITAM * hitam + PUTIH * putih


def format_kode(kode):
    """Tampilkan kode sebagai huruf yang dipisah spasi: M K B H."""
    return " ".join(kode)


def nama_warna(huruf):
    return WARNA[huruf]


def daftar_warna(boleh):
    """Tampilkan legenda warna yang dipakai pada permainan ini."""
    print("Warna yang dipakai (tulis hurufnya saat menebak):")
    for huruf in boleh:
        print("  {} = {}".format(huruf, WARNA[huruf]))
    print("Contoh tebakan 4 warna: MKBH  (merah-kuning-biru-hijau)")


def tampilkan_aturan():
    print("Cara bermain Mastermind")
    print("======================")
    print("1. Komputer menyusun kode rahasia dari warna-warna.")
    print("   Satu warna boleh muncul lebih dari sekali.")
    print("2. Tebak kodenya dengan menulis huruf warna, contoh: MKBH.")
    print("   Spasi boleh ditulis, huruf kecil juga diterima.")
    print("3. Setiap tebakan dibalas petunjuk:")
    print("   {} = satu warna benar DAN posisinya benar".format(HITAM))
    print("   {} = satu warna benar TAPI posisinya salah".format(PUTIH))
    print("   -  = tidak ada warna yang cocok")
    print("4. Urutan tanda petunjuk tidak menunjukkan posisi;")
    print("   kamulah yang harus menyimpulkan posisinya.")
    print("5. Menang bila seluruh warna dan posisinya benar")
    print("   sebelum jumlah tebakan habis.")
    print("6. Ketik 'keluar' kapan saja untuk berhenti bermain.")


def muat_skor():
    if not os.path.exists(SKOR_FILE):
        return {}
    try:
        with open(SKOR_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            return data
    except (OSError, ValueError):
        pass
    return {}


def simpan_skor(skor):
    with open(SKOR_FILE, "w", encoding="utf-8") as f:
        json.dump(skor, f, indent=2, ensure_ascii=False)


def catat_skor(nama_kesulitan, jumlah_tebakan):
    """Simpan skor terbaik (tebakan paling sedikit) per kesulitan.

    Mengembalikan True bila skor baru ini menjadi yang terbaik.
    """
    skor = muat_skor()
    lama = skor.get(nama_kesulitan, {}).get("tebakan")
    if lama is not None and jumlah_tebakan >= lama:
        return False
    skor[nama_kesulitan] = {
        "tebakan": jumlah_tebakan,
        "tanggal": date.today().isoformat(),
    }
    simpan_skor(skor)
    return True


def tampilkan_skor():
    skor = muat_skor()
    if not skor:
        print("Belum ada skor tersimpan. Main dan menangkan dulu!")
        return
    print("Skor terbaik (tebakan paling sedikit untuk menang):")
    for nama in ("mudah", "sedang", "sulit"):
        data = skor.get(nama)
        if data:
            print("  {:<7} : {} tebakan ({})".format(
                KESULITAN[nama]["label"], data["tebakan"], data["tanggal"]))
        else:
            print("  {:<7} : -".format(KESULITAN[nama]["label"]))


def bersihkan_tebakan(teks, lubang, boleh):
    """Ubah teks mentah jadi daftar huruf tebakan, atau None bila salah.

    Mengembalikan (tebakan, pesan_salah). Spasi diabaikan, huruf
    kecil diterima.
    """
    teks = teks.replace(" ", "").upper()
    if len(teks) != lubang:
        return None, "Tebakan harus {} huruf warna.".format(lubang)
    salah = [h for h in teks if h not in boleh]
    if salah:
        return None, "Huruf tidak dikenal: {}.".format(", ".join(sorted(set(salah))))
    return list(teks), None


def main_permainan(nama_kesulitan, kode_paksa=None):
    """Jalankan satu ronde permainan. Mengembalikan True bila menang."""
    if kode_paksa is not None:
        lubang = len(kode_paksa)
        boleh = list(WARNA)
        maks_tebakan = 12
        label = "Kode sendiri"
        kode = list(kode_paksa)
    else:
        aturan = KESULITAN[nama_kesulitan]
        lubang = aturan["lubang"]
        boleh = aturan["warna"]
        maks_tebakan = aturan["tebakan"]
        label = aturan["label"]
        kode = buat_kode(lubang, boleh)

    print()
    print("Mastermind — {} ({} lubang, {} tebakan)".format(
        label, lubang, maks_tebakan))
    daftar_warna(boleh)
    print("Ketik 'keluar' untuk berhenti.")

    riwayat = []
    for nomor in range(1, maks_tebakan + 1):
        while True:
            mentah = input("Tebakan ke-{}: ".format(nomor)).strip()
            if mentah.lower() == "keluar":
                print("Berhenti. Kode rahasianya: {}".format(format_kode(kode)))
                return False
            tebakan, pesan = bersihkan_tebakan(mentah, lubang, boleh)
            if tebakan is not None:
                break
            print(pesan + " Coba lagi.")
        hitam, putih = nilai_tebakan(kode, tebakan)
        riwayat.append((tebakan, hitam, putih))
        print()
        print("Riwayat tebakan:")
        for i, (t, h, p) in enumerate(riwayat, 1):
            print("  {:>2}. {}  {}".format(i, format_kode(t), format_petunjuk(h, p)))
        print()
        if hitam == lubang:
            print("Benar! Kamu memecahkan kodenya dalam {} tebakan.".format(nomor))
            if kode_paksa is None:
                if catat_skor(nama_kesulitan, nomor):
                    print("Itu skor terbaikmu untuk tingkat {}!".format(label))
                else:
                    lama = muat_skor()[nama_kesulitan]["tebakan"]
                    print("Skor terbaikmu untuk tingkat {}: {} tebakan.".format(
                        label, lama))
            return True
        sisa = maks_tebakan - nomor
        if sisa:
            print("Sisa tebakan: {}".format(sisa))
    print("Tebakan habis. Kode rahasianya: {}".format(format_kode(kode)))
    return False


def pilih_kesulitan():
    print("Pilih tingkat kesulitan:")
    for i, nama in enumerate(("mudah", "sedang", "sulit"), 1):
        aturan = KESULITAN[nama]
        print("  {}. {} ({} lubang, {} warna, {} tebakan)".format(
            i, aturan["label"], aturan["lubang"],
            len(aturan["warna"]), aturan["tebakan"]))
    while True:
        pilihan = input("Pilihan (1-3): ").strip()
        if pilihan == "1":
            return "mudah"
        if pilihan == "2":
            return "sedang"
        if pilihan == "3":
            return "sulit"
        print("Pilihan tidak dikenal, tulis 1, 2, atau 3.")


def menu_interaktif():
    while True:
        print()
        print("Mastermind di Terminal")
        print("======================")
        print("1. Main")
        print("2. Cara bermain")
        print("3. Daftar warna")
        print("4. Skor terbaik")
        print("5. Keluar")
        pilihan = input("Pilihan (1-5): ").strip()
        if pilihan == "1":
            while True:
                nama = pilih_kesulitan()
                main_permainan(nama)
                lagi = input("Main lagi? (y/n): ").strip().lower()
                if lagi not in ("y", "ya"):
                    break
        elif pilihan == "2":
            print()
            tampilkan_aturan()
        elif pilihan == "3":
            print()
            daftar_warna(list(WARNA))
        elif pilihan == "4":
            print()
            tampilkan_skor()
        elif pilihan == "5":
            print("Sampai jumpa!")
            return
        else:
            print("Pilihan tidak dikenal, tulis 1 sampai 5.")


def periksa_kode_paksa(kode):
    """Validasi kode dari --kode: 4-6 huruf warna yang dikenal."""
    kode = kode.replace(" ", "").upper()
    if not 4 <= len(kode) <= 6:
        print("Kode harus 4 sampai 6 huruf warna.")
        return None
    salah = [h for h in kode if h not in WARNA]
    if salah:
        print("Huruf tidak dikenal: {}.".format(", ".join(sorted(set(salah)))))
        daftar_warna(list(WARNA))
        return None
    return kode


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Permainan Mastermind di terminal: tebak kode warna rahasia.")
    parser.add_argument("--kesulitan", choices=("mudah", "sedang", "sulit"),
                        help="tingkat kesulitan (default: tanya di mode interaktif)")
    parser.add_argument("--kode", metavar="KODE",
                        help="kode rahasia sendiri, contoh MKBH (4-6 huruf warna)")
    parser.add_argument("--daftar", action="store_true",
                        help="tampilkan daftar warna lalu keluar")
    parser.add_argument("--aturan", action="store_true",
                        help="tampilkan cara bermain lalu keluar")
    args = parser.parse_args(argv)

    if args.daftar:
        daftar_warna(list(WARNA))
        return 0
    if args.aturan:
        tampilkan_aturan()
        return 0

    if args.kode is not None:
        kode = periksa_kode_paksa(args.kode)
        if kode is None:
            return 1
        main_permainan(None, kode_paksa=kode)
        return 0

    if args.kesulitan:
        main_permainan(args.kesulitan)
        return 0

    menu_interaktif()
    return 0


if __name__ == "__main__":
    sys.exit(main())
