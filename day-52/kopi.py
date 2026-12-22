#!/usr/bin/env python3
"""Kalkulator Seduh Kopi.

Alat terminal untuk menghitung rasio kopi : air, melihat resep
beberapa metode seduh yang diskalakan otomatis, memperkirakan
kandungan kafein, dan menjalankan timer seduh langkah demi langkah.

Hanya memakai pustaka standar Python.

Contoh:
    python3 kopi.py
    python3 kopi.py rasio --kopi 20 --rasio 15
    python3 kopi.py rasio --air 300 --rasio 15
    python3 kopi.py metode v60 --kopi 20
    python3 kopi.py metode es-kopi-susu --porsi 3
    python3 kopi.py kafein --kopi 20
    python3 kopi.py timer v60
"""

import argparse
import sys
import time

# Resep dasar per metode. Nilai "kopi" dalam gram dan "air" dalam ml
# adalah takaran satu porsi acuan; bahan lain ikut diskalakan.
METODE = {
    "v60": {
        "nama": "V60 (pour over)",
        "kopi": 20.0,
        "air": 300.0,
        "suhu": "90-94 C",
        "gilingan": "sedang, seperti garam dapur kasar",
        "bahan": {},
        "langkah": [
            (0, "Bilas filter dengan air panas, buang air bilasannya."),
            (0, "Masukkan kopi, ratakan, lalu tuang air 2x berat kopi untuk blooming."),
            (45, "Tuang air perlahan melingkar sampai 60% total air."),
            (90, "Tuang sisa air sampai total tercapai, goyang pelan dripper."),
            (150, "Biarkan menetes habis. Target selesai sekitar 2:30-3:00."),
        ],
    },
    "french-press": {
        "nama": "French Press",
        "kopi": 30.0,
        "air": 450.0,
        "suhu": "93-96 C",
        "gilingan": "kasar, seperti remah roti",
        "bahan": {},
        "langkah": [
            (0, "Masukkan kopi, tuang semua air, aduk pelan."),
            (240, "Pecahkan kerak di permukaan, buang busanya, pasang tutup."),
            (300, "Tekan plunger perlahan sampai dasar, lalu segera tuang."),
        ],
    },
    "aeropress": {
        "nama": "AeroPress",
        "kopi": 15.0,
        "air": 225.0,
        "suhu": "85-90 C",
        "gilingan": "sedang-halus, seperti garam meja",
        "bahan": {},
        "langkah": [
            (0, "Pasang filter, bilas, masukkan kopi, tuang semua air."),
            (10, "Aduk 10 detik, lalu pasang plunger untuk menyegel."),
            (90, "Tekan perlahan selama 20-30 detik sampai terdengar desis."),
        ],
    },
    "tubruk": {
        "nama": "Kopi Tubruk",
        "kopi": 12.0,
        "air": 180.0,
        "suhu": "95-100 C (baru mendidih)",
        "gilingan": "sangat halus, seperti tepung",
        "bahan": {"gula (gram)": 10.0},
        "langkah": [
            (0, "Masukkan kopi dan gula ke cangkir, tuang air mendidih."),
            (10, "Aduk sampai rata, tutup cangkir."),
            (240, "Diamkan agar ampas turun, lalu minum perlahan."),
        ],
    },
    "espresso": {
        "nama": "Espresso",
        "kopi": 18.0,
        "air": 36.0,
        "suhu": "92-94 C (mesin)",
        "gilingan": "halus, seperti gula pasir halus",
        "bahan": {},
        "langkah": [
            (0, "Ratakan dan tamp kopi di portafilter."),
            (0, "Mulai ekstraksi, target hasil 2x berat kopi."),
            (25, "Hentikan di 25-30 detik; sesuaikan gilingan bila terlalu cepat/lambat."),
        ],
    },
    "es-kopi-susu": {
        "nama": "Es Kopi Susu Gula Aren",
        "kopi": 18.0,
        "air": 60.0,
        "suhu": "espresso / kopi pekat panas",
        "gilingan": "halus (espresso) atau sedang (moka pot)",
        "bahan": {
            "susu segar (ml)": 120.0,
            "sirup gula aren (ml)": 20.0,
            "es batu (gram)": 100.0,
        },
        "langkah": [
            (0, "Tuang sirup gula aren ke dasar gelas."),
            (0, "Tambahkan es batu, lalu tuang susu perlahan."),
            (0, "Tuang espresso/kopi pekat di atasnya, aduk sebelum diminum."),
        ],
    },
}


def fmt(angka):
    """Format angka: buang .0 yang tidak perlu, pakai koma desimal."""
    teks = f"{angka:.1f}"
    if teks.endswith(".0"):
        teks = teks[:-2]
    return teks.replace(".", ",")


def label_kekuatan(rasio):
    if rasio < 10:
        return "sangat pekat"
    if rasio < 13:
        return "pekat"
    if rasio <= 16:
        return "seimbang (standar seduh manual)"
    if rasio <= 18:
        return "ringan"
    return "sangat ringan / encer"


def hitung_rasio(kopi=None, air=None, rasio=15.0):
    if rasio <= 0:
        raise ValueError("Rasio harus lebih dari 0.")
    if kopi is not None and air is not None:
        if kopi <= 0:
            raise ValueError("Berat kopi harus lebih dari 0.")
        return kopi, air, air / kopi
    if kopi is not None:
        if kopi <= 0:
            raise ValueError("Berat kopi harus lebih dari 0.")
        return kopi, kopi * rasio, rasio
    if air is not None:
        if air <= 0:
            raise ValueError("Volume air harus lebih dari 0.")
        return air / rasio, air, rasio
    raise ValueError("Isi --kopi atau --air.")


def tampil_rasio(kopi, air, rasio):
    print(f"Kopi        : {fmt(kopi)} gram")
    print(f"Air         : {fmt(air)} ml")
    print(f"Rasio       : 1 : {fmt(rasio)}")
    print(f"Kekuatan    : {label_kekuatan(rasio)}")
    print(f"Perkiraan kafein: {fmt(perkiraan_kafein(kopi))} mg "
          "(perkiraan kasar, tergantung biji dan sangrai)")


def perkiraan_kafein(kopi_gram):
    # Perkiraan kasar: sekitar 10 mg kafein terekstrak per gram kopi
    # arabika seduh manual. Angka sebenarnya sangat bervariasi.
    return kopi_gram * 10.0


def resep_metode(kunci, porsi=1.0, kopi=None):
    if kunci not in METODE:
        pilihan = ", ".join(sorted(METODE))
        raise ValueError(f"Metode tidak dikenal. Pilihan: {pilihan}")
    if porsi <= 0:
        raise ValueError("Porsi harus lebih dari 0.")
    dasar = METODE[kunci]
    skala = porsi
    if kopi is not None:
        if kopi <= 0:
            raise ValueError("Berat kopi harus lebih dari 0.")
        skala = kopi / dasar["kopi"]
    hasil = {
        "nama": dasar["nama"],
        "suhu": dasar["suhu"],
        "gilingan": dasar["gilingan"],
        "kopi": dasar["kopi"] * skala,
        "air": dasar["air"] * skala,
        "bahan": {nama: nilai * skala for nama, nilai in dasar["bahan"].items()},
        "langkah": dasar["langkah"],
        "skala": skala,
    }
    return hasil


def tampil_metode(kunci, porsi=1.0, kopi=None):
    r = resep_metode(kunci, porsi=porsi, kopi=kopi)
    print(f"=== {r['nama']} (skala {fmt(r['skala'])}x) ===")
    print(f"Kopi     : {fmt(r['kopi'])} gram")
    print(f"Air      : {fmt(r['air'])} ml")
    for nama, nilai in r["bahan"].items():
        print(f"{nama.capitalize():<22}: {fmt(nilai)}")
    print(f"Suhu air : {r['suhu']}")
    print(f"Gilingan : {r['gilingan']}")
    print(f"Rasio    : 1 : {fmt(r['air'] / r['kopi'])} ({label_kekuatan(r['air'] / r['kopi'])})")
    print("\nLangkah:")
    for detik, teks in r["langkah"]:
        menit, sisa = divmod(detik, 60)
        print(f"  [{menit}:{sisa:02d}] {teks}")


def jalankan_timer(kunci, kecepatan=1.0):
    if kunci not in METODE:
        pilihan = ", ".join(sorted(METODE))
        raise ValueError(f"Metode tidak dikenal. Pilihan: {pilihan}")
    langkah = METODE[kunci]["langkah"]
    print(f"Timer {METODE[kunci]['nama']} dimulai. Tekan Ctrl+C untuk berhenti.")
    mulai = time.monotonic()
    try:
        for detik, teks in langkah:
            target = detik / kecepatan
            while True:
                lewat = time.monotonic() - mulai
                sisa = target - lewat
                if sisa <= 0:
                    break
                menit, dtk = divmod(int(lewat), 60)
                print(f"\r  {menit}:{dtk:02d}  menunggu langkah berikutnya...",
                      end="", flush=True)
                time.sleep(min(0.25, sisa))
            menit, dtk = divmod(detik, 60)
            print(f"\r  [{menit}:{dtk:02d}] {teks}" + " " * 20)
    except KeyboardInterrupt:
        print("\nTimer dihentikan.")
        return
    print("Selesai. Selamat menikmati kopi!")


def tanya_angka(pesan, bawaan=None):
    while True:
        teks = input(pesan).strip().replace(",", ".")
        if not teks and bawaan is not None:
            return bawaan
        try:
            nilai = float(teks)
        except ValueError:
            print("  Masukkan angka, contoh: 20 atau 2,5")
            continue
        if nilai <= 0:
            print("  Angka harus lebih dari 0.")
            continue
        return nilai


def mode_interaktif():
    print("=== Kalkulator Seduh Kopi ===")
    while True:
        print("\nMenu:")
        print("  1. Hitung rasio dari berat kopi")
        print("  2. Hitung rasio dari volume air")
        print("  3. Lihat resep metode seduh")
        print("  4. Perkiraan kafein")
        print("  5. Timer seduh")
        print("  0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        try:
            if pilihan == "0":
                print("Sampai jumpa!")
                return
            elif pilihan == "1":
                kopi = tanya_angka("Berat kopi (gram): ")
                rasio = tanya_angka("Rasio 1 : ... [15]: ", bawaan=15.0)
                tampil_rasio(*hitung_rasio(kopi=kopi, rasio=rasio))
            elif pilihan == "2":
                air = tanya_angka("Volume air (ml): ")
                rasio = tanya_angka("Rasio 1 : ... [15]: ", bawaan=15.0)
                tampil_rasio(*hitung_rasio(air=air, rasio=rasio))
            elif pilihan == "3":
                print("Metode:", ", ".join(sorted(METODE)))
                kunci = input("Nama metode: ").strip().lower()
                porsi = tanya_angka("Jumlah porsi [1]: ", bawaan=1.0)
                tampil_metode(kunci, porsi=porsi)
            elif pilihan == "4":
                kopi = tanya_angka("Berat kopi (gram): ")
                print(f"Perkiraan kafein: {fmt(perkiraan_kafein(kopi))} mg "
                      "(perkiraan kasar).")
                print("Patokan umum dewasa sehat: maksimal sekitar 400 mg/hari.")
            elif pilihan == "5":
                print("Metode:", ", ".join(sorted(METODE)))
                kunci = input("Nama metode: ").strip().lower()
                jalankan_timer(kunci)
            else:
                print("Pilihan tidak dikenal.")
        except ValueError as galat:
            print(f"  {galat}")
        except (EOFError, KeyboardInterrupt):
            print("\nSampai jumpa!")
            return


def buat_parser():
    parser = argparse.ArgumentParser(
        description="Kalkulator seduh kopi: rasio, resep metode, kafein, timer.")
    sub = parser.add_subparsers(dest="perintah")

    p = sub.add_parser("rasio", help="Hitung kopi/air dari rasio")
    p.add_argument("--kopi", type=float, help="Berat kopi dalam gram")
    p.add_argument("--air", type=float, help="Volume air dalam ml")
    p.add_argument("--rasio", type=float, default=15.0,
                   help="Rasio air per 1 gram kopi (bawaan 15)")

    p = sub.add_parser("metode", help="Lihat resep metode seduh")
    p.add_argument("nama", choices=sorted(METODE))
    p.add_argument("--porsi", type=float, default=1.0)
    p.add_argument("--kopi", type=float,
                   help="Skalakan resep mengikuti berat kopi ini (gram)")

    p = sub.add_parser("kafein", help="Perkirakan kandungan kafein")
    p.add_argument("--kopi", type=float, required=True,
                   help="Berat kopi dalam gram")

    p = sub.add_parser("timer", help="Jalankan timer langkah seduh")
    p.add_argument("nama", choices=sorted(METODE))

    sub.add_parser("daftar", help="Daftar metode yang tersedia")
    return parser


def main(argv=None):
    parser = buat_parser()
    args = parser.parse_args(argv)
    try:
        if args.perintah is None:
            mode_interaktif()
        elif args.perintah == "rasio":
            tampil_rasio(*hitung_rasio(kopi=args.kopi, air=args.air,
                                       rasio=args.rasio))
        elif args.perintah == "metode":
            tampil_metode(args.nama, porsi=args.porsi, kopi=args.kopi)
        elif args.perintah == "kafein":
            if args.kopi <= 0:
                raise ValueError("Berat kopi harus lebih dari 0.")
            print(f"Kopi {fmt(args.kopi)} gram -> perkiraan kafein "
                  f"{fmt(perkiraan_kafein(args.kopi))} mg (perkiraan kasar).")
            print("Patokan umum dewasa sehat: maksimal sekitar 400 mg/hari.")
        elif args.perintah == "timer":
            jalankan_timer(args.nama)
        elif args.perintah == "daftar":
            for kunci in sorted(METODE):
                dasar = METODE[kunci]
                print(f"{kunci:<14} {dasar['nama']} "
                      f"({fmt(dasar['kopi'])} g kopi : {fmt(dasar['air'])} ml air)")
    except ValueError as galat:
        print(f"Galat: {galat}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
