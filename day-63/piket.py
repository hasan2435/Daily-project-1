#!/usr/bin/env python3
"""Pembuat Jadwal Piket & Rotasi Tugas.

Membuat jadwal piket yang adil untuk kelas, kantor, kos, atau tim kecil:
petugas bergiliran secara merata, tidak ada yang kebagian dua hari
berturut-turut (selama jumlah orang mencukupi), akhir pekan bisa
dilewati, dan tugas harian bisa dibagi bergiliran juga.

Hanya memakai pustaka standar Python.

Contoh:
    python3 piket.py
    python3 piket.py buat Andi Budi Citra Dedi Eka --hari 10
    python3 piket.py buat Andi Budi Citra Dedi --mulai 2027-01-04 --sampai 2027-01-29 --per-hari 2
    python3 piket.py buat --file nama.txt --hari 14 --tugas "Sapu,Pel,Buang sampah" --simpan jadwal.csv
"""

import argparse
import csv
import random
import sys
from collections import Counter
from datetime import date, timedelta

NAMA_HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
NAMA_BULAN = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
]


def format_tanggal(tgl):
    return "%s, %d %s %d" % (
        NAMA_HARI[tgl.weekday()], tgl.day, NAMA_BULAN[tgl.month - 1], tgl.year,
    )


def parse_tanggal(teks):
    try:
        tahun, bulan, hari = (int(bagian) for bagian in teks.split("-"))
        return date(tahun, bulan, hari)
    except (ValueError, TypeError):
        raise SystemExit("Format tanggal harus YYYY-MM-DD, contoh: 2027-01-04")


def daftar_tanggal(mulai, jumlah_hari, lewati_akhir_pekan):
    hasil = []
    tgl = mulai
    while len(hasil) < jumlah_hari:
        if not (lewati_akhir_pekan and tgl.weekday() >= 5):
            hasil.append(tgl)
        tgl += timedelta(days=1)
    return hasil


def buat_jadwal(nama, tanggal_list, per_hari, seed=None):
    """Rotasi adil: urutan diacak sekali, lalu digeser terus.

    Karena giliran berjalan seperti antrean melingkar, selisih jumlah
    piket antarorang paling banyak satu, dan seseorang tidak piket dua
    hari berturut-turut selama per_hari < jumlah orang.
    """
    rng = random.Random(seed)
    urutan = list(nama)
    rng.shuffle(urutan)
    jadwal = []
    posisi = 0
    total = len(urutan)
    for tgl in tanggal_list:
        petugas = [urutan[(posisi + i) % total] for i in range(per_hari)]
        jadwal.append((tgl, petugas))
        posisi = (posisi + per_hari) % total
    return jadwal


def bagi_tugas(petugas, tugas_list, geser):
    """Pasangkan petugas dengan tugas, digeser tiap hari agar bergilir."""
    if not tugas_list:
        return [(orang, "") for orang in petugas]
    hasil = []
    for i, orang in enumerate(petugas):
        hasil.append((orang, tugas_list[(geser + i) % len(tugas_list)]))
    return hasil


def tampilkan(jadwal, tugas_list):
    print()
    print("JADWAL PIKET")
    print("=" * 60)
    for indeks, (tgl, petugas) in enumerate(jadwal):
        pasangan = bagi_tugas(petugas, tugas_list, indeks)
        isi = ", ".join(
            "%s (%s)" % (orang, tugas) if tugas else orang
            for orang, tugas in pasangan
        )
        print("%-28s %s" % (format_tanggal(tgl), isi))
    print("=" * 60)


def tampilkan_statistik(jadwal, nama):
    hitung = Counter()
    for _, petugas in jadwal:
        hitung.update(petugas)
    print()
    print("Jumlah piket per orang:")
    for orang in sorted(nama, key=lambda o: (-hitung[o], o.lower())):
        print("  %-20s %d kali" % (orang, hitung[orang]))
    nilai = [hitung[orang] for orang in nama]
    if max(nilai) - min(nilai) <= 1:
        print("Pembagian adil: selisih terbanyak dan tersedikit maksimal 1.")
    else:
        print("Selisih terbanyak dan tersedikit: %d kali." % (max(nilai) - min(nilai)))


def simpan_jadwal(jadwal, tugas_list, berkas):
    if berkas.lower().endswith(".csv"):
        with open(berkas, "w", newline="", encoding="utf-8") as f:
            penulis = csv.writer(f)
            penulis.writerow(["tanggal", "hari", "petugas", "tugas"])
            for indeks, (tgl, petugas) in enumerate(jadwal):
                for orang, tugas in bagi_tugas(petugas, tugas_list, indeks):
                    penulis.writerow(
                        [tgl.isoformat(), NAMA_HARI[tgl.weekday()], orang, tugas]
                    )
    else:
        with open(berkas, "w", encoding="utf-8") as f:
            f.write("JADWAL PIKET\n")
            f.write("=" * 60 + "\n")
            for indeks, (tgl, petugas) in enumerate(jadwal):
                pasangan = bagi_tugas(petugas, tugas_list, indeks)
                isi = ", ".join(
                    "%s (%s)" % (orang, tugas) if tugas else orang
                    for orang, tugas in pasangan
                )
                f.write("%-28s %s\n" % (format_tanggal(tgl), isi))
    print("Jadwal disimpan ke %s" % berkas)


def baca_nama_dari_berkas(berkas):
    with open(berkas, encoding="utf-8") as f:
        return [baris.strip() for baris in f if baris.strip()]


def jalankan_buat(args):
    nama = list(args.nama)
    if args.file:
        try:
            nama.extend(baca_nama_dari_berkas(args.file))
        except OSError as galat:
            raise SystemExit("Tidak bisa membaca berkas nama: %s" % galat)
    # Buang duplikat, urutan pertama yang dipakai.
    terlihat = set()
    nama_bersih = []
    for orang in nama:
        kunci = orang.lower()
        if kunci not in terlihat:
            terlihat.add(kunci)
            nama_bersih.append(orang)
    nama = nama_bersih

    if len(nama) < 2:
        raise SystemExit("Butuh minimal 2 nama. Contoh: python3 piket.py buat Andi Budi Citra")
    if args.per_hari < 1:
        raise SystemExit("--per-hari minimal 1.")
    if args.per_hari > len(nama):
        raise SystemExit(
            "--per-hari (%d) melebihi jumlah orang (%d)." % (args.per_hari, len(nama))
        )

    mulai = parse_tanggal(args.mulai) if args.mulai else date.today()
    if args.sampai:
        sampai = parse_tanggal(args.sampai)
        if sampai < mulai:
            raise SystemExit("Tanggal --sampai tidak boleh sebelum --mulai.")
        semua = []
        tgl = mulai
        while tgl <= sampai:
            if not (args.lewati_akhir_pekan and tgl.weekday() >= 5):
                semua.append(tgl)
            tgl += timedelta(days=1)
        tanggal_list = semua
    else:
        if args.hari < 1:
            raise SystemExit("--hari minimal 1.")
        tanggal_list = daftar_tanggal(mulai, args.hari, args.lewati_akhir_pekan)

    if not tanggal_list:
        raise SystemExit("Tidak ada tanggal yang dihasilkan, periksa rentangnya.")

    tugas_list = []
    if args.tugas:
        tugas_list = [t.strip() for t in args.tugas.split(",") if t.strip()]

    jadwal = buat_jadwal(nama, tanggal_list, args.per_hari, seed=args.seed)
    tampilkan(jadwal, tugas_list)
    tampilkan_statistik(jadwal, nama)
    if args.per_hari == len(nama):
        print("Catatan: semua orang piket setiap hari karena --per-hari sama "
              "dengan jumlah orang.")
    if args.simpan:
        simpan_jadwal(jadwal, tugas_list, args.simpan)


def tanya_angka(pesan, bawaan):
    teks = input("%s [%d]: " % (pesan, bawaan)).strip()
    if not teks:
        return bawaan
    try:
        return int(teks)
    except ValueError:
        print("Bukan angka, memakai %d." % bawaan)
        return bawaan


def mode_interaktif():
    print("Pembuat Jadwal Piket & Rotasi Tugas")
    print("Ketik nama petugas dipisah koma, contoh: Andi, Budi, Citra, Dedi")
    teks = input("Nama petugas: ").strip()
    nama = [bagian.strip() for bagian in teks.split(",") if bagian.strip()]
    if len(nama) < 2:
        print("Butuh minimal 2 nama.")
        return
    hari = tanya_angka("Berapa hari jadwal dibuat", 7)
    per_hari = tanya_angka("Petugas per hari", 1)
    per_hari = max(1, min(per_hari, len(nama)))
    jawab = input("Lewati Sabtu-Minggu? (y/n) [y]: ").strip().lower()
    lewati = jawab != "n"
    tugas_teks = input("Tugas harian dipisah koma (boleh kosong): ").strip()
    tugas_list = [t.strip() for t in tugas_teks.split(",") if t.strip()]

    tanggal_list = daftar_tanggal(date.today(), hari, lewati)
    jadwal = buat_jadwal(nama, tanggal_list, per_hari)
    tampilkan(jadwal, tugas_list)
    tampilkan_statistik(jadwal, nama)

    berkas = input("Simpan ke berkas .txt/.csv (kosongkan bila tidak): ").strip()
    if berkas:
        simpan_jadwal(jadwal, tugas_list, berkas)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Pembuat jadwal piket dan rotasi tugas yang adil."
    )
    sub = parser.add_subparsers(dest="perintah")

    p_buat = sub.add_parser("buat", help="buat jadwal piket")
    p_buat.add_argument("nama", nargs="*", help="nama petugas, pisahkan dengan spasi")
    p_buat.add_argument("--file", help="berkas teks berisi nama, satu nama per baris")
    p_buat.add_argument("--hari", type=int, default=7,
                        help="jumlah hari jadwal (bawaan 7)")
    p_buat.add_argument("--mulai", help="tanggal mulai, format YYYY-MM-DD")
    p_buat.add_argument("--sampai", help="tanggal akhir, format YYYY-MM-DD")
    p_buat.add_argument("--per-hari", type=int, default=1,
                        help="jumlah petugas per hari (bawaan 1)")
    p_buat.add_argument("--lewati-akhir-pekan", action="store_true",
                        help="jangan jadwalkan Sabtu dan Minggu")
    p_buat.add_argument("--tugas",
                        help='daftar tugas dipisah koma, contoh "Sapu,Pel,Buang sampah"')
    p_buat.add_argument("--seed", type=int,
                        help="angka acuan agar urutan acak bisa diulang persis")
    p_buat.add_argument("--simpan", help="simpan jadwal ke berkas .txt atau .csv")

    args = parser.parse_args(argv)
    if args.perintah == "buat":
        jalankan_buat(args)
    else:
        mode_interaktif()
    return 0


if __name__ == "__main__":
    sys.exit(main())
