#!/usr/bin/env python3
"""Kalkulator Saham Sederhana — Day 41.

Program terminal untuk menghitung hal-hal dasar saat jual-beli saham
di Bursa Efek Indonesia, memakai pustaka standar Python saja.

Yang bisa dihitung:
- harga rata-rata dari beberapa kali pembelian (average),
- untung atau rugi sebuah transaksi, sudah termasuk fee broker,
- harga jual yang dibutuhkan untuk mencapai target untung persen,
- jumlah lot yang bisa dibeli dari modal yang tersedia,
- modal yang dibutuhkan untuk membeli sejumlah lot,
- fee broker untuk satu transaksi beli atau jual.

Aturan dasar yang dipakai:
- 1 lot = 100 lembar saham.
- Fee beli default 0,15% dan fee jual default 0,25% dari nilai
  transaksi. Fee bisa diubah dengan opsi --fee-beli dan --fee-jual
  (dalam persen). Ada juga PPN atas fee broker sebesar 11%.

Program ini hanya alat hitung, bukan saran investasi. Harga saham
bisa naik dan turun; selalu periksa lagi sebelum bertransaksi.
"""

import argparse
import sys

LEMBAR_PER_LOT = 100
FEE_BELI_DEFAULT = 0.15
FEE_JUAL_DEFAULT = 0.25
PPN_FEE = 0.11


def format_rp(nilai):
    """Format angka menjadi rupiah, misal 1234567 -> Rp1.234.567."""
    nilai = round(nilai)
    teks = f"{abs(nilai):,}".replace(",", ".")
    if nilai < 0:
        return f"-Rp{teks}"
    return f"Rp{teks}"


def format_persen(nilai):
    """Format angka menjadi persen dengan 2 angka di belakang koma."""
    return f"{nilai:.2f}%"


def hitung_fee(nilai_transaksi, persen_fee):
    """Fee broker beserta PPN atas fee-nya."""
    fee = nilai_transaksi * persen_fee / 100
    ppn = fee * PPN_FEE
    return fee + ppn


def nilai_beli(lot, harga, persen_fee):
    """Total uang yang keluar saat membeli sejumlah lot."""
    nilai = lot * LEMBAR_PER_LOT * harga
    return nilai + hitung_fee(nilai, persen_fee)


def nilai_jual(lot, harga, persen_fee):
    """Total uang yang masuk saat menjual sejumlah lot."""
    nilai = lot * LEMBAR_PER_LOT * harga
    return nilai - hitung_fee(nilai, persen_fee)


def hitung_rata(pembelian):
    """Harga rata-rata dari daftar pembelian (lot, harga).

    Mengembalikan (rata_rata, total_lot, total_lembar, total_nilai).
    """
    total_lembar = 0
    total_nilai = 0.0
    for lot, harga in pembelian:
        total_lembar += lot * LEMBAR_PER_LOT
        total_nilai += lot * LEMBAR_PER_LOT * harga
    rata = total_nilai / total_lembar if total_lembar else 0.0
    return rata, total_lembar // LEMBAR_PER_LOT, total_lembar, total_nilai


def parse_pembelian(teks_list):
    """Ubah argumen seperti '10@1000' menjadi daftar (lot, harga)."""
    hasil = []
    for teks in teks_list:
        if "@" not in teks:
            raise ValueError(
                f"Format pembelian salah: '{teks}'. "
                "Pakai format LOT@HARGA, contoh 10@1000."
            )
        lot_teks, harga_teks = teks.split("@", 1)
        try:
            lot = int(lot_teks)
            harga = float(harga_teks)
        except ValueError:
            raise ValueError(
                f"Format pembelian salah: '{teks}'. "
                "Lot harus bilangan bulat dan harga harus angka."
            )
        if lot <= 0 or harga <= 0:
            raise ValueError(
                f"Pembelian '{teks}' tidak valid: lot dan harga harus positif."
            )
        hasil.append((lot, harga))
    return hasil


def perintah_rata(args):
    pembelian = parse_pembelian(args.pembelian)
    rata, total_lot, total_lembar, total_nilai = hitung_rata(pembelian)
    print()
    print("=== Harga Rata-rata ===")
    print(f"{'Lot':>6} {'Harga':>14} {'Nilai':>16}")
    for lot, harga in pembelian:
        print(f"{lot:>6} {format_rp(harga):>14} "
              f"{format_rp(lot * LEMBAR_PER_LOT * harga):>16}")
    print("-" * 40)
    print(f"Total lot    : {total_lot} lot ({total_lembar} lembar)")
    print(f"Total nilai  : {format_rp(total_nilai)}")
    print(f"Harga rata-rata: {format_rp(rata)} per lembar")
    if args.harga_saat_ini is not None:
        sekarang = args.harga_saat_ini
        persen = (sekarang - rata) / rata * 100 if rata else 0
        print()
        print(f"Harga saat ini: {format_rp(sekarang)} "
              f"({format_persen(persen)} dari harga rata-rata)")
        if persen > 0:
            print("Posisi sedang untung (belum termasuk fee).")
        elif persen < 0:
            print("Posisi sedang rugi (belum termasuk fee).")
        else:
            print("Posisi sedang impas (belum termasuk fee).")


def perintah_untung(args):
    lot = args.lot
    modal = nilai_beli(lot, args.beli, args.fee_beli)
    hasil = nilai_jual(lot, args.jual, args.fee_jual)
    laba = hasil - modal
    persen = laba / modal * 100 if modal else 0
    print()
    print("=== Untung / Rugi ===")
    print(f"Harga beli   : {format_rp(args.beli)} x {lot} lot")
    print(f"Harga jual   : {format_rp(args.jual)} x {lot} lot")
    print(f"Fee beli     : {args.fee_beli}% (sudah termasuk PPN fee)")
    print(f"Fee jual     : {args.fee_jual}% (sudah termasuk PPN fee)")
    print(f"Modal keluar : {format_rp(modal)}")
    print(f"Uang masuk   : {format_rp(hasil)}")
    print(f"Laba / rugi  : {format_rp(laba)} ({format_persen(persen)})")
    if laba > 0:
        print("Hasil: UNTUNG.")
    elif laba < 0:
        print("Hasil: RUGI.")
    else:
        print("Hasil: IMPAS.")
    if args.jual == args.beli:
        print("Catatan: harga jual sama dengan harga beli, tapi fee "
              "membuat hasil akhirnya rugi.")


def perintah_target(args):
    harga_beli = args.beli
    lot = args.lot
    target_persen = args.persen
    modal = nilai_beli(lot, harga_beli, args.fee_beli)
    # Cari harga jual supaya laba bersih = target persen dari modal.
    # nilai_jual = lot*100*harga - fee_jual*(lot*100*harga)
    #            = lot*100*harga * (1 - fee_jual*(1+PPN)/100)
    # laba = nilai_jual - modal = target_persen/100 * modal
    # -> nilai_jual = modal * (1 + target/100)
    # -> harga = nilai_jual / (lot*100*(1 - fee_jual*(1+PPN)/100))
    faktor = 1 - args.fee_jual * (1 + PPN_FEE) / 100
    nilai_jual_target = modal * (1 + target_persen / 100)
    harga_jual = nilai_jual_target / (lot * LEMBAR_PER_LOT * faktor)
    # Harga impas (laba nol) untuk perbandingan.
    harga_impas = modal / (lot * LEMBAR_PER_LOT * faktor)
    print()
    print("=== Target Harga Jual ===")
    print(f"Harga beli   : {format_rp(harga_beli)} x {lot} lot")
    print(f"Modal keluar : {format_rp(modal)} "
          f"(termasuk fee beli {args.fee_beli}%)")
    print(f"Target untung: {format_persen(target_persen)} "
          f"= {format_rp(modal * target_persen / 100)}")
    print(f"Harga impas  : {format_rp(harga_impas)} per lembar")
    print(f"Harga jual target: {format_rp(harga_jual)} per lembar")
    print(f"Naik {format_persen((harga_jual - harga_beli) / harga_beli * 100)} "
          "dari harga beli.")


def perintah_lot(args):
    harga = args.harga
    # Biaya satu lot sudah termasuk fee beli beserta PPN fee-nya.
    biaya_per_lot = (LEMBAR_PER_LOT * harga
                     * (1 + args.fee_beli * (1 + PPN_FEE) / 100))
    lot = int(args.modal // biaya_per_lot)
    if lot <= 0:
        print()
        print("Modal tidak cukup untuk membeli 1 lot sekalipun.")
        print(f"1 lot ({LEMBAR_PER_LOT} lembar) seharga "
              f"{format_rp(LEMBAR_PER_LOT * harga)} "
              f"(belum termasuk fee beli {args.fee_beli}%).")
        return
    butuh = nilai_beli(lot, harga, args.fee_beli)
    sisa = args.modal - butuh
    print()
    print("=== Lot dari Modal ===")
    print(f"Modal tersedia : {format_rp(args.modal)}")
    print(f"Harga saham    : {format_rp(harga)} per lembar")
    print(f"Lot maksimal   : {lot} lot ({lot * LEMBAR_PER_LOT} lembar)")
    print(f"Modal terpakai : {format_rp(butuh)} "
          f"(termasuk fee beli {args.fee_beli}%)")
    print(f"Sisa modal     : {format_rp(sisa)}")
    if sisa >= biaya_per_lot:
        print("Catatan: sisa modal masih cukup untuk 1 lot lagi, "
              "periksa lagi perhitungannya.")


def perintah_modal(args):
    butuh = nilai_beli(args.lot, args.harga, args.fee_beli)
    nilai = args.lot * LEMBAR_PER_LOT * args.harga
    print()
    print("=== Modal yang Dibutuhkan ===")
    print(f"Membeli        : {args.lot} lot "
          f"({args.lot * LEMBAR_PER_LOT} lembar)")
    print(f"Harga saham    : {format_rp(args.harga)} per lembar")
    print(f"Nilai saham    : {format_rp(nilai)}")
    print(f"Fee beli       : {format_rp(hitung_fee(nilai, args.fee_beli))} "
          f"({args.fee_beli}%, sudah termasuk PPN fee)")
    print(f"Total modal    : {format_rp(butuh)}")


def perintah_fee(args):
    nilai = args.nilai
    persen = args.fee_jual if args.jual else args.fee_beli
    jenis = "jual" if args.jual else "beli"
    fee = hitung_fee(nilai, persen)
    print()
    print("=== Fee Broker ===")
    print(f"Nilai transaksi: {format_rp(nilai)}")
    print(f"Jenis          : {jenis} (fee {persen}%)")
    print(f"Fee + PPN fee  : {format_rp(fee)}")
    if args.jual:
        print(f"Uang diterima  : {format_rp(nilai - fee)}")
    else:
        print(f"Total dibayar  : {format_rp(nilai + fee)}")


def perintah_cepat(args):
    """Ringkasan cepat: beli, jual, lot -> rata-rata, untung, dan target."""
    lot = args.lot
    modal = nilai_beli(lot, args.beli, args.fee_beli)
    hasil = nilai_jual(lot, args.jual, args.fee_jual)
    laba = hasil - modal
    persen = laba / modal * 100 if modal else 0
    print()
    print("=== Ringkasan Cepat ===")
    print(f"Beli {lot} lot @ {format_rp(args.beli)}, "
          f"jual @ {format_rp(args.jual)}")
    print(f"Modal keluar : {format_rp(modal)}")
    print(f"Uang masuk   : {format_rp(hasil)}")
    print(f"Laba / rugi  : {format_rp(laba)} ({format_persen(persen)})")
    for target in (5, 10, 20):
        faktor = 1 - args.fee_jual * (1 + PPN_FEE) / 100
        harga_target = (modal * (1 + target / 100)
                        / (lot * LEMBAR_PER_LOT * faktor))
        print(f"Jual di {format_rp(harga_target)} untuk untung {target}%.")


def tampilkan_daftar():
    print()
    print("Perintah yang tersedia:")
    print("  rata LOT@HARGA [LOT@HARGA ...]")
    print("      Hitung harga rata-rata beberapa kali pembelian.")
    print("  untung --beli HARGA --jual HARGA --lot LOT")
    print("      Hitung untung/rugi satu transaksi, termasuk fee.")
    print("  target HARGA_BELI PERSEN [--lot LOT]")
    print("      Harga jual yang dibutuhkan untuk target untung persen.")
    print("  lot MODAL HARGA")
    print("      Jumlah lot maksimal dari modal yang tersedia.")
    print("  modal LOT HARGA")
    print("      Modal yang dibutuhkan untuk membeli sejumlah lot.")
    print("  fee NILAI [--jual]")
    print("      Fee broker satu transaksi (default jenis beli).")
    print("  cepat --beli HARGA --jual HARGA --lot LOT")
    print("      Ringkasan cepat: untung/rugi plus target 5%, 10%, 20%.")
    print()
    print("Opsi fee (untuk untung, target, lot, modal, cepat):")
    print("  --fee-beli PERSEN   (default 0,15)")
    print("  --fee-jual PERSEN   (default 0,25)")


def menu_interaktif():
    while True:
        print()
        print("=== Kalkulator Saham Sederhana ===")
        print("1. Harga rata-rata beberapa pembelian")
        print("2. Untung / rugi satu transaksi")
        print("3. Target harga jual")
        print("4. Lot maksimal dari modal")
        print("5. Modal untuk sejumlah lot")
        print("6. Fee broker satu transaksi")
        print("7. Ringkasan cepat")
        print("0. Keluar")
        pilihan = input("Pilih menu (0-7): ").strip()
        if pilihan == "0":
            print("Sampai jumpa!")
            return
        if pilihan == "1":
            print("Masukkan pembelian dengan format LOT@HARGA, "
                  "pisahkan dengan spasi.")
            print("Contoh: 10@1000 5@1200 5@900")
            teks = input("Pembelian: ").strip()
            if not teks:
                print("Tidak ada pembelian yang dimasukkan.")
                continue
            try:
                perintah_rata(argparse.Namespace(
                    pembelian=teks.split(),
                    harga_saat_ini=None))
            except ValueError as err:
                print(f"Kesalahan: {err}")
        elif pilihan == "2":
            try:
                beli = float(input("Harga beli per lembar: "))
                jual = float(input("Harga jual per lembar: "))
                lot = int(input("Jumlah lot: "))
            except ValueError:
                print("Masukkan angka yang valid.")
                continue
            perintah_untung(argparse.Namespace(
                beli=beli, jual=jual, lot=lot,
                fee_beli=FEE_BELI_DEFAULT, fee_jual=FEE_JUAL_DEFAULT))
        elif pilihan == "3":
            try:
                beli = float(input("Harga beli per lembar: "))
                persen = float(input("Target untung (%): "))
                lot = int(input("Jumlah lot (default 1): ") or "1")
            except ValueError:
                print("Masukkan angka yang valid.")
                continue
            perintah_target(argparse.Namespace(
                beli=beli, persen=persen, lot=lot,
                fee_beli=FEE_BELI_DEFAULT, fee_jual=FEE_JUAL_DEFAULT))
        elif pilihan == "4":
            try:
                modal = float(input("Modal tersedia (Rp): "))
                harga = float(input("Harga saham per lembar: "))
            except ValueError:
                print("Masukkan angka yang valid.")
                continue
            perintah_lot(argparse.Namespace(
                modal=modal, harga=harga, fee_beli=FEE_BELI_DEFAULT))
        elif pilihan == "5":
            try:
                lot = int(input("Jumlah lot: "))
                harga = float(input("Harga saham per lembar: "))
            except ValueError:
                print("Masukkan angka yang valid.")
                continue
            perintah_modal(argparse.Namespace(
                lot=lot, harga=harga, fee_beli=FEE_BELI_DEFAULT))
        elif pilihan == "6":
            try:
                nilai = float(input("Nilai transaksi (Rp): "))
            except ValueError:
                print("Masukkan angka yang valid.")
                continue
            jenis = input("Jenis (beli/jual, default beli): ").strip().lower()
            perintah_fee(argparse.Namespace(
                nilai=nilai, jual=(jenis == "jual"),
                fee_beli=FEE_BELI_DEFAULT, fee_jual=FEE_JUAL_DEFAULT))
        elif pilihan == "7":
            try:
                beli = float(input("Harga beli per lembar: "))
                jual = float(input("Harga jual per lembar: "))
                lot = int(input("Jumlah lot: "))
            except ValueError:
                print("Masukkan angka yang valid.")
                continue
            perintah_cepat(argparse.Namespace(
                beli=beli, jual=jual, lot=lot,
                fee_beli=FEE_BELI_DEFAULT, fee_jual=FEE_JUAL_DEFAULT))
        else:
            print("Pilihan tidak dikenal, coba lagi.")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Kalkulator Saham Sederhana: harga rata-rata, "
                    "untung/rugi, target jual, lot, modal, dan fee broker.")
    sub = parser.add_subparsers(dest="perintah")

    p_rata = sub.add_parser("rata", help="Hitung harga rata-rata pembelian.")
    p_rata.add_argument("pembelian", nargs="+",
                        help="Pembelian LOT@HARGA, contoh 10@1000 5@1200")
    p_rata.add_argument("--harga-saat-ini", type=float, default=None,
                        help="Bandingkan dengan harga saat ini.")
    p_rata.set_defaults(fungsi=perintah_rata)

    p_untung = sub.add_parser("untung", help="Hitung untung/rugi transaksi.")
    p_untung.add_argument("--beli", type=float, required=True)
    p_untung.add_argument("--jual", type=float, required=True)
    p_untung.add_argument("--lot", type=int, required=True)
    p_untung.add_argument("--fee-beli", type=float, default=FEE_BELI_DEFAULT)
    p_untung.add_argument("--fee-jual", type=float, default=FEE_JUAL_DEFAULT)
    p_untung.set_defaults(fungsi=perintah_untung)

    p_target = sub.add_parser("target", help="Harga jual untuk target untung.")
    p_target.add_argument("beli", type=float, help="Harga beli per lembar.")
    p_target.add_argument("persen", type=float, help="Target untung (%).")
    p_target.add_argument("--lot", type=int, default=1)
    p_target.add_argument("--fee-beli", type=float, default=FEE_BELI_DEFAULT)
    p_target.add_argument("--fee-jual", type=float, default=FEE_JUAL_DEFAULT)
    p_target.set_defaults(fungsi=perintah_target)

    p_lot = sub.add_parser("lot", help="Lot maksimal dari modal.")
    p_lot.add_argument("modal", type=float, help="Modal tersedia (Rp).")
    p_lot.add_argument("harga", type=float, help="Harga per lembar.")
    p_lot.add_argument("--fee-beli", type=float, default=FEE_BELI_DEFAULT)
    p_lot.set_defaults(fungsi=perintah_lot)

    p_modal = sub.add_parser("modal", help="Modal untuk sejumlah lot.")
    p_modal.add_argument("lot", type=int, help="Jumlah lot.")
    p_modal.add_argument("harga", type=float, help="Harga per lembar.")
    p_modal.add_argument("--fee-beli", type=float, default=FEE_BELI_DEFAULT)
    p_modal.set_defaults(fungsi=perintah_modal)

    p_fee = sub.add_parser("fee", help="Fee broker satu transaksi.")
    p_fee.add_argument("nilai", type=float, help="Nilai transaksi (Rp).")
    p_fee.add_argument("--jual", action="store_true",
                       help="Hitung fee jual (default fee beli).")
    p_fee.add_argument("--fee-beli", type=float, default=FEE_BELI_DEFAULT)
    p_fee.add_argument("--fee-jual", type=float, default=FEE_JUAL_DEFAULT)
    p_fee.set_defaults(fungsi=perintah_fee)

    p_cepat = sub.add_parser("cepat", help="Ringkasan cepat transaksi.")
    p_cepat.add_argument("--beli", type=float, required=True)
    p_cepat.add_argument("--jual", type=float, required=True)
    p_cepat.add_argument("--lot", type=int, required=True)
    p_cepat.add_argument("--fee-beli", type=float, default=FEE_BELI_DEFAULT)
    p_cepat.add_argument("--fee-jual", type=float, default=FEE_JUAL_DEFAULT)
    p_cepat.set_defaults(fungsi=perintah_cepat)

    parser.add_argument("--daftar", action="store_true",
                        help="Tampilkan daftar perintah.")
    args = parser.parse_args(argv)

    if args.daftar:
        tampilkan_daftar()
        return 0
    if not getattr(args, "fungsi", None):
        if len(sys.argv) == 1:
            menu_interaktif()
            return 0
        parser.print_help()
        return 0
    try:
        args.fungsi(args)
    except ValueError as err:
        print(f"Kesalahan: {err}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
