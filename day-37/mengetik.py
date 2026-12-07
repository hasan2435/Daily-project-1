#!/usr/bin/env python3
"""Tes Kecepatan Mengetik — Day 37 Daily Project 1.

Uji kecepatan mengetik Bahasa Indonesia di terminal. Ketik ulang
teks yang ditampilkan secepat dan setepat mungkin; program
menghitung kata per menit (WPM), akurasi, dan menunjukkan kesalahan
ketik, lalu menyimpan skor terbaik dan riwayat tes.

Fitur:

    - Tes teks dengan tiga tingkat kesulitan: mudah, sedang, sulit.
    - Tes kata acak: ketik sejumlah kata acak yang ditampilkan.
    - Mode sprint: ketik kata acak sebanyak-banyaknya dalam waktu
      yang ditentukan (default 60 detik).
    - WPM dihitung dari jumlah karakter benar dibagi 5 per menit;
      akurasi adalah persentase karakter yang diketik benar.
    - Statistik: jumlah tes, WPM terbaik dan rata-rata, akurasi
      terbaik dan rata-rata, serta tes terakhir.
    - Riwayat 20 tes terakhir.
    - Benih acak (--benih) supaya teks yang sama bisa diulang untuk
      latihan atau perbandingan.

Hanya memakai pustaka standar Python, tanpa pustaka tambahan.

Cara menjalankan:

    python3 mengetik.py
    python3 mengetik.py main --kesulitan sedang
    python3 mengetik.py main --kesulitan sulit --benih 7
    python3 mengetik.py kata --jumlah 15
    python3 mengetik.py sprint --detik 60
    python3 mengetik.py statistik
    python3 mengetik.py riwayat

Data disimpan di `mengetik.json` pada folder tempat program
dijalankan; berkas data itu milik pengguna, bukan bagian dari
proyek.
"""

import argparse
import json
import os
import random
import sys
import time
from datetime import date

DATA_FILE = "mengetik.json"

KESULITAN = ["mudah", "sedang", "sulit"]

# Jumlah kata per baris pada mode sprint.
KATA_PER_BARIS = 8

# Jumlah tes yang disimpan untuk riwayat dan statistik.
MAKS_RIWAYAT = 50

# Batas waktu sprint yang diizinkan (detik).
DETIK_MIN = 10
DETIK_MAKS = 300

TEKS = {
    "mudah": [
        "Saya makan nasi goreng di pagi hari.",
        "Kucing itu tidur di bawah meja kayu.",
        "Ibu pergi ke pasar membeli sayur segar.",
        "Hujan turun deras sejak tadi malam.",
        "Anak-anak bermain bola di lapangan desa.",
        "Buku ini bercerita tentang seorang petani.",
        "Kami belajar bahasa Indonesia setiap hari.",
        "Ayah memperbaiki sepeda di halaman rumah.",
        "Burung berkicau di atas pohon mangga.",
        "Mereka berangkat ke sekolah naik sepeda.",
    ],
    "sedang": [
        "Setiap pagi, saya menyeduh secangkir kopi sebelum mulai bekerja di meja kecil dekat jendela.",
        "Perpustakaan kota mengadakan lomba membaca untuk anak-anak selama libur sekolah bulan ini.",
        "Para petani di desa itu menanam padi dua kali setahun dan menjual hasilnya ke pasar terdekat.",
        "Kereta api berangkat tepat waktu dari stasiun dan tiba di tujuan sebelum matahari terbenam.",
        "Untuk menjaga kesehatan, kita perlu tidur cukup, makan teratur, dan berolahraga secara rutin.",
        "Sungai yang mengalir di belakang kampung menjadi sumber air bagi sawah dan kebun warga.",
        "Panitia menyiapkan panggung, kursi, dan pengeras suara sejak pagi untuk acara malam nanti.",
        "Di pasar tradisional, penjual menawarkan buah segar, sayur mayur, dan aneka kue buatan sendiri.",
        "Gunung itu tertutup kabut tipis ketika pendaki memulai perjalanan sebelum fajar menyingsing.",
        "Teknologi membantu pelajar di pelosok mengakses buku dan video pelajaran melalui telepon genggam.",
    ],
    "sulit": [
        "Menurut data tahun 2025, lebih dari 270 juta penduduk Indonesia tinggal di 38 provinsi yang tersebar dari Sabang sampai Merauke.",
        "Perubahan iklim menyebabkan musim hujan datang lebih awal; para ahli menyarankan petani menyesuaikan jadwal tanam agar panen tidak gagal.",
        "Dalam rapat kemarin, direktur menegaskan: anggaran proyek harus dievaluasi ulang sebelum akhir kuartal, tanpa mengorbankan kualitas layanan.",
        "Sejarah mencatat bahwa jalur perdagangan rempah pernah menghubungkan pelabuhan Nusantara dengan pedagang dari India, Tiongkok, dan Eropa.",
        "Meski harga bahan pokok naik 12,5% pada bulan lalu, pemerintah optimistis daya beli masyarakat tetap terjaga hingga akhir tahun.",
        "Peneliti menemukan bahwa membaca 20 menit setiap hari dapat meningkatkan kosakata anak hingga 1.000 kata baru dalam setahun.",
        "Jembatan sepanjang 1,2 kilometer itu diresmikan pada 17 Agustus 2024 dan menghubungkan dua kecamatan yang sebelumnya terpisah sungai.",
        "Untuk mengajukan beasiswa, siapkan transkrip nilai, surat rekomendasi, esai motivasi (maksimal 500 kata), dan pas foto terbaru.",
        "Kebijakan baru mewajibkan perusahaan dengan lebih dari 50 karyawan menyediakan ruang laktasi dan cuti melahirkan selama 3 bulan.",
        "Arkeolog memperkirakan situs itu berusia sekitar 1.500 tahun, berdasarkan temuan gerabah dan mata uang kuno di lapisan tanah terdalam.",
    ],
}

KATA_ACAK = [
    "saya", "kamu", "dia", "mereka", "kami", "kita", "rumah", "sekolah",
    "pasar", "buku", "meja", "kursi", "air", "nasi", "kopi", "teh",
    "pagi", "siang", "sore", "malam", "hari", "bulan", "tahun", "jalan",
    "jembatan", "gunung", "sungai", "laut", "pantai", "hutan", "sawah",
    "padi", "buah", "sayur", "ayam", "ikan", "kucing", "anjing", "burung",
    "bunga", "pohon", "daun", "batu", "tanah", "langit", "awan", "hujan",
    "angin", "panas", "dingin", "besar", "kecil", "tinggi", "rendah",
    "cepat", "lambat", "baru", "lama", "baik", "indah", "senang", "sedih",
    "belajar", "membaca", "menulis", "berlari", "berenang", "memasak",
    "bekerja", "bermain", "tidur", "bangun", "makan", "minum", "pergi",
    "pulang", "datang", "duduk", "berdiri", "tersenyum", "tertawa",
    "berbicara", "mendengar", "melihat", "merah", "hijau", "biru",
    "kuning", "putih", "hitam", "satu", "dua", "tiga", "empat", "lima",
    "anak", "ibu", "ayah", "kakak", "adik", "teman", "guru", "dokter",
    "petani", "nelayan",
]


def muat_data():
    """Muat data dari berkas JSON; kembalikan struktur kosong bila belum ada."""
    if not os.path.exists(DATA_FILE):
        return {"tes": []}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as berkas:
            data = json.load(berkas)
    except (json.JSONDecodeError, OSError):
        print("Peringatan: berkas data rusak atau tidak bisa dibaca; memakai data kosong.")
        return {"tes": []}
    data.setdefault("tes", [])
    return data


def simpan_data(data):
    """Simpan data ke berkas JSON."""
    with open(DATA_FILE, "w", encoding="utf-8") as berkas:
        json.dump(data, berkas, ensure_ascii=False, indent=2)


def pilih_teks(kesulitan, benih=None):
    """Pilih satu teks acak dari tingkat kesulitan yang diminta."""
    rng = random.Random(benih)
    return rng.choice(TEKS[kesulitan])


def pilih_kata(jumlah, benih=None):
    """Pilih sejumlah kata acak dari bank kata."""
    rng = random.Random(benih)
    return [rng.choice(KATA_ACAK) for _ in range(jumlah)]


def hitung_hasil(target, ketikan, detik):
    """Hitung WPM, akurasi, dan daftar kesalahan dari satu percobaan.

    WPM memakai rumus baku tes mengetik: satu kata dianggap 5
    karakter, dihitung dari karakter yang diketik dengan benar.
    Akurasi adalah persentase karakter target yang diketik benar.
    Karakter yang diketik lebih panjang dari target dihitung salah.
    """
    benar = 0
    salah = []
    for posisi, karakter in enumerate(target):
        if posisi < len(ketikan) and ketikan[posisi] == karakter:
            benar += 1
        else:
            diketik = ketikan[posisi] if posisi < len(ketikan) else "(kosong)"
            salah.append((posisi + 1, karakter, diketik))
    kelebihan = max(0, len(ketikan) - len(target))
    total_salah = len(salah) + kelebihan
    menit = detik / 60.0 if detik > 0 else 0.0
    wpm = (benar / 5.0) / menit if menit > 0 else 0.0
    akurasi = (benar / len(target) * 100.0) if target else 0.0
    return {
        "wpm": round(wpm, 1),
        "akurasi": round(akurasi, 1),
        "benar": benar,
        "salah": total_salah,
        "karakter": len(target),
        "detik": round(detik, 1),
        "rincian_salah": salah,
        "kelebihan": kelebihan,
    }


def tampilkan_hasil(target, ketikan, hasil):
    """Tampilkan ringkasan hasil satu percobaan beserta kesalahannya."""
    print()
    print(f"Waktu      : {hasil['detik']} detik")
    print(f"WPM        : {hasil['wpm']} kata/menit")
    print(f"Akurasi    : {hasil['akurasi']}%")
    print(f"Benar      : {hasil['benar']} dari {hasil['karakter']} karakter")
    print(f"Salah      : {hasil['salah']} karakter")
    if hasil["kelebihan"]:
        print(f"           : {hasil['kelebihan']} karakter lebih dari teks target")
    if hasil["rincian_salah"]:
        print()
        print("Kesalahan ketik (maksimal 5 yang pertama):")
        for posisi, seharusnya, diketik in hasil["rincian_salah"][:5]:
            print(f"  - karakter ke-{posisi}: seharusnya '{seharusnya}', diketik '{diketik}'")
    if hasil["akurasi"] >= 98 and hasil["wpm"] >= 40:
        print()
        print("Luar biasa! Cepat dan hampir tanpa salah.")
    elif hasil["akurasi"] >= 95:
        print()
        print("Bagus! Akurasinya tinggi; tinggal latih kecepatan.")
    elif hasil["akurasi"] >= 85:
        print()
        print("Lumayan. Coba perlambat sedikit supaya lebih akurat.")
    else:
        print()
        print("Terus berlatih — utamakan ketepatan dulu, kecepatan menyusul.")


def rekam_hasil(data, mode, kesulitan, hasil):
    """Simpan satu hasil tes ke riwayat (maksimal 50 entri terakhir)."""
    entri = {
        "tanggal": date.today().isoformat(),
        "mode": mode,
        "kesulitan": kesulitan,
        "wpm": hasil["wpm"],
        "akurasi": hasil["akurasi"],
        "detik": hasil["detik"],
        "benar": hasil["benar"],
        "salah": hasil["salah"],
        "karakter": hasil["karakter"],
    }
    data["tes"].append(entri)
    data["tes"] = data["tes"][-MAKS_RIWAYAT:]
    simpan_data(data)


def mulai_atau_batal():
    """Minta Enter untuk mulai; kembalikan False bila dibatalkan (EOF)."""
    try:
        input("Tekan Enter untuk mulai... ")
    except EOFError:
        print("\nDibatalkan.")
        return False
    return True


def baca_ketikan(diam=False):
    """Baca satu baris ketikan; kembalikan None bila dibatalkan (EOF)."""
    try:
        return input("> ")
    except EOFError:
        if not diam:
            print("\nDibatalkan.")
        return None


def perintah_main(args):
    """Jalankan satu tes mengetik dari teks sesuai tingkat kesulitan."""
    if args.kesulitan not in KESULITAN:
        print(f"Kesulitan tidak dikenal: {args.kesulitan}. Pilih: {', '.join(KESULITAN)}.")
        return
    data = muat_data()
    teks = pilih_teks(args.kesulitan, args.benih)
    print(f"Tes mengetik — kesulitan {args.kesulitan}.")
    print("Ketik ulang teks berikut ini:")
    print()
    print(f"  {teks}")
    print()
    print("Waktu dihitung sejak kamu mulai mengetik sampai menekan Enter.")
    if not mulai_atau_batal():
        return
    mulai = time.perf_counter()
    ketikan = baca_ketikan()
    if ketikan is None:
        return
    detik = time.perf_counter() - mulai
    hasil = hitung_hasil(teks, ketikan, detik)
    tampilkan_hasil(teks, ketikan, hasil)
    rekam_hasil(data, "teks", args.kesulitan, hasil)
    print()
    print("Hasil tersimpan. Lihat statistik dengan: python3 mengetik.py statistik")


def perintah_kata(args):
    """Jalankan satu tes mengetik dari sejumlah kata acak."""
    if args.jumlah < 1 or args.jumlah > 50:
        print("Jumlah kata harus antara 1 dan 50.")
        return
    data = muat_data()
    kata = pilih_kata(args.jumlah, args.benih)
    target = " ".join(kata)
    print(f"Tes kata acak — {args.jumlah} kata.")
    print("Ketik ulang kata-kata berikut ini:")
    print()
    print(f"  {target}")
    print()
    print("Waktu dihitung sejak kamu mulai mengetik sampai menekan Enter.")
    if not mulai_atau_batal():
        return
    mulai = time.perf_counter()
    ketikan = baca_ketikan()
    if ketikan is None:
        return
    detik = time.perf_counter() - mulai
    hasil = hitung_hasil(target, ketikan, detik)
    tampilkan_hasil(target, ketikan, hasil)
    rekam_hasil(data, "kata", "-", hasil)
    print()
    print("Hasil tersimpan. Lihat statistik dengan: python3 mengetik.py statistik")


def perintah_sprint(args):
    """Jalankan mode sprint: ketik kata acak sebanyak-banyaknya."""
    if args.detik < DETIK_MIN or args.detik > DETIK_MAKS:
        print(f"Durasi sprint harus antara {DETIK_MIN} dan {DETIK_MAKS} detik.")
        return
    data = muat_data()
    rng = random.Random(args.benih)
    print(f"Sprint {args.detik} detik — ketik kata-kata berikut secepat mungkin.")
    print("Satu baris berisi 8 kata. Tekan Enter pada baris kosong untuk berhenti.")
    print()
    if not mulai_atau_batal():
        return
    mulai = time.perf_counter()
    total_benar = 0
    total_kata = 0
    baris_selesai = 0
    while True:
        if time.perf_counter() - mulai >= args.detik:
            break
        kata = [rng.choice(KATA_ACAK) for _ in range(KATA_PER_BARIS)]
        print(" ".join(kata))
        ketikan = baca_ketikan(diam=True)
        if ketikan is None or not ketikan.strip():
            break
        kata_diketik = ketikan.split()
        for posisi, satu_kata in enumerate(kata):
            if posisi < len(kata_diketik) and kata_diketik[posisi] == satu_kata:
                total_benar += 1
        total_kata += len(kata)
        baris_selesai += 1
    detik = min(time.perf_counter() - mulai, float(args.detik))
    menit = detik / 60.0 if detik > 0 else 0.0
    wpm = total_benar / menit if menit > 0 else 0.0
    akurasi = (total_benar / total_kata * 100.0) if total_kata else 0.0
    hasil = {
        "wpm": round(wpm, 1),
        "akurasi": round(akurasi, 1),
        "benar": total_benar,
        "salah": total_kata - total_benar,
        "karakter": total_kata,
        "detik": round(detik, 1),
        "rincian_salah": [],
        "kelebihan": 0,
    }
    print()
    print(f"Sprint selesai — {baris_selesai} baris dalam {hasil['detik']} detik.")
    print(f"WPM        : {hasil['wpm']} kata/menit")
    print(f"Akurasi    : {hasil['akurasi']}%")
    print(f"Benar      : {total_benar} dari {total_kata} kata")
    print(f"Salah      : {total_kata - total_benar} kata")
    if total_kata:
        rekam_hasil(data, "sprint", "-", hasil)
        print()
        print("Hasil tersimpan. Lihat statistik dengan: python3 mengetik.py statistik")
    else:
        print()
        print("Tidak ada kata yang diketik; hasil tidak disimpan.")


def perintah_statistik(args):
    """Tampilkan statistik dari semua tes yang tersimpan."""
    data = muat_data()
    tes = data["tes"]
    if not tes:
        print("Belum ada tes yang tersimpan.")
        print("Mulai dengan: python3 mengetik.py")
        return
    wpms = [t["wpm"] for t in tes]
    akurasis = [t["akurasi"] for t in tes]
    print("Statistik tes mengetik")
    print(f"Jumlah tes     : {len(tes)}")
    for mode in ("teks", "kata", "sprint"):
        jumlah = sum(1 for t in tes if t["mode"] == mode)
        if jumlah:
            print(f"  - {mode:<7}: {jumlah} tes")
    print(f"WPM terbaik    : {max(wpms)} kata/menit")
    print(f"WPM rata-rata  : {round(sum(wpms) / len(wpms), 1)} kata/menit")
    print(f"Akurasi terbaik: {max(akurasis)}%")
    print(f"Akurasi rata-rata: {round(sum(akurasis) / len(akurasis), 1)}%")
    terakhir = tes[-1]
    print()
    print("Tes terakhir:")
    print(f"  {terakhir['tanggal']} — {terakhir['mode']} "
          f"({terakhir['kesulitan']}) — {terakhir['wpm']} WPM, "
          f"{terakhir['akurasi']}% akurat, {terakhir['detik']} detik")


def perintah_riwayat(args):
    """Tampilkan riwayat tes terakhir (maksimal 20 entri)."""
    data = muat_data()
    tes = data["tes"]
    if not tes:
        print("Belum ada tes yang tersimpan.")
        print("Mulai dengan: python3 mengetik.py")
        return
    jumlah = args.jumlah if args.jumlah and args.jumlah > 0 else 20
    print(f"Riwayat {min(jumlah, len(tes))} tes terakhir:")
    print()
    print(f"{'No':>3}  {'Tanggal':<10}  {'Mode':<7}  {'Kesulitan':<9}  {'WPM':>6}  {'Akurasi':>7}  {'Waktu':>7}")
    print("-" * 64)
    for nomor, entri in enumerate(reversed(tes[-jumlah:]), 1):
        print(f"{nomor:>3}  {entri['tanggal']:<10}  {entri['mode']:<7}  "
              f"{entri['kesulitan']:<9}  {entri['wpm']:>6}  {entri['akurasi']:>6}%  "
              f"{entri['detik']:>6} dtk")


def perintah_reset(args):
    """Hapus semua data tes yang tersimpan."""
    if not args.ya:
        print("Perintah ini menghapus semua tes yang tersimpan.")
        print("Jalankan lagi dengan --ya untuk mengonfirmasi:")
        print("  python3 mengetik.py reset --ya")
        return
    simpan_data({"tes": []})
    print("Semua data tes sudah dihapus.")


def daftar_perintah():
    """Tampilkan daftar perintah yang tersedia."""
    print("Perintah yang tersedia:")
    print()
    print("  main --kesulitan mudah|sedang|sulit [--benih N]")
    print("      Tes mengetik dari satu teks (default: sedang).")
    print("  kata [--jumlah N] [--benih N]")
    print("      Tes mengetik dari N kata acak (default 10).")
    print("  sprint [--detik N] [--benih N]")
    print("      Ketik kata acak sebanyak-banyaknya dalam N detik (default 60).")
    print("  statistik")
    print("      Tampilkan WPM terbaik dan rata-rata, akurasi, dan tes terakhir.")
    print("  riwayat [--jumlah N]")
    print("      Tampilkan riwayat tes terakhir (default 20).")
    print("  reset --ya")
    print("      Hapus semua data tes yang tersimpan.")
    print()
    print("Contoh:")
    print("  python3 mengetik.py main --kesulitan sulit --benih 7")
    print("  python3 mengetik.py kata --jumlah 15")
    print("  python3 mengetik.py sprint --detik 30")


def menu_interaktif():
    """Menu angka interaktif bila program dijalankan tanpa argumen."""
    while True:
        print()
        print("=== Tes Kecepatan Mengetik ===")
        print("1. Tes teks (pilih kesulitan)")
        print("2. Tes kata acak")
        print("3. Sprint 60 detik")
        print("4. Statistik")
        print("5. Riwayat")
        print("6. Reset data")
        print("0. Keluar")
        try:
            pilihan = input("Pilih (0-6): ").strip()
        except EOFError:
            print()
            break
        if pilihan == "0":
            print("Sampai jumpa, terus berlatih!")
            break
        elif pilihan == "1":
            kesulitan = input("Kesulitan (mudah/sedang/sulit, default sedang): ").strip().lower()
            if kesulitan not in KESULITAN:
                kesulitan = "sedang"
            perintah_main(argparse.Namespace(kesulitan=kesulitan, benih=None))
        elif pilihan == "2":
            jumlah_teks = input("Jumlah kata (default 10): ").strip()
            try:
                jumlah = int(jumlah_teks) if jumlah_teks else 10
            except ValueError:
                jumlah = 10
            perintah_kata(argparse.Namespace(jumlah=jumlah, benih=None))
        elif pilihan == "3":
            perintah_sprint(argparse.Namespace(detik=60, benih=None))
        elif pilihan == "4":
            perintah_statistik(argparse.Namespace())
        elif pilihan == "5":
            perintah_riwayat(argparse.Namespace(jumlah=20))
        elif pilihan == "6":
            perintah_reset(argparse.Namespace(ya=False))
        else:
            print("Pilihan tidak dikenal; ketik angka 0-6.")


def main():
    parser = argparse.ArgumentParser(
        description="Tes kecepatan mengetik Bahasa Indonesia di terminal."
    )
    parser.add_argument("--daftar", action="store_true",
                        help="tampilkan daftar perintah")
    sub = parser.add_subparsers(dest="perintah")

    p_main = sub.add_parser("main", help="tes mengetik dari satu teks")
    p_main.add_argument("--kesulitan", default="sedang",
                        help="mudah, sedang, atau sulit (default: sedang)")
    p_main.add_argument("--benih", type=int, default=None,
                        help="benih acak supaya teks bisa diulang")
    p_main.set_defaults(func=perintah_main)

    p_kata = sub.add_parser("kata", help="tes mengetik dari kata acak")
    p_kata.add_argument("--jumlah", type=int, default=10,
                        help="jumlah kata (default: 10)")
    p_kata.add_argument("--benih", type=int, default=None,
                        help="benih acak supaya kata bisa diulang")
    p_kata.set_defaults(func=perintah_kata)

    p_sprint = sub.add_parser("sprint", help="ketik kata acak sebanyak-banyaknya")
    p_sprint.add_argument("--detik", type=int, default=60,
                          help="durasi sprint dalam detik (default: 60)")
    p_sprint.add_argument("--benih", type=int, default=None,
                          help="benih acak supaya kata bisa diulang")
    p_sprint.set_defaults(func=perintah_sprint)

    p_stat = sub.add_parser("statistik", help="tampilkan statistik tes")
    p_stat.set_defaults(func=perintah_statistik)

    p_riwayat = sub.add_parser("riwayat", help="tampilkan riwayat tes")
    p_riwayat.add_argument("--jumlah", type=int, default=20,
                           help="jumlah entri (default: 20)")
    p_riwayat.set_defaults(func=perintah_riwayat)

    p_reset = sub.add_parser("reset", help="hapus semua data tes")
    p_reset.add_argument("--ya", action="store_true",
                         help="konfirmasi penghapusan")
    p_reset.set_defaults(func=perintah_reset)

    args = parser.parse_args()
    if args.daftar:
        daftar_perintah()
    elif hasattr(args, "func"):
        args.func(args)
    else:
        menu_interaktif()


if __name__ == "__main__":
    main()
