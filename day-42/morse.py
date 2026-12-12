#!/usr/bin/env python3
"""Penerjemah Kode Morse di terminal.

Ubah teks menjadi kode Morse, terjemahkan kode Morse kembali menjadi
teks, lihat daftar kode, atau latihan menebak huruf dari kodenya.
Hanya memakai pustaka standar Python.
"""

import argparse
import random
import sys

KODE = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".",
    "F": "..-.", "G": "--.", "H": "....", "I": "..", "J": ".---",
    "K": "-.-", "L": ".-..", "M": "--", "N": "-.", "O": "---",
    "P": ".--.", "Q": "--.-", "R": ".-.", "S": "...", "T": "-",
    "U": "..-", "V": "...-", "W": ".--", "X": "-..-", "Y": "-.--",
    "Z": "--..",
    "0": "-----", "1": ".----", "2": "..---", "3": "...--",
    "4": "....-", "5": ".....", "6": "-....", "7": "--...",
    "8": "---..", "9": "----.",
    ".": ".-.-.-", ",": "--..--", "?": "..--..", "'": ".----.",
    "!": "-.-.--", "/": "-..-.", "(": "-.--.", ")": "-.--.-",
    "&": ".-...", ":": "---...", ";": "-.-.-.", "=": "-...-",
    "+": ".-.-.", "-": "-....-", "_": "..--.-", '"': ".-..-.",
    "@": ".--.-.",
}
BALIK = {kode: huruf for huruf, kode in KODE.items()}


def ke_morse(teks):
    """Ubah teks menjadi kode Morse. Kata dipisah tanda '/'."""
    kata_hasil = []
    tidak_dikenal = []
    for kata in teks.upper().split():
        huruf_hasil = []
        for huruf in kata:
            if huruf in KODE:
                huruf_hasil.append(KODE[huruf])
            else:
                tidak_dikenal.append(huruf)
        if huruf_hasil:
            kata_hasil.append(" ".join(huruf_hasil))
    return " / ".join(kata_hasil), tidak_dikenal


def dari_morse(kode):
    """Terjemahkan kode Morse menjadi teks.

    Huruf dipisah spasi, kata dipisah '/' (boleh juga ' / ').
    """
    kata_hasil = []
    tidak_dikenal = []
    for kata in kode.replace("/", " / ").split(" / "):
        huruf_hasil = []
        for potong in kata.split():
            if potong == "/":
                continue
            if potong in BALIK:
                huruf_hasil.append(BALIK[potong])
            else:
                tidak_dikenal.append(potong)
                huruf_hasil.append("?")
        if huruf_hasil:
            kata_hasil.append("".join(huruf_hasil))
    return " ".join(kata_hasil), tidak_dikenal


def tampil_daftar():
    print("Daftar kode Morse")
    print("=================")
    huruf = [k for k in KODE if k.isalpha()]
    angka = [k for k in KODE if k.isdigit()]
    tanda = [k for k in KODE if not k.isalnum()]
    for judul, daftar in (("Huruf", huruf), ("Angka", angka),
                          ("Tanda baca", tanda)):
        print("\n" + judul + ":")
        baris = [f"{k} {KODE[k]:<7}" for k in daftar]
        for i in range(0, len(baris), 4):
            print("  ".join(baris[i:i + 4]))


def latihan(jumlah=10, benih=None):
    """Kuis menebak huruf/angka dari kode Morse-nya."""
    acak = random.Random(benih)
    pilihan = [k for k in KODE if k.isalnum()]
    benar = 0
    print(f"Latihan Morse: {jumlah} soal. Ketik huruf/angkanya, "
          "atau 'keluar' untuk berhenti.")
    for nomor in range(1, jumlah + 1):
        huruf = acak.choice(pilihan)
        try:
            jawab = input(f"{nomor}. {KODE[huruf]}  = ").strip().upper()
        except (EOFError, KeyboardInterrupt):
            print("\nLatihan berhenti.")
            break
        if jawab.lower() == "keluar":
            print("Latihan berhenti.")
            break
        if jawab == huruf:
            benar += 1
            print("   Benar!")
        else:
            print(f"   Kurang tepat, jawabannya {huruf}.")
    else:
        print(f"\nSelesai. Skor: {benar} dari {jumlah} "
              f"({benar * 100 // jumlah if jumlah else 0}%).")
        return
    print(f"Skor sementara: {benar} benar.")


def menu():
    print("Penerjemah Kode Morse")
    print("=====================")
    while True:
        print("\n1. Teks ke Morse")
        print("2. Morse ke teks")
        print("3. Daftar kode")
        print("4. Latihan menebak")
        print("5. Keluar")
        try:
            pilih = input("Pilih menu (1-5): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSampai jumpa!")
            return
        if pilih == "1":
            teks = input("Teks: ")
            hasil, asing = ke_morse(teks)
            print("Morse:", hasil or "(kosong)")
            if asing:
                print("Karakter tidak dikenal dilewati:",
                      " ".join(sorted(set(asing))))
        elif pilih == "2":
            kode = input("Kode Morse (huruf pisah spasi, kata pisah /): ")
            hasil, asing = dari_morse(kode)
            print("Teks:", hasil or "(kosong)")
            if asing:
                print("Kode tidak dikenal:", " ".join(asing))
        elif pilih == "3":
            tampil_daftar()
        elif pilih == "4":
            latihan()
        elif pilih == "5":
            print("Sampai jumpa!")
            return
        else:
            print("Pilihan tidak dikenal, ketik angka 1-5.")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Penerjemah Kode Morse di terminal.")
    sub = parser.add_subparsers(dest="perintah")

    p = sub.add_parser("ke", help="ubah teks menjadi kode Morse")
    p.add_argument("teks", nargs="+", help="teks yang akan diubah")

    p = sub.add_parser("dari", help="terjemahkan kode Morse menjadi teks")
    p.add_argument("kode", nargs="+", help="kode Morse, mis. '... --- ...'")

    sub.add_parser("daftar", help="tampilkan daftar kode Morse")

    p = sub.add_parser("latihan", help="latihan menebak huruf dari kodenya")
    p.add_argument("--jumlah", type=int, default=10,
                   help="jumlah soal (default 10)")
    p.add_argument("--benih", type=int, default=None,
                   help="benih acak supaya soal bisa diulang sama persis")

    args = parser.parse_args(argv)

    if args.perintah == "ke":
        hasil, asing = ke_morse(" ".join(args.teks))
        print(hasil)
        if asing:
            print("Karakter tidak dikenal dilewati:",
                  " ".join(sorted(set(asing))), file=sys.stderr)
    elif args.perintah == "dari":
        hasil, asing = dari_morse(" ".join(args.kode))
        print(hasil)
        if asing:
            print("Kode tidak dikenal:", " ".join(asing), file=sys.stderr)
    elif args.perintah == "daftar":
        tampil_daftar()
    elif args.perintah == "latihan":
        if args.jumlah < 1:
            parser.error("--jumlah harus minimal 1")
        latihan(args.jumlah, args.benih)
    else:
        menu()
    return 0


if __name__ == "__main__":
    sys.exit(main())
