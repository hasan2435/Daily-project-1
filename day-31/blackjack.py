#!/usr/bin/env python3
"""Permainan Blackjack (21) — Day 31 Daily Project 1.

Main blackjack (kartu 21) di terminal melawan bandar. Tujuannya
mendapatkan total kartu sedekat mungkin dengan 21 tanpa lewat,
dan mengalahkan total kartu bandar.

Aturan yang dipakai:

    - Satu putaran memakai sepatu berisi 1, 2, 4, atau 6 setumpuk
      kartu remi (default 4). Kartu dikocok ulang bila sisa kartu
      di bawah seperempat sepatu.
    - Kartu angka bernilai sesuai angkanya, J/Q/K bernilai 10,
      dan As bernilai 11 atau 1 (dipilih yang paling menguntungkan).
    - Blackjack (As + kartu 10 di dua kartu pertama) dibayar 3:2.
    - Bandar wajib mengambil kartu (hit) sampai total 17 atau
      lebih, termasuk soft 17, lalu berhenti (stand).
    - Pemain boleh hit (ambil kartu), stand (berhenti), atau
      double (gandakan taruhan lalu ambil tepat satu kartu).
    - Bila kartu terbuka bandar adalah As, pemain ditawari
      asuransi (setengah taruhan) yang dibayar 2:1 bila bandar
      punya blackjack.
    - Total di atas 21 berarti bust dan langsung kalah.

Pemain mulai dengan modal 1.000 chip. Saldo, statistik, dan riwayat
disimpan di berkas `blackjack.json` pada folder tempat program
dijalankan; bila saldo habis, modal bisa diisi ulang 1.000 chip.

Python standar saja, tanpa library tambahan.

Cara pakai:
    python3 blackjack.py
    python3 blackjack.py main
    python3 blackjack.py main --taruhan 100 --dek 2
    python3 blackjack.py main --benih 7
    python3 blackjack.py cepat
    python3 blackjack.py cepat --taruhan 200 --benih 42
    python3 blackjack.py demo
    python3 blackjack.py demo --ronde 50 --taruhan 100 --benih 42
    python3 blackjack.py statistik
    python3 blackjack.py riwayat
    python3 blackjack.py riwayat --jumlah 5
    python3 blackjack.py reset --ya
    python3 blackjack.py --daftar

Jalankan tanpa argumen untuk mode interaktif (menu angka).

Data disimpan di berkas `blackjack.json` pada folder tempat program
dijalankan. Berkas data itu milik pengguna, bukan bagian dari proyek.
"""

import argparse
import json
import os
import random
import sys
import time
from datetime import datetime

DATA_FILE = "blackjack.json"
MODAL_AWAL = 1000
TARUHAN_DEFAULT = 100
RIWAYAT_MAKS = 20

RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
SUITS = ["♠", "♥", "♦", "♣"]
NILAI = {"J": 10, "Q": 10, "K": 10, "A": 11}


def buat_sepatu(jumlah_dek):
    """Buat dan kocok sepatu berisi jumlah_dek setumpuk kartu."""
    sepatu = [(rank, suit) for _ in range(jumlah_dek)
              for suit in SUITS for rank in RANKS]
    random.shuffle(sepatu)
    return sepatu


def nilai_tangan(tangan):
    """Kembalikan (total, lunak) untuk sebuah tangan.

    Total adalah nilai terbaik (<= 21 bila mungkin); lunak True bila
    ada As yang masih dihitung 11.
    """
    total = 0
    jumlah_as = 0
    for rank, _suit in tangan:
        if rank == "A":
            jumlah_as += 1
            total += 11
        elif rank in NILAI:
            total += NILAI[rank]
        else:
            total += int(rank)
    while total > 21 and jumlah_as > 0:
        total -= 10
        jumlah_as -= 1
    return total, jumlah_as > 0


def teks_kartu(kartu):
    rank, suit = kartu
    return f"{rank}{suit}"


def teks_tangan(tangan, sembunyikan_pertama=False):
    if sembunyikan_pertama and len(tangan) > 1:
        kartu = ["??"] + [teks_kartu(k) for k in tangan[1:]]
    else:
        kartu = [teks_kartu(k) for k in tangan]
    return " ".join(kartu)


def tampilkan_tangan(label, tangan, sembunyikan_pertama=False):
    total, lunak = nilai_tangan(tangan)
    if sembunyikan_pertama:
        total_terlihat, _ = nilai_tangan(tangan[1:])
        print(f"{label}: {teks_tangan(tangan, True)}  (terlihat {total_terlihat})")
    else:
        lunak_teks = " (lunak)" if lunak and total != 21 else ""
        print(f"{label}: {teks_tangan(tangan)}  = {total}{lunak_teks}")


def saran_strategi(tangan_pemain, kartu_bandar):
    """Saran langkah sederhana berdasarkan strategi dasar.

    Mengembalikan 'H' (hit), 'S' (stand), atau 'D' (double).
    """
    total, lunak = nilai_tangan(tangan_pemain)
    up = kartu_bandar[0][0]
    up_nilai = 11 if up == "A" else (10 if up in ("J", "Q", "K") else int(up))
    if len(tangan_pemain) == 2 and total == 11 and 2 <= up_nilai <= 10:
        return "D"
    if len(tangan_pemain) == 2 and total == 10 and 2 <= up_nilai <= 9:
        return "D"
    if lunak:
        if total >= 19:
            return "S"
        if total == 18:
            return "S" if up_nilai in (2, 7, 8) else "H"
        return "H"
    if total >= 17:
        return "S"
    if 13 <= total <= 16:
        return "S" if 2 <= up_nilai <= 6 else "H"
    if total == 12:
        return "S" if 4 <= up_nilai <= 6 else "H"
    return "H"


NAMA_SARAN = {"H": "Hit (ambil kartu)", "S": "Stand (berhenti)", "D": "Double (gandakan)"}


# ---------------------------------------------------------------- data ---

def muat_data():
    if not os.path.exists(DATA_FILE):
        return data_baru()
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict) or "saldo" not in data:
            return data_baru()
        data.setdefault("statistik", statistik_baru())
        data.setdefault("riwayat", [])
        return data
    except (OSError, ValueError):
        return data_baru()


def data_baru():
    return {"saldo": MODAL_AWAL, "statistik": statistik_baru(), "riwayat": []}


def statistik_baru():
    return {
        "main": 0,
        "menang": 0,
        "kalah": 0,
        "seri": 0,
        "blackjack": 0,
        "bust": 0,
        "total_taruhan": 0,
        "total_chip_menang": 0,
        "saldo_tertinggi": MODAL_AWAL,
    }


def simpan_data(data):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except OSError as e:
        print(f"(Tidak bisa menyimpan data: {e})")


def catat_ronde(data, taruhan, hasil, total_pemain, total_bandar, catatan=""):
    stat = data["statistik"]
    stat["main"] += 1
    stat["total_taruhan"] += taruhan
    if hasil == "menang":
        stat["menang"] += 1
        stat["total_chip_menang"] += taruhan
    elif hasil == "blackjack":
        stat["menang"] += 1
        stat["blackjack"] += 1
        stat["total_chip_menang"] += taruhan * 3 // 2
    elif hasil == "kalah":
        stat["kalah"] += 1
    elif hasil == "bust":
        stat["kalah"] += 1
        stat["bust"] += 1
    elif hasil == "seri":
        stat["seri"] += 1
    stat["saldo_tertinggi"] = max(stat["saldo_tertinggi"], data["saldo"])
    data["riwayat"].insert(0, {
        "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "taruhan": taruhan,
        "hasil": hasil,
        "pemain": total_pemain,
        "bandar": total_bandar,
        "catatan": catatan,
    })
    data["riwayat"] = data["riwayat"][:RIWAYAT_MAKS]
    simpan_data(data)


def format_chip(n):
    return f"{n:,}".replace(",", ".")


def tampilkan_statistik(data):
    stat = data["statistik"]
    print("\n=== Statistik Blackjack ===")
    print(f"Saldo sekarang   : {format_chip(data['saldo'])} chip")
    print(f"Saldo tertinggi  : {format_chip(stat['saldo_tertinggi'])} chip")
    print(f"Ronde dimainkan : {stat['main']}")
    print(f"Menang           : {stat['menang']} (termasuk {stat['blackjack']} blackjack)")
    print(f"Kalah            : {stat['kalah']} (termasuk {stat['bust']} bust)")
    print(f"Seri             : {stat['seri']}")
    if stat["main"]:
        persen = stat["menang"] / stat["main"] * 100
        print(f"Win rate         : {persen:.1f}%")
    print(f"Total taruhan    : {format_chip(stat['total_taruhan'])} chip")
    print(f"Total chip menang: {format_chip(stat['total_chip_menang'])} chip")
    print(f"Selisih chip     : {format_chip(data['saldo'] - MODAL_AWAL)} chip "
          f"dari modal awal {format_chip(MODAL_AWAL)}")


def tampilkan_riwayat(data, jumlah=10):
    riwayat = data["riwayat"][:jumlah]
    print(f"\n=== Riwayat {len(riwayat)} Ronde Terakhir ===")
    if not riwayat:
        print("Belum ada ronde yang dimainkan.")
        return
    print(f"{'Tanggal':<17} {'Taruhan':>8} {'Hasil':<10} {'Pemain':>6} {'Bandar':>6}  Catatan")
    print("-" * 70)
    for r in riwayat:
        print(f"{r['tanggal']:<17} {format_chip(r['taruhan']):>8} {r['hasil']:<10} "
              f"{r['pemain']:>6} {r['bandar']:>6}  {r.get('catatan', '')}")


# -------------------------------------------------------------- permainan ---

class Meja:
    """Satu meja blackjack: sepatu kartu dan ronde yang berjalan."""

    def __init__(self, jumlah_dek=4, benih=None):
        if benih is not None:
            random.seed(benih)
        self.jumlah_dek = jumlah_dek
        self.sepatu = buat_sepatu(jumlah_dek)
        self.batas_kocok = len(self.sepatu) // 4

    def ambil(self):
        if len(self.sepatu) <= self.batas_kocok:
            print("\n(Kartu menipis, sepatu dikocok ulang.)")
            self.sepatu = buat_sepatu(self.jumlah_dek)
        return self.sepatu.pop()


def minta_taruhan(data, taruhan_awal=None):
    saldo = data["saldo"]
    if saldo <= 0:
        print("\nSaldo habis! Modal diisi ulang 1.000 chip.")
        data["saldo"] = MODAL_AWAL
        simpan_data(data)
        saldo = MODAL_AWAL
    if taruhan_awal is not None:
        return min(max(1, taruhan_awal), saldo)
    while True:
        jawaban = input(f"Saldo {format_chip(saldo)} chip. "
                        f"Taruhan (Enter = {TARUHAN_DEFAULT}, Q keluar): ").strip()
        if jawaban.lower() == "q":
            return None
        if jawaban == "":
            taruhan = TARUHAN_DEFAULT
        else:
            try:
                taruhan = int(jawaban)
            except ValueError:
                print("Masukkan angka bulat.")
                continue
        if taruhan < 1:
            print("Taruhan minimal 1 chip.")
        elif taruhan > saldo:
            print(f"Taruhan melebihi saldo ({format_chip(saldo)} chip).")
        else:
            return taruhan


def tanya_asuransi(taruhan, saldo, auto=False):
    """Tawarkan asuransi bila kartu terbuka bandar adalah As.

    Mengembalikan biaya asuransi (0 bila menolak).
    """
    biaya = taruhan // 2
    if biaya < 1 or biaya > saldo:
        return 0
    if auto:
        return 0
    print(f"\nBandar menunjukkan As. Asuransi? Biaya {format_chip(biaya)} chip, "
          "dibayar 2:1 bila bandar blackjack.")
    jawaban = input("Ambil asuransi? (y/n, Enter = tidak): ").strip().lower()
    return biaya if jawaban == "y" else 0


def mainkan_ronde(meja, data, taruhan, interaktif=True, jeda=0.0):
    """Mainkan satu ronde. Mengembalikan hasil ('menang'/'kalah'/'seri'
    /'blackjack'/'bust') atau None bila dibatalkan sebelum kartu dibagi."""
    saldo_awal = data["saldo"]
    data["saldo"] -= taruhan
    pemain = [meja.ambil(), meja.ambil()]
    bandar = [meja.ambil(), meja.ambil()]

    print("\n--- Ronde baru ---")
    tampilkan_tangan("Bandar", bandar, sembunyikan_pertama=True)
    tampilkan_tangan("Kamu  ", pemain)

    total_pemain, _ = nilai_tangan(pemain)
    total_bandar, _ = nilai_tangan(bandar)
    blackjack_pemain = total_pemain == 21
    blackjack_bandar = total_bandar == 21

    asuransi = 0
    if bandar[0][0] == "A":
        asuransi = tanya_asuransi(taruhan, data["saldo"], auto=not interaktif)
        if asuransi:
            data["saldo"] -= asuransi
            print(f"Asuransi {format_chip(asuransi)} chip dipasang.")

    if blackjack_pemain or blackjack_bandar:
        tampilkan_tangan("Bandar", bandar)
        if blackjack_pemain and blackjack_bandar:
            print("Keduanya blackjack — seri! Taruhan kembali.")
            data["saldo"] += taruhan
            catat_ronde(data, taruhan, "seri", 21, 21, "blackjack vs blackjack")
            return "seri"
        if blackjack_pemain:
            bayar = taruhan + taruhan * 3 // 2
            print(f"BLACKJACK! Kamu menang {format_chip(taruhan * 3 // 2)} chip (3:2).")
            data["saldo"] += bayar
            catat_ronde(data, taruhan, "blackjack", 21, total_bandar)
            return "blackjack"
        print("Bandar blackjack. Kamu kalah.")
        if asuransi:
            data["saldo"] += asuransi * 3
            print(f"Asuransi menang: kembali {format_chip(asuransi * 3)} chip.")
        catat_ronde(data, taruhan, "kalah", total_pemain, 21, "bandar blackjack")
        return "kalah"

    # Giliran pemain.
    ganda = False
    while True:
        total_pemain, _ = nilai_tangan(pemain)
        if total_pemain > 21:
            print(f"\nBust! Total {total_pemain} melewati 21. Kamu kalah.")
            if asuransi:
                print("(Asuransi hangus — bandar tidak blackjack.)")
            catat_ronde(data, taruhan, "bust", total_pemain, total_bandar, "bust")
            return "bust"
        if total_pemain == 21:
            print("\nTotal 21, giliran selesai.")
            break
        if interaktif:
            saran = saran_strategi(pemain, bandar)
            print(f"Saran: {NAMA_SARAN[saran]}")
            pilihan = "H/S"
            if len(pemain) == 2 and data["saldo"] >= taruhan:
                pilihan = "H/S/D"
            aksi = input(f"Hit, Stand{', Double' if len(pemain) == 2 and data['saldo'] >= taruhan else ''} "
                         f"({pilihan}, Q keluar): ").strip().upper()
            if aksi == "Q":
                print("Ronde dibatalkan, taruhan kembali.")
                data["saldo"] += taruhan + asuransi
                simpan_data(data)
                return None
            if aksi not in ("H", "S", "D"):
                print("Pilihan tidak dikenal. Ketik H, S, atau D.")
                continue
            if aksi == "D" and (len(pemain) != 2 or data["saldo"] < taruhan):
                print("Double hanya bisa di dua kartu pertama dan bila saldo cukup.")
                continue
        else:
            aksi = saran_strategi(pemain, bandar)
            if aksi == "D" and (len(pemain) != 2 or data["saldo"] < taruhan):
                aksi = "H"
            if jeda:
                time.sleep(jeda)
        if aksi == "S":
            break
        if aksi == "D":
            data["saldo"] -= taruhan
            taruhan *= 2
            ganda = True
            kartu = meja.ambil()
            pemain.append(kartu)
            print(f"Double! Kartu tambahan: {teks_kartu(kartu)}")
            tampilkan_tangan("Kamu  ", pemain)
            total_pemain, _ = nilai_tangan(pemain)
            if total_pemain > 21:
                print(f"Bust! Total {total_pemain} melewati 21. Kamu kalah.")
                catat_ronde(data, taruhan, "bust", total_pemain, total_bandar, "bust setelah double")
                return "bust"
            break
        kartu = meja.ambil()
        pemain.append(kartu)
        print(f"Kartu: {teks_kartu(kartu)}")
        tampilkan_tangan("Kamu  ", pemain)

    # Giliran bandar.
    print("\nGiliran bandar:")
    tampilkan_tangan("Bandar", bandar)
    total_bandar, _ = nilai_tangan(bandar)
    while total_bandar < 17:
        kartu = meja.ambil()
        bandar.append(kartu)
        print(f"Bandar ambil: {teks_kartu(kartu)}")
        tampilkan_tangan("Bandar", bandar)
        total_bandar, _ = nilai_tangan(bandar)
        if jeda:
            time.sleep(jeda)

    total_pemain, _ = nilai_tangan(pemain)
    catatan = "double" if ganda else ""
    if total_bandar > 21:
        print(f"Bandar bust ({total_bandar})! Kamu menang {format_chip(taruhan)} chip.")
        data["saldo"] += taruhan * 2
        catat_ronde(data, taruhan, "menang", total_pemain, total_bandar,
                    "bandar bust" + (", double" if ganda else ""))
        return "menang"
    if total_pemain > total_bandar:
        print(f"{total_pemain} lawan {total_bandar} — kamu menang "
              f"{format_chip(taruhan)} chip!")
        data["saldo"] += taruhan * 2
        catat_ronde(data, taruhan, "menang", total_pemain, total_bandar, catatan)
        return "menang"
    if total_pemain < total_bandar:
        print(f"{total_pemain} lawan {total_bandar} — bandar menang. Kamu kalah.")
        catat_ronde(data, taruhan, "kalah", total_pemain, total_bandar, catatan)
        return "kalah"
    print(f"Seri {total_pemain} lawan {total_bandar}. Taruhan kembali.")
    data["saldo"] += taruhan
    catat_ronde(data, taruhan, "seri", total_pemain, total_bandar, catatan)
    return "seri"


def perintah_main(args):
    data = muat_data()
    meja = Meja(args.dek, args.benih)
    print("=== Blackjack (21) ===")
    print(f"Sepatu: {args.dek} setumpuk kartu. Bandar stand di 17 (termasuk soft 17).")
    print(f"Blackjack dibayar 3:2. Saldo awal: {format_chip(data['saldo'])} chip.")
    try:
        while True:
            taruhan = minta_taruhan(data, args.taruhan if args.satu else None)
            if taruhan is None:
                break
            mainkan_ronde(meja, data, taruhan)
            print(f"Saldo sekarang: {format_chip(data['saldo'])} chip.")
            if data["saldo"] <= 0:
                print("Saldo habis! Modal diisi ulang 1.000 chip.")
                data["saldo"] = MODAL_AWAL
                simpan_data(data)
            if args.satu:
                break
            lagi = input("Main lagi? (Enter = ya, n = tidak): ").strip().lower()
            if lagi == "n":
                break
    except KeyboardInterrupt:
        print("\nPermainan dihentikan.")
    tampilkan_statistik(data)


def perintah_cepat(args):
    data = muat_data()
    meja = Meja(args.dek, args.benih)
    print("=== Blackjack — Ronde Cepat ===")
    taruhan = min(max(1, args.taruhan), data["saldo"]) if data["saldo"] > 0 else MODAL_AWAL
    if data["saldo"] <= 0:
        data["saldo"] = MODAL_AWAL
    print(f"Taruhan {format_chip(taruhan)} chip, keputusan memakai strategi dasar.")
    hasil = mainkan_ronde(meja, data, taruhan, interaktif=False)
    print(f"Hasil: {hasil}. Saldo sekarang: {format_chip(data['saldo'])} chip.")


def perintah_demo(args):
    data = muat_data()
    meja = Meja(args.dek, args.benih)
    print(f"=== Demo Blackjack — {args.ronde} ronde otomatis ===")
    print(f"Taruhan {format_chip(args.taruhan)} chip per ronde, strategi dasar.")
    saldo_mulai = data["saldo"]
    hitung = {"menang": 0, "kalah": 0, "seri": 0, "blackjack": 0, "bust": 0}
    for i in range(args.ronde):
        if data["saldo"] < args.taruhan:
            print(f"\nSaldo tidak cukup untuk ronde {i + 1}, demo berhenti.")
            break
        hasil = mainkan_ronde(meja, data, args.taruhan, interaktif=False,
                              jeda=args.jeda)
        if hasil:
            hitung[hasil] += 1
        if (i + 1) % 10 == 0:
            print(f"... {i + 1} ronde, saldo {format_chip(data['saldo'])} chip")
    print(f"\nDemo selesai: {hitung['menang']} menang "
          f"({hitung['blackjack']} blackjack), {hitung['kalah']} kalah "
          f"({hitung['bust']} bust), {hitung['seri']} seri.")
    print(f"Saldo {format_chip(saldo_mulai)} -> {format_chip(data['saldo'])} chip "
          f"({format_chip(data['saldo'] - saldo_mulai)} chip).")


def perintah_reset(args):
    if not args.ya:
        jawab = input("Hapus saldo, statistik, dan riwayat? Ketik YA untuk lanjut: ")
        if jawab.strip() != "YA":
            print("Dibatalkan.")
            return
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)
    print("Saldo kembali ke 1.000 chip; statistik dan riwayat dihapus.")


def tampilkan_daftar():
    print("""
=== Blackjack (21) — Daftar ===

Tujuan: total kartu sedekat mungkin dengan 21 tanpa lewat, dan
mengalahkan total kartu bandar.

Perintah:
  main      Main melawan bandar (interaktif).
            Opsi: --taruhan N (default tanya tiap ronde),
                  --dek 1/2/4/6 (default 4), --benih N, --satu
                  (satu ronde lalu berhenti).
  cepat     Satu ronde cepat, keputusan memakai strategi dasar.
            Opsi: --taruhan N (default 100), --dek N, --benih N.
  demo      Komputer main sendiri sejumlah ronde.
            Opsi: --ronde N (default 20), --taruhan N (default 100),
                  --dek N, --benih N, --jeda detik.
  statistik Lihat saldo, statistik, dan win rate.
  riwayat   Lihat 10 ronde terakhir (opsi --jumlah N).
  reset     Hapus saldo, statistik, dan riwayat (opsi --ya).
  --daftar  Tampilkan daftar ini.

Di dalam ronde, ketik:
  H  Hit (ambil satu kartu)
  S  Stand (berhenti, giliran pindah ke bandar)
  D  Double (gandakan taruhan, ambil tepat satu kartu)
  Q  Keluar (taruhan ronde ini kembali)

Nilai kartu: angka sesuai angkanya, J/Q/K = 10, As = 11 atau 1.
Blackjack (As + kartu 10 di dua kartu pertama) dibayar 3:2.
Bandar wajib hit sampai 17 (termasuk soft 17).
Bila kartu terbuka bandar adalah As, kamu bisa ambil asuransi
(setengah taruhan, dibayar 2:1 bila bandar blackjack).
Saran langkah yang muncul di layar memakai strategi dasar.
""")


def menu_interaktif():
    data = muat_data()
    print("=== Blackjack (21) ===")
    print(f"Saldo: {format_chip(data['saldo'])} chip. Bandar stand di 17.")
    while True:
        print("""
1. Main melawan bandar
2. Ronde cepat (strategi dasar)
3. Demo komputer main sendiri
4. Statistik
5. Riwayat
6. Daftar perintah & aturan
7. Reset saldo & statistik
0. Keluar
""")
        try:
            pilihan = input("Pilih (0-7): ").strip()
        except KeyboardInterrupt:
            print("\nSampai jumpa!")
            return
        if pilihan == "0":
            print("Sampai jumpa!")
            return
        if pilihan == "1":
            args = argparse.Namespace(dek=4, benih=None, taruhan=None, satu=False)
            perintah_main(args)
        elif pilihan == "2":
            args = argparse.Namespace(dek=4, benih=None, taruhan=TARUHAN_DEFAULT)
            perintah_cepat(args)
        elif pilihan == "3":
            args = argparse.Namespace(dek=4, benih=None, ronde=20,
                                      taruhan=TARUHAN_DEFAULT, jeda=0.0)
            perintah_demo(args)
        elif pilihan == "4":
            tampilkan_statistik(muat_data())
        elif pilihan == "5":
            tampilkan_riwayat(muat_data())
        elif pilihan == "6":
            tampilkan_daftar()
        elif pilihan == "7":
            args = argparse.Namespace(ya=False)
            perintah_reset(args)
        else:
            print("Pilihan tidak dikenal.")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Permainan Blackjack (21) di terminal.")
    parser.add_argument("--daftar", action="store_true",
                        help="tampilkan daftar perintah dan aturan")
    sub = parser.add_subparsers(dest="perintah")

    p_main = sub.add_parser("main", help="main melawan bandar")
    p_main.add_argument("--taruhan", type=int, default=None)
    p_main.add_argument("--dek", type=int, default=4, choices=[1, 2, 4, 6])
    p_main.add_argument("--benih", type=int, default=None)
    p_main.add_argument("--satu", action="store_true",
                        help="satu ronde lalu berhenti")

    p_cepat = sub.add_parser("cepat", help="satu ronde cepat (strategi dasar)")
    p_cepat.add_argument("--taruhan", type=int, default=TARUHAN_DEFAULT)
    p_cepat.add_argument("--dek", type=int, default=4, choices=[1, 2, 4, 6])
    p_cepat.add_argument("--benih", type=int, default=None)

    p_demo = sub.add_parser("demo", help="komputer main sendiri")
    p_demo.add_argument("--ronde", type=int, default=20)
    p_demo.add_argument("--taruhan", type=int, default=TARUHAN_DEFAULT)
    p_demo.add_argument("--dek", type=int, default=4, choices=[1, 2, 4, 6])
    p_demo.add_argument("--benih", type=int, default=None)
    p_demo.add_argument("--jeda", type=float, default=0.0)

    p_stat = sub.add_parser("statistik", help="lihat statistik")
    p_stat.add_argument("--jumlah", type=int, default=10)

    p_riw = sub.add_parser("riwayat", help="lihat riwayat ronde")
    p_riw.add_argument("--jumlah", type=int, default=10)

    p_reset = sub.add_parser("reset", help="hapus saldo, statistik, riwayat")
    p_reset.add_argument("--ya", action="store_true")

    args = parser.parse_args(argv)
    if args.daftar:
        tampilkan_daftar()
    elif args.perintah == "main":
        perintah_main(args)
    elif args.perintah == "cepat":
        perintah_cepat(args)
    elif args.perintah == "demo":
        perintah_demo(args)
    elif args.perintah == "statistik":
        tampilkan_statistik(muat_data())
    elif args.perintah == "riwayat":
        tampilkan_riwayat(muat_data(), args.jumlah)
    elif args.perintah == "reset":
        perintah_reset(args)
    else:
        menu_interaktif()
    return 0


if __name__ == "__main__":
    sys.exit(main())
