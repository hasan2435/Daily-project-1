#!/usr/bin/env python3
"""Permainan Tic-Tac-Toe — Day 30 Daily Project 1.

Main tic-tac-toe (tiga berderet) di terminal melawan komputer atau
berdua dengan teman. Papan 3x3, pemain bergiliran menaruh X atau O
di kotak bernomor 1 sampai 9; yang pertama membuat tiga simbolnya
segaris (baris, kolom, atau diagonal) menang.

Mode lawan komputer punya tiga tingkat kesulitan:

    - mudah : komputer memilih kotak secara acak.
    - sedang: komputer mengambil kemenangan bila ada, menggagalkan
      kemenangan pemain bila terancam, lalu mengutamakan tengah
      dan sudut.
    - sulit : komputer memakai minimax sehingga tidak bisa kalah
      (paling buruk seri) bila bermain sebagai pihak mana pun.

Mode dua pemain: dua orang bergantian di satu terminal, X jalan
lebih dulu. Opsi `--benih` mengulang urutan acak yang sama, cocok
untuk menantang teman dengan permainan yang identik.

Python standar saja, tanpa library tambahan.

Cara pakai:
    python3 tictactoe.py
    python3 tictactoe.py main
    python3 tictactoe.py main --lawan manusia
    python3 tictactoe.py main --kesulitan sulit
    python3 tictactoe.py main --sebagai O --mulai komputer
    python3 tictactoe.py main --benih 7
    python3 tictactoe.py demo
    python3 tictactoe.py demo --kesulitan sulit --benih 42
    python3 tictactoe.py statistik
    python3 tictactoe.py riwayat
    python3 tictactoe.py riwayat --jumlah 5
    python3 tictactoe.py reset --ya
    python3 tictactoe.py --daftar

Jalankan tanpa argumen untuk mode interaktif (menu angka).

Data disimpan di berkas `tictactoe.json` pada folder tempat program
dijalankan. Berkas data itu milik pengguna, bukan bagian dari proyek.
"""

import argparse
import json
import os
import random
import sys
import time
from datetime import datetime

BERKAS_DATA = "tictactoe.json"
RIWAYAT_MAKS = 20

# Tiga kotak yang harus segaris untuk menang.
GARIS_MENANG = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # baris
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # kolom
    (0, 4, 8), (2, 4, 6),             # diagonal
)

# Tingkat kesulitan -> label.
KESULITAN = {
    "mudah": "mudah (acak)",
    "sedang": "sedang (tahan & serang)",
    "sulit": "sulit (minimax, tak terkalahkan)",
}

LAWAN = {
    "komputer": "lawan komputer",
    "manusia": "dua pemain",
}


def papan_kosong():
    """Buat papan baru: 9 kotak kosong."""
    return [" "] * 9


def lawan(simbol):
    """Simbol lawan dari X atau O."""
    return "O" if simbol == "X" else "X"


def tampilkan(papan):
    """Tampilkan papan; kotak kosong ditunjukkan nomornya 1-9."""
    sel = [papan[i] if papan[i] != " " else str(i + 1) for i in range(9)]
    garis = "---+---+---"
    print(" " + sel[0] + " | " + sel[1] + " | " + sel[2] + " ")
    print(garis)
    print(" " + sel[3] + " | " + sel[4] + " | " + sel[5] + " ")
    print(garis)
    print(" " + sel[6] + " | " + sel[7] + " | " + sel[8] + " ")


def pemenang(papan):
    """Kembalikan "X" atau "O" bila ada yang menang, "Seri" bila papan
    penuh tanpa pemenang, atau None bila permainan masih berjalan."""
    for a, b, c in GARIS_MENANG:
        if papan[a] != " " and papan[a] == papan[b] == papan[c]:
            return papan[a]
    if " " not in papan:
        return "Seri"
    return None


def kotak_kosong(papan):
    """Daftar indeks kotak yang masih kosong."""
    return [i for i, isi in enumerate(papan) if isi == " "]


def langkah_menang(papan, simbol):
    """Kembalikan indeks kotak yang langsung membuat `simbol` menang,
    atau None bila tidak ada langkah seperti itu."""
    for i in kotak_kosong(papan):
        papan[i] = simbol
        menang = pemenang(papan) == simbol
        papan[i] = " "
        if menang:
            return i
    return None


def langkah_acak(papan, rng):
    """Pilih satu kotak kosong secara acak."""
    return rng.choice(kotak_kosong(papan))


def langkah_sedang(papan, simbol, rng):
    """Heuristik: menang bila bisa, gagalkan kemenangan lawan bila
    terancam, lalu ambil tengah, lalu sudut, lalu acak."""
    menang = langkah_menang(papan, simbol)
    if menang is not None:
        return menang
    cegah = langkah_menang(papan, lawan(simbol))
    if cegah is not None:
        return cegah
    if papan[4] == " ":
        return 4
    sudut = [i for i in (0, 2, 6, 8) if papan[i] == " "]
    if sudut:
        return rng.choice(sudut)
    return langkah_acak(papan, rng)


def minimax(papan, giliran, simbol_maks, kedalaman=0):
    """Nilai papan dari sudut pandang `simbol_maks` dengan minimax.

    Menang cepat lebih baik daripada menang lambat, dan kalah lambat
    lebih baik daripada kalah cepat, jadi skor diberi bobot sisa
    langkah (10 - kedalaman untuk menang, kedalaman - 10 untuk kalah).
    """
    hasil = pemenang(papan)
    if hasil == simbol_maks:
        return 10 - kedalaman
    if hasil == lawan(simbol_maks):
        return kedalaman - 10
    if hasil == "Seri":
        return 0
    if giliran == simbol_maks:
        terbaik = -100
        for i in kotak_kosong(papan):
            papan[i] = giliran
            nilai = minimax(papan, lawan(giliran), simbol_maks, kedalaman + 1)
            papan[i] = " "
            terbaik = max(terbaik, nilai)
        return terbaik
    terbaik = 100
    for i in kotak_kosong(papan):
        papan[i] = giliran
        nilai = minimax(papan, lawan(giliran), simbol_maks, kedalaman + 1)
        papan[i] = " "
        terbaik = min(terbaik, nilai)
    return terbaik


def langkah_sulit(papan, simbol, rng):
    """Pilih langkah minimax terbaik; bila beberapa langkah sama baik,
    utamakan tengah, lalu sudut, lalu sisi, dan pilih acak di antara
    yang setara supaya permainan tidak selalu sama.
    """
    nilai_terbaik = None
    pilihan = []
    for i in kotak_kosong(papan):
        papan[i] = simbol
        nilai = minimax(papan, lawan(simbol), simbol, 1)
        papan[i] = " "
        if nilai_terbaik is None or nilai > nilai_terbaik:
            nilai_terbaik = nilai
            pilihan = [i]
        elif nilai == nilai_terbaik:
            pilihan.append(i)
    prioritas = {4: 0, 0: 1, 2: 1, 6: 1, 8: 1, 1: 2, 3: 2, 5: 2, 7: 2}
    terbaik = min(prioritas[i] for i in pilihan)
    pilihan = [i for i in pilihan if prioritas[i] == terbaik]
    return rng.choice(pilihan)


def pilih_langkah(papan, simbol, kesulitan, rng):
    """Pilih langkah komputer sesuai tingkat kesulitan."""
    if kesulitan == "mudah":
        return langkah_acak(papan, rng)
    if kesulitan == "sedang":
        return langkah_sedang(papan, simbol, rng)
    return langkah_sulit(papan, simbol, rng)


def muat_data():
    """Muat statistik dan riwayat dari berkas data, atau mulai baru."""
    data = {"statistik": {}, "riwayat": []}
    if os.path.exists(BERKAS_DATA):
        try:
            with open(BERKAS_DATA, "r", encoding="utf-8") as berkas:
                isi = json.load(berkas)
            if isinstance(isi, dict):
                data["statistik"] = isi.get("statistik", {}) or {}
                data["riwayat"] = isi.get("riwayat", []) or []
        except (OSError, ValueError):
            pass
    return data


def simpan_data(data):
    """Simpan statistik dan riwayat ke berkas data."""
    try:
        with open(BERKAS_DATA, "w", encoding="utf-8") as berkas:
            json.dump(data, berkas, ensure_ascii=False, indent=2)
    except OSError as galat:
        print("Tidak bisa menyimpan data: " + str(galat))


def kunci_statistik(lawan_main, kesulitan):
    """Kunci statistik: 'komputer-mudah' dst, atau 'manusia'."""
    if lawan_main == "manusia":
        return "manusia"
    return "komputer-" + kesulitan


def catat_hasil(data, kunci, hasil, pemain, langkah):
    """Catat satu permainan selesai ke statistik dan riwayat.

    `hasil` dari sudut pandang pemain manusia: "menang", "kalah",
    atau "Seri". Pada mode dua pemain dan demo, `hasil` berisi
    "X menang", "O menang", atau "Seri".
    """
    stat = data["statistik"].setdefault(
        kunci, {"main": 0, "menang": 0, "kalah": 0, "seri": 0}
    )
    stat["main"] += 1
    if kunci in ("manusia", "demo"):
        # Dua pemain / demo: tidak ada sudut pandang pemain tunggal,
        # jadi "menang" berarti ada pemenang (X atau O).
        if hasil == "Seri":
            stat["seri"] += 1
        else:
            stat["menang"] += 1
    elif hasil == "menang":
        stat["menang"] += 1
    elif hasil == "kalah":
        stat["kalah"] += 1
    else:
        stat["seri"] += 1
    data["riwayat"].append(
        {
            "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "mode": kunci,
            "pemain": pemain,
            "hasil": hasil,
            "langkah": langkah,
        }
    )
    data["riwayat"] = data["riwayat"][-RIWAYAT_MAKS:]
    simpan_data(data)


def tanya(pesan, default=""):
    """Tanya satu baris; jawaban kosong memakai `default`."""
    try:
        jawaban = input(pesan).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return None
    return jawaban if jawaban else default


def tanya_pilihan(pesan, pilihan, default):
    """Tanya sampai jawaban ada di `pilihan` (huruf kecil)."""
    while True:
        jawaban = tanya(pesan, default)
        if jawaban is None:
            return None
        jawaban = jawaban.lower()
        if jawaban in pilihan:
            return jawaban
        print("Pilihan tidak dikenal, coba lagi.")


def tanya_kotak(papan):
    """Minta pemain memilih kotak 1-9; kembalikan indeks, "r" untuk
    mulai lagi, "q" untuk keluar, atau None bila dibatalkan."""
    while True:
        jawaban = tanya("Kotak 1-9 (R baru, Q keluar): ")
        if jawaban is None:
            return None
        jawaban = jawaban.strip().lower()
        if jawaban in ("q", "keluar"):
            return "q"
        if jawaban in ("r", "baru"):
            return "r"
        if not jawaban.isdigit():
            print("Masukkan angka 1-9.")
            continue
        nomor = int(jawaban)
        if nomor < 1 or nomor > 9:
            print("Nomor kotak hanya 1 sampai 9.")
            continue
        if papan[nomor - 1] != " ":
            print("Kotak " + str(nomor) + " sudah terisi, pilih yang lain.")
            continue
        return nomor - 1


def main_permainan(lawan_main="komputer", kesulitan="sedang",
                   sebagai="X", mulai="pemain", benih=None):
    """Satu permainan penuh. Kembalikan True bila selesai dicatat,
    False bila dibatalkan di tengah jalan."""
    rng = random.Random(benih)
    data = muat_data()
    papan = papan_kosong()
    komputer = lawan(sebagai) if lawan_main == "komputer" else None
    giliran = sebagai
    if lawan_main == "komputer" and mulai == "komputer":
        giliran = komputer
    langkah = 0
    print()
    print("=== Tic-Tac-Toe ===")
    if lawan_main == "komputer":
        print("Kamu " + sebagai + ", komputer " + komputer + " "
              + "(" + KESULITAN[kesulitan] + ").")
    else:
        print("Dua pemain: X jalan lebih dulu.")
    print("Ketik nomor kotak 1-9 untuk menaruh simbolmu.")
    while True:
        tampilkan(papan)
        hasil = pemenang(papan)
        if hasil is not None:
            if hasil == "Seri":
                print("Seri! Papan penuh tanpa pemenang.")
                hasil_catatan = "Seri"
            elif lawan_main == "komputer":
                if hasil == sebagai:
                    print("Kamu menang! Selamat.")
                    hasil_catatan = "menang"
                else:
                    print("Komputer menang. Coba lagi!")
                    hasil_catatan = "kalah"
            else:
                print("Pemain " + hasil + " menang! Selamat.")
                hasil_catatan = hasil + " menang"
            kunci = kunci_statistik(lawan_main, kesulitan)
            pemain_label = sebagai if lawan_main == "komputer" else "X/O"
            catat_hasil(data, kunci, hasil_catatan, pemain_label, langkah)
            return True
        if lawan_main == "komputer" and giliran == komputer:
            print("Komputer (" + komputer + ") sedang berpikir...")
            time.sleep(0.6)
            pilihan = pilih_langkah(papan, komputer, kesulitan, rng)
            papan[pilihan] = komputer
            langkah += 1
            print("Komputer menaruh " + komputer + " di kotak "
                  + str(pilihan + 1) + ".")
            giliran = sebagai
            continue
        if lawan_main == "manusia":
            print("Giliran pemain " + giliran + ".")
        else:
            print("Giliranmu (" + sebagai + ").")
        pilihan = tanya_kotak(papan)
        if pilihan is None or pilihan == "q":
            print("Permainan dihentikan, tidak dicatat.")
            return False
        if pilihan == "r":
            papan = papan_kosong()
            langkah = 0
            giliran = sebagai
            if lawan_main == "komputer" and mulai == "komputer":
                giliran = komputer
            print("Papan baru dimulai.")
            continue
        papan[pilihan] = giliran
        langkah += 1
        giliran = lawan(giliran)


def demo(kesulitan="sedang", benih=None, jeda=0.6):
    """Komputer melawan komputer; tampilkan tiap langkahnya."""
    rng = random.Random(benih)
    data = muat_data()
    papan = papan_kosong()
    giliran = "X"
    langkah = 0
    print()
    print("=== Demo: komputer vs komputer (" + KESULITAN[kesulitan] + ") ===")
    while True:
        tampilkan(papan)
        hasil = pemenang(papan)
        if hasil is not None:
            if hasil == "Seri":
                print("Seri! Papan penuh tanpa pemenang.")
                hasil_catatan = "Seri"
            else:
                print("Pemain " + hasil + " menang!")
                hasil_catatan = hasil + " menang"
            catat_hasil(data, "demo", hasil_catatan, "X/O", langkah)
            return True
        pilihan = pilih_langkah(papan, giliran, kesulitan, rng)
        papan[pilihan] = giliran
        langkah += 1
        print("Pemain " + giliran + " menaruh di kotak "
              + str(pilihan + 1) + ".")
        giliran = lawan(giliran)
        time.sleep(jeda)


def tampilkan_statistik():
    """Tampilkan tabel statistik semua mode yang pernah dimainkan."""
    data = muat_data()
    stat = data["statistik"]
    if not stat:
        print("Belum ada permainan yang tercatat.")
        print("Main dulu dengan perintah: python3 tictactoe.py main")
        return
    print()
    print("=== Statistik Tic-Tac-Toe ===")
    kepala = ("Mode", "Main", "Menang", "Kalah", "Seri", "Win rate")
    print("{:<18} {:>4} {:>6} {:>5} {:>4} {:>9}".format(*kepala))
    print("-" * 52)
    total_main = total_menang = total_kalah = total_seri = 0
    for kunci in sorted(stat):
        nilai = stat[kunci]
        main = nilai.get("main", 0)
        menang = nilai.get("menang", 0)
        kalah = nilai.get("kalah", 0)
        seri = nilai.get("seri", 0)
        if kunci == "manusia":
            label = "dua pemain"
            rate = "-"
        elif kunci == "demo":
            label = "demo"
            rate = "-"
        else:
            label = "komputer " + kunci.split("-", 1)[1]
            if main - seri > 0:
                rate = "{:.1f}%".format(100.0 * menang / (main - seri))
            else:
                rate = "-"
        print("{:<18} {:>4} {:>6} {:>5} {:>4} {:>9}".format(
            label, main, menang, kalah, seri, rate))
        total_main += main
        total_menang += menang
        total_kalah += kalah
        total_seri += seri
    print("-" * 52)
    print("Total: {} permainan, {} menang, {} kalah, {} seri.".format(
        total_main, total_menang, total_kalah, total_seri))


def tampilkan_riwayat(jumlah=10):
    """Tampilkan sejumlah permainan terakhir, yang terbaru di bawah."""
    data = muat_data()
    riwayat = data["riwayat"]
    if not riwayat:
        print("Belum ada riwayat permainan.")
        return
    print()
    print("=== Riwayat Tic-Tac-Toe ===")
    for entri in riwayat[-jumlah:]:
        print("{} | {:<16} | pemain {} | {} ({} langkah)".format(
            entri.get("tanggal", "-"),
            entri.get("mode", "-"),
            entri.get("pemain", "-"),
            entri.get("hasil", "-"),
            entri.get("langkah", "-"),
        ))


def tampilkan_daftar():
    """Tampilkan daftar mode, kesulitan, dan perintah."""
    print()
    print("=== Tic-Tac-Toe — Daftar ===")
    print()
    print("Mode permainan:")
    print("  komputer   lawan komputer (default)")
    print("  manusia    dua pemain di satu terminal")
    print()
    print("Tingkat kesulitan komputer:")
    for nama, label in KESULITAN.items():
        print("  {:<7} {}".format(nama, label))
    print()
    print("Nomor kotak (ketik 1-9 saat bermain):")
    print("  1 | 2 | 3")
    print("  --+---+--")
    print("  4 | 5 | 6")
    print("  --+---+--")
    print("  7 | 8 | 9")
    print()
    print("Perintah:")
    print("  main       main satu permainan")
    print("  demo       komputer melawan komputer")
    print("  statistik  lihat statistik permainan")
    print("  riwayat    lihat permainan terakhir")
    print("  reset --ya hapus semua statistik dan riwayat")
    print()
    print("Contoh:")
    print("  python3 tictactoe.py main --kesulitan sulit")
    print("  python3 tictactoe.py main --lawan manusia")
    print("  python3 tictactoe.py demo --kesulitan sulit --benih 42")


def reset_data(pasti=False):
    """Hapus berkas data bila `pasti` True."""
    if not pasti:
        print("Untuk menghapus semua statistik dan riwayat, jalankan:")
        print("  python3 tictactoe.py reset --ya")
        return False
    if os.path.exists(BERKAS_DATA):
        os.remove(BERKAS_DATA)
        print("Statistik dan riwayat sudah dihapus.")
    else:
        print("Tidak ada data yang perlu dihapus.")
    return True


def menu_interaktif():
    """Menu angka bila program dijalankan tanpa argumen."""
    while True:
        print()
        print("=== Tic-Tac-Toe ===")
        print("1. Main lawan komputer")
        print("2. Main dua pemain")
        print("3. Demo komputer vs komputer")
        print("4. Statistik")
        print("5. Riwayat")
        print("6. Daftar mode dan kesulitan")
        print("0. Keluar")
        pilihan = tanya("Pilih (0-6): ")
        if pilihan is None or pilihan == "0":
            print("Sampai jumpa!")
            return
        if pilihan == "1":
            kesulitan = tanya_pilihan(
                "Kesulitan (mudah/sedang/sulit) [sedang]: ",
                ("mudah", "sedang", "sulit"), "sedang")
            if kesulitan is None:
                continue
            sebagai = tanya_pilihan(
                "Kamu main sebagai (X/O) [X]: ", ("x", "o"), "x")
            if sebagai is None:
                continue
            mulai = tanya_pilihan(
                "Siapa jalan dulu (pemain/komputer) [pemain]: ",
                ("pemain", "komputer"), "pemain")
            if mulai is None:
                continue
            main_permainan("komputer", kesulitan, sebagai.upper(), mulai)
        elif pilihan == "2":
            main_permainan("manusia")
        elif pilihan == "3":
            kesulitan = tanya_pilihan(
                "Kesulitan demo (mudah/sedang/sulit) [sedang]: ",
                ("mudah", "sedang", "sulit"), "sedang")
            if kesulitan is None:
                continue
            demo(kesulitan)
        elif pilihan == "4":
            tampilkan_statistik()
        elif pilihan == "5":
            tampilkan_riwayat()
        elif pilihan == "6":
            tampilkan_daftar()
        else:
            print("Pilihan tidak dikenal.")


def buat_parser():
    """Bangun parser argumen baris perintah."""
    parser = argparse.ArgumentParser(
        description="Permainan Tic-Tac-Toe di terminal.")
    parser.add_argument("--daftar", action="store_true",
                        help="tampilkan daftar mode dan kesulitan")
    sub = parser.add_subparsers(dest="perintah")

    p_main = sub.add_parser("main", help="main satu permainan")
    p_main.add_argument("--lawan", choices=("komputer", "manusia"),
                        default="komputer",
                        help="lawan komputer atau dua pemain")
    p_main.add_argument("--kesulitan",
                        choices=("mudah", "sedang", "sulit"),
                        default="sedang",
                        help="tingkat kesulitan komputer")
    p_main.add_argument("--sebagai", choices=("X", "O"), default="X",
                        help="simbolmu saat lawan komputer")
    p_main.add_argument("--mulai", choices=("pemain", "komputer"),
                        default="pemain",
                        help="siapa jalan dulu saat lawan komputer")
    p_main.add_argument("--benih", type=int, default=None,
                        help="benih acak supaya permainan bisa diulang")

    p_demo = sub.add_parser("demo", help="komputer melawan komputer")
    p_demo.add_argument("--kesulitan",
                        choices=("mudah", "sedang", "sulit"),
                        default="sedang",
                        help="tingkat kesulitan kedua komputer")
    p_demo.add_argument("--benih", type=int, default=None,
                        help="benih acak supaya demo bisa diulang")
    p_demo.add_argument("--jeda", type=float, default=0.6,
                        help="jeda antar langkah dalam detik")

    p_riwayat = sub.add_parser("riwayat", help="lihat permainan terakhir")
    p_riwayat.add_argument("--jumlah", type=int, default=10,
                           help="jumlah permainan yang ditampilkan")

    sub.add_parser("statistik", help="lihat statistik permainan")

    p_reset = sub.add_parser("reset", help="hapus statistik dan riwayat")
    p_reset.add_argument("--ya", action="store_true",
                         help="konfirmasi penghapusan")

    return parser


def main(argv=None):
    """Titik masuk program."""
    parser = buat_parser()
    args = parser.parse_args(argv)
    if args.daftar:
        tampilkan_daftar()
        return 0
    if args.perintah == "main":
        main_permainan(args.lawan, args.kesulitan, args.sebagai,
                       args.mulai, args.benih)
    elif args.perintah == "demo":
        demo(args.kesulitan, args.benih, args.jeda)
    elif args.perintah == "statistik":
        tampilkan_statistik()
    elif args.perintah == "riwayat":
        tampilkan_riwayat(args.jumlah)
    elif args.perintah == "reset":
        reset_data(args.ya)
    else:
        menu_interaktif()
    return 0


if __name__ == "__main__":
    sys.exit(main())
