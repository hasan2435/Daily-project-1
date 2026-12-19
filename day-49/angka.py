#!/usr/bin/env python3
"""Angka Terbilang & Romawi — proyek harian ke-49.

Ubah angka menjadi kata (terbilang) Bahasa Indonesia seperti yang
ditulis di kwitansi, format nominal rupiah, dan konversi angka
Romawi dua arah. Python standar saja, tanpa library tambahan.

Cara menjalankan:
    python3 angka.py                      # mode interaktif (menu)
    python3 angka.py terbilang 1500000
    python3 angka.py terbilang 12,75
    python3 angka.py rupiah 1500000
    python3 angka.py romawi 2026
    python3 angka.py dari-romawi MMXXVI
"""

import sys

SATUAN = [
    "", "satu", "dua", "tiga", "empat", "lima",
    "enam", "tujuh", "delapan", "sembilan", "sepuluh", "sebelas",
]

SKALA = [
    "", "ribu", "juta", "miliar", "triliun",
    "kuadriliun", "kuintiliun",
]

BATAS = 10 ** (3 * len(SKALA))  # di bawah 1 sekstiliun


def _di_bawah_seribu(n):
    """Terbilang untuk 0 <= n < 1000 (tanpa kata 'nol')."""
    kata = []
    ratus, sisa = divmod(n, 100)
    if ratus == 1:
        kata.append("seratus")
    elif ratus > 1:
        kata.append(SATUAN[ratus] + " ratus")
    if sisa:
        if sisa < 12:
            kata.append(SATUAN[sisa])
        elif sisa < 20:
            kata.append(SATUAN[sisa - 10] + " belas")
        else:
            puluh, satuan = divmod(sisa, 10)
            bagian = SATUAN[puluh] + " puluh"
            if satuan:
                bagian += " " + SATUAN[satuan]
            kata.append(bagian)
    return " ".join(kata)


def terbilang_bulat(n):
    """Terbilang bilangan bulat (boleh negatif)."""
    if not isinstance(n, int):
        raise ValueError("terbilang_bulat butuh bilangan bulat")
    if abs(n) >= BATAS:
        raise ValueError(
            "angka terlalu besar (maksimal di bawah 1 sekstiliun)"
        )
    if n == 0:
        return "nol"
    if n < 0:
        return "minus " + terbilang_bulat(-n)
    kelompok = []
    while n:
        kelompok.append(n % 1000)
        n //= 1000
    kata = []
    for i in range(len(kelompok) - 1, -1, -1):
        nilai = kelompok[i]
        if nilai == 0:
            continue
        if i == 1 and nilai == 1:
            kata.append("seribu")
        elif SKALA[i]:
            kata.append(_di_bawah_seribu(nilai) + " " + SKALA[i])
        else:
            kata.append(_di_bawah_seribu(nilai))
    return " ".join(kata)


def parse_angka(teks):
    """Baca angka gaya Indonesia/umum menjadi (bulat, desimal_str).

    Menerima pemisah ribuan titik (1.500.000), koma desimal (12,75),
    atau titik desimal (12.75). Mengembalikan tuple (int, str|None).
    """
    teks = teks.strip().replace(" ", "").replace("_", "")
    if not teks:
        raise ValueError("angka kosong")
    negatif = teks.startswith("-")
    if teks[0] in "+-":
        teks = teks[1:]
    if not teks or any(c not in "0123456789.," for c in teks):
        raise ValueError(f"angka tidak valid: {teks!r}")

    desimal = None
    if "," in teks:
        # Koma = pemisah desimal, titik = pemisah ribuan.
        if teks.count(",") > 1:
            raise ValueError(f"angka tidak valid: {teks!r}")
        bulat, desimal = teks.split(",")
        bulat = bulat.replace(".", "")
    elif teks.count(".") > 1:
        # Banyak titik = pemisah ribuan, tanpa desimal.
        bulat = teks.replace(".", "")
    elif "." in teks:
        kiri, kanan = teks.split(".")
        if len(kanan) == 3 and kiri not in ("", "0"):
            bulat = kiri + kanan  # 1.500 berarti seribu lima ratus
        else:
            bulat, desimal = kiri, kanan
    else:
        bulat = teks

    if bulat == "" and desimal:
        bulat = "0"
    if not bulat.isdigit() or (desimal is not None and not desimal.isdigit()):
        raise ValueError(f"angka tidak valid: {teks!r}")
    nilai = int(bulat)
    if negatif:
        nilai = -nilai
    return nilai, desimal


def terbilang(teks):
    """Terbilang dari teks angka, termasuk bagian desimal."""
    bulat, desimal = parse_angka(teks)
    hasil = terbilang_bulat(bulat)
    if desimal is not None:
        digit = " ".join(
            "nol" if d == "0" else SATUAN[int(d)] for d in desimal
        )
        hasil += " koma " + digit
    return hasil


def format_rupiah(teks):
    """Format nominal: Rp1.500.000,00 plus terbilangnya."""
    bulat, desimal = parse_angka(teks)
    sen = (desimal or "0").ljust(2, "0")[:2]
    tanda = "-" if bulat < 0 else ""
    angka = f"{abs(bulat):,}".replace(",", ".")
    nominal = f"{tanda}Rp{angka},{sen}"
    kata = terbilang_bulat(bulat) + " rupiah"
    if sen != "00":
        kata += f" {terbilang_bulat(int(sen))} sen"
    return nominal, kata


ROMAWI = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
]

NILAI_ROMAWI = {simbol: nilai for nilai, simbol in ROMAWI if len(simbol) == 1}


def ke_romawi(n):
    """Ubah bilangan 1-3999 menjadi angka Romawi."""
    if not 1 <= n <= 3999:
        raise ValueError("angka Romawi hanya untuk 1 sampai 3999")
    hasil = []
    for nilai, simbol in ROMAWI:
        while n >= nilai:
            hasil.append(simbol)
            n -= nilai
    return "".join(hasil)


def dari_romawi(teks):
    """Ubah angka Romawi menjadi bilangan, dengan validasi ketat."""
    teks = teks.strip().upper()
    if not teks or any(c not in NILAI_ROMAWI for c in teks):
        raise ValueError(f"angka Romawi tidak valid: {teks!r}")
    total = 0
    sebelumnya = 0
    for c in reversed(teks):
        nilai = NILAI_ROMAWI[c]
        if nilai < sebelumnya:
            total -= nilai
        else:
            total += nilai
            sebelumnya = nilai
    # Tolak bentuk tidak baku seperti IIII, VV, atau IC.
    if not 1 <= total <= 3999 or ke_romawi(total) != teks:
        raise ValueError(f"angka Romawi tidak baku: {teks!r}")
    return total


def tampil_terbilang(teks):
    bulat, _ = parse_angka(teks)
    print(f"Angka     : {teks}")
    print(f"Terbilang : {terbilang(teks)}")
    print(f"Judul     : {terbilang(teks).title()}")
    if 1 <= bulat <= 3999:
        print(f"Romawi    : {ke_romawi(bulat)}")


def tampil_rupiah(teks):
    nominal, kata = format_rupiah(teks)
    print(f"Nominal   : {nominal}")
    print(f"Terbilang : {kata}")
    print(f"Kwitansi  : # {kata.title()} #")


def mode_interaktif():
    print("=== Angka Terbilang & Romawi ===")
    print("1. Angka -> terbilang")
    print("2. Nominal rupiah + terbilang kwitansi")
    print("3. Angka -> Romawi")
    print("4. Romawi -> angka")
    print("0. Keluar")
    while True:
        try:
            pilihan = input("\nPilih menu (0-4): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSampai jumpa!")
            return
        if pilihan == "0":
            print("Sampai jumpa!")
            return
        try:
            if pilihan == "1":
                tampil_terbilang(input("Masukkan angka: "))
            elif pilihan == "2":
                tampil_rupiah(input("Masukkan nominal: "))
            elif pilihan == "3":
                n = int(input("Masukkan angka 1-3999: ").strip())
                print(f"{n} = {ke_romawi(n)}")
            elif pilihan == "4":
                teks = input("Masukkan angka Romawi: ").strip()
                print(f"{teks.upper()} = {dari_romawi(teks)}")
            else:
                print("Pilihan tidak dikenal, ketik 0-4.")
        except (EOFError, KeyboardInterrupt):
            print("\nSampai jumpa!")
            return
        except ValueError as e:
            print(f"Galat: {e}")


def main(argv):
    if not argv:
        mode_interaktif()
        return 0
    perintah, sisa = argv[0], argv[1:]
    try:
        if perintah == "terbilang" and len(sisa) == 1:
            tampil_terbilang(sisa[0])
        elif perintah == "rupiah" and len(sisa) == 1:
            tampil_rupiah(sisa[0])
        elif perintah == "romawi" and len(sisa) == 1:
            n = int(sisa[0])
            print(f"{n} = {ke_romawi(n)}")
        elif perintah == "dari-romawi" and len(sisa) == 1:
            print(f"{sisa[0].upper()} = {dari_romawi(sisa[0])}")
        elif perintah in ("-h", "--help", "bantuan"):
            print(__doc__.strip())
        else:
            print(__doc__.strip(), file=sys.stderr)
            return 2
    except ValueError as e:
        print(f"Galat: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
