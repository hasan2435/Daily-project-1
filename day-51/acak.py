#!/usr/bin/env python3
"""Pembagi Kelompok & Pengacak Nama.

Alat terminal untuk mengacak daftar nama: membagi peserta menjadi
beberapa kelompok yang seimbang, memilih pemenang undian, dan membuat
urutan presentasi. Python standar saja, tanpa library tambahan.

Contoh:
    python3 acak.py kelompok Andi Budi Citra Dedi Eka --jumlah 2
    python3 acak.py kelompok --file nama.txt --jumlah 4 --seed 42
    python3 acak.py undian Andi Budi Citra Dedi --pemenang 2
    python3 acak.py urutan Andi Budi Citra Dedi
    python3 acak.py            # mode interaktif
"""

import argparse
import random
import sys


def baca_nama(args):
    """Kumpulkan nama dari argumen dan/atau berkas teks (satu per baris)."""
    nama = list(args.nama or [])
    if getattr(args, "file", None):
        try:
            with open(args.file, encoding="utf-8") as berkas:
                for baris in berkas:
                    baris = baris.strip()
                    if baris and not baris.startswith("#"):
                        nama.append(baris)
        except OSError as galat:
            print(f"Tidak bisa membaca berkas: {galat}")
            return None
    # Buang duplikat persis, urutan pertama dipertahankan.
    terlihat = set()
    bersih = []
    for item in nama:
        kunci = item.casefold()
        if kunci not in terlihat:
            terlihat.add(kunci)
            bersih.append(item)
    return bersih


def acak(nama, seed=None):
    hasil = list(nama)
    random.Random(seed).shuffle(hasil)
    return hasil


def bagi_kelompok(nama, jumlah, seed=None):
    """Bagi nama ke `jumlah` kelompok; selisih anggota paling banyak 1."""
    if jumlah < 1:
        raise ValueError("Jumlah kelompok minimal 1.")
    if jumlah > len(nama):
        raise ValueError(
            f"Jumlah kelompok ({jumlah}) melebihi jumlah nama ({len(nama)})."
        )
    teracak = acak(nama, seed)
    kelompok = [[] for _ in range(jumlah)]
    for indeks, item in enumerate(teracak):
        kelompok[indeks % jumlah].append(item)
    return kelompok


def tampil_kelompok(kelompok):
    baris = []
    for nomor, anggota in enumerate(kelompok, start=1):
        baris.append(f"Kelompok {nomor} ({len(anggota)} orang):")
        for item in anggota:
            baris.append(f"  - {item}")
    return "\n".join(baris)


def simpan(teks, tujuan):
    if not tujuan:
        return
    with open(tujuan, "w", encoding="utf-8") as berkas:
        berkas.write(teks + "\n")
    print(f"\nHasil disimpan ke {tujuan}")


def perintah_kelompok(args):
    nama = baca_nama(args)
    if not nama:
        print("Belum ada nama. Berikan nama sebagai argumen atau lewat --file.")
        return 1
    try:
        kelompok = bagi_kelompok(nama, args.jumlah, args.seed)
    except ValueError as galat:
        print(galat)
        return 1
    teks = tampil_kelompok(kelompok)
    print(teks)
    simpan(teks, args.simpan)
    return 0


def perintah_undian(args):
    nama = baca_nama(args)
    if not nama:
        print("Belum ada nama. Berikan nama sebagai argumen atau lewat --file.")
        return 1
    if args.pemenang < 1 or args.pemenang > len(nama):
        print(f"Jumlah pemenang harus antara 1 dan {len(nama)}.")
        return 1
    pemenang = acak(nama, args.seed)[: args.pemenang]
    baris = [f"Pemenang undian ({len(pemenang)} dari {len(nama)} peserta):"]
    baris += [f"  {i}. {item}" for i, item in enumerate(pemenang, start=1)]
    teks = "\n".join(baris)
    print(teks)
    simpan(teks, args.simpan)
    return 0


def perintah_urutan(args):
    nama = baca_nama(args)
    if not nama:
        print("Belum ada nama. Berikan nama sebagai argumen atau lewat --file.")
        return 1
    teracak = acak(nama, args.seed)
    baris = ["Urutan tampil / presentasi:"]
    baris += [f"  {i}. {item}" for i, item in enumerate(teracak, start=1)]
    teks = "\n".join(baris)
    print(teks)
    simpan(teks, args.simpan)
    return 0


def minta_nama():
    print("Masukkan nama, pisahkan dengan koma (contoh: Andi, Budi, Citra).")
    mentah = input("Nama: ")
    return [item.strip() for item in mentah.split(",") if item.strip()]


def mode_interaktif():
    print("=== Pembagi Kelompok & Pengacak Nama ===")
    while True:
        print("\n1. Bagi kelompok")
        print("2. Undian pemenang")
        print("3. Urutan presentasi")
        print("0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "0":
            print("Sampai jumpa!")
            return 0
        if pilihan not in {"1", "2", "3"}:
            print("Pilihan tidak dikenal, coba lagi.")
            continue
        nama = minta_nama()
        if not nama:
            print("Belum ada nama yang dimasukkan.")
            continue
        if pilihan == "1":
            try:
                jumlah = int(input("Jumlah kelompok: "))
                print("\n" + tampil_kelompok(bagi_kelompok(nama, jumlah)))
            except ValueError as galat:
                print(f"Masukan tidak valid: {galat}")
        elif pilihan == "2":
            try:
                jumlah = int(input("Jumlah pemenang: "))
            except ValueError:
                print("Jumlah pemenang harus berupa angka.")
                continue
            if jumlah < 1 or jumlah > len(nama):
                print(f"Jumlah pemenang harus antara 1 dan {len(nama)}.")
                continue
            for i, item in enumerate(acak(nama)[:jumlah], start=1):
                print(f"  {i}. {item}")
        else:
            for i, item in enumerate(acak(nama), start=1):
                print(f"  {i}. {item}")


def buat_parser():
    parser = argparse.ArgumentParser(
        description="Bagi kelompok, undian pemenang, dan urutan presentasi "
        "dari daftar nama."
    )
    sub = parser.add_subparsers(dest="perintah")

    def tambah_umum(p):
        p.add_argument("nama", nargs="*", help="daftar nama peserta")
        p.add_argument(
            "--file",
            help="berkas teks berisi nama, satu nama per baris "
            "(baris diawali # diabaikan)",
        )
        p.add_argument(
            "--seed",
            type=int,
            default=None,
            help="angka benih agar hasil acak bisa diulang persis",
        )
        p.add_argument("--simpan", help="simpan hasil ke berkas teks ini")

    p_kelompok = sub.add_parser("kelompok", help="bagi nama menjadi kelompok")
    tambah_umum(p_kelompok)
    p_kelompok.add_argument(
        "--jumlah", type=int, default=2, help="jumlah kelompok (bawaan 2)"
    )
    p_kelompok.set_defaults(fungsi=perintah_kelompok)

    p_undian = sub.add_parser("undian", help="pilih pemenang secara acak")
    tambah_umum(p_undian)
    p_undian.add_argument(
        "--pemenang", type=int, default=1, help="jumlah pemenang (bawaan 1)"
    )
    p_undian.set_defaults(fungsi=perintah_undian)

    p_urutan = sub.add_parser("urutan", help="acak urutan tampil/presentasi")
    tambah_umum(p_urutan)
    p_urutan.set_defaults(fungsi=perintah_urutan)
    return parser


def main(argv=None):
    parser = buat_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "fungsi", None):
        return mode_interaktif()
    return args.fungsi(args)


if __name__ == "__main__":
    sys.exit(main())
