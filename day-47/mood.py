#!/usr/bin/env python3
"""Pencatat Mood & Jurnal Harian di terminal.

Catat suasana hati (skala 1-5), tingkat energi (skala 1-5), dan
catatan singkat setiap hari. Data tersimpan di berkas JSON lokal
(mood.json) di folder yang sama dengan program ini, jadi tidak
perlu internet dan tidak memakai library tambahan.

Contoh:
    python3 mood.py
    python3 mood.py tambah --mood 4 --energi 3 --catatan "Hari yang produktif"
    python3 mood.py tambah --tanggal 2026-12-17 --mood 5
    python3 mood.py daftar --hari 7
    python3 mood.py statistik --hari 30
    python3 mood.py hapus --tanggal 2026-12-17
"""

import argparse
import json
import sys
from datetime import date, timedelta
from pathlib import Path

BERKAS_DATA = Path(__file__).resolve().parent / "mood.json"

LABEL_MOOD = {
    1: "Sangat buruk",
    2: "Buruk",
    3: "Biasa saja",
    4: "Baik",
    5: "Sangat baik",
}

LABEL_ENERGI = {
    1: "Sangat lelah",
    2: "Lelah",
    3: "Sedang",
    4: "Bugar",
    5: "Sangat bugar",
}


def muat_data(berkas=BERKAS_DATA):
    """Baca daftar catatan dari berkas JSON; kosong bila belum ada."""
    if not berkas.exists():
        return []
    try:
        isi = json.loads(berkas.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as galat:
        raise SystemExit(f"Berkas data rusak atau tidak terbaca: {galat}")
    if not isinstance(isi, list):
        raise SystemExit("Berkas data rusak: isinya harus berupa daftar.")
    return isi


def simpan_data(catatan, berkas=BERKAS_DATA):
    catatan = sorted(catatan, key=lambda c: c["tanggal"])
    berkas.write_text(
        json.dumps(catatan, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def parse_tanggal(teks):
    try:
        return date.fromisoformat(teks)
    except ValueError:
        raise SystemExit(f"Tanggal tidak valid: {teks!r}. Pakai format YYYY-MM-DD.")


def validasi_skala(nilai, nama):
    if nilai not in range(1, 6):
        raise SystemExit(f"{nama} harus bilangan bulat 1 sampai 5.")
    return nilai


def tambah_catatan(catatan, tanggal, mood, energi, teks):
    """Tambah catatan baru; catatan pada tanggal yang sama ditimpa."""
    validasi_skala(mood, "Mood")
    if energi is not None:
        validasi_skala(energi, "Energi")
    entri = {
        "tanggal": tanggal.isoformat(),
        "mood": mood,
        "energi": energi,
        "catatan": (teks or "").strip(),
    }
    lama = [c for c in catatan if c["tanggal"] != entri["tanggal"]]
    diganti = len(lama) != len(catatan)
    lama.append(entri)
    return lama, entri, diganti


def saring_hari_terakhir(catatan, jumlah_hari, hari_ini=None):
    hari_ini = hari_ini or date.today()
    batas = hari_ini - timedelta(days=jumlah_hari - 1)
    hasil = [
        c for c in catatan
        if batas <= date.fromisoformat(c["tanggal"]) <= hari_ini
    ]
    return sorted(hasil, key=lambda c: c["tanggal"])


def ringkasan(catatan):
    """Hitung statistik sederhana dari daftar catatan."""
    if not catatan:
        return None
    mood = [c["mood"] for c in catatan]
    energi = [c["energi"] for c in catatan if c.get("energi") is not None]
    terbaik = max(catatan, key=lambda c: (c["mood"], c["tanggal"]))
    terburuk = min(catatan, key=lambda c: (c["mood"], c["tanggal"]))
    # Runtutan hari tercatat berturut-turut sampai catatan terakhir.
    tanggal_urut = sorted({date.fromisoformat(c["tanggal"]) for c in catatan})
    runtutan = 1
    for i in range(len(tanggal_urut) - 1, 0, -1):
        if tanggal_urut[i] - tanggal_urut[i - 1] == timedelta(days=1):
            runtutan += 1
        else:
            break
    return {
        "jumlah": len(catatan),
        "rata_mood": sum(mood) / len(mood),
        "rata_energi": (sum(energi) / len(energi)) if energi else None,
        "terbaik": terbaik,
        "terburuk": terburuk,
        "runtutan": runtutan,
    }


def format_entri(entri):
    baris = (
        f"{entri['tanggal']}  Mood {entri['mood']}/5 ({LABEL_MOOD[entri['mood']]})"
    )
    if entri.get("energi") is not None:
        baris += f"  Energi {entri['energi']}/5 ({LABEL_ENERGI[entri['energi']]})"
    if entri.get("catatan"):
        baris += f"\n    {entri['catatan']}"
    return baris


def perintah_tambah(args):
    catatan = muat_data()
    tanggal = parse_tanggal(args.tanggal) if args.tanggal else date.today()
    catatan, entri, diganti = tambah_catatan(
        catatan, tanggal, args.mood, args.energi, args.catatan
    )
    simpan_data(catatan)
    kata = "diperbarui" if diganti else "tersimpan"
    print(f"Catatan {entri['tanggal']} {kata}:")
    print(format_entri(entri))


def perintah_daftar(args):
    catatan = saring_hari_terakhir(muat_data(), args.hari)
    if not catatan:
        print(f"Belum ada catatan dalam {args.hari} hari terakhir.")
        return
    print(f"Catatan {args.hari} hari terakhir ({len(catatan)} entri):\n")
    for entri in catatan:
        print(format_entri(entri))


def perintah_statistik(args):
    catatan = saring_hari_terakhir(muat_data(), args.hari)
    hasil = ringkasan(catatan)
    if hasil is None:
        print(f"Belum ada catatan dalam {args.hari} hari terakhir.")
        return
    print(f"Statistik {args.hari} hari terakhir")
    print(f"  Jumlah catatan   : {hasil['jumlah']}")
    print(f"  Rata-rata mood   : {hasil['rata_mood']:.2f}/5")
    if hasil["rata_energi"] is not None:
        print(f"  Rata-rata energi : {hasil['rata_energi']:.2f}/5")
    print(f"  Hari terbaik     : {hasil['terbaik']['tanggal']} "
          f"(mood {hasil['terbaik']['mood']}/5)")
    print(f"  Hari terburuk    : {hasil['terburuk']['tanggal']} "
          f"(mood {hasil['terburuk']['mood']}/5)")
    print(f"  Runtutan tercatat: {hasil['runtutan']} hari berturut-turut")


def perintah_hapus(args):
    catatan = muat_data()
    tanggal = parse_tanggal(args.tanggal).isoformat()
    sisa = [c for c in catatan if c["tanggal"] != tanggal]
    if len(sisa) == len(catatan):
        print(f"Tidak ada catatan pada {tanggal}.")
        return
    simpan_data(sisa)
    print(f"Catatan {tanggal} dihapus.")


def minta_skala(pesan, label):
    while True:
        teks = input(pesan).strip()
        if teks.isdigit() and int(teks) in label:
            return int(teks)
        print("Masukkan angka 1 sampai 5.")


def mode_interaktif():
    print("=== Pencatat Mood & Jurnal Harian ===")
    while True:
        print("\n1. Catat mood hari ini")
        print("2. Lihat 7 hari terakhir")
        print("3. Statistik 30 hari terakhir")
        print("4. Keluar")
        pilihan = input("Pilih menu (1-4): ").strip()
        if pilihan == "1":
            mood = minta_skala(
                "Mood hari ini (1=sangat buruk, 5=sangat baik): ", LABEL_MOOD
            )
            energi = minta_skala(
                "Energi hari ini (1=sangat lelah, 5=sangat bugar): ", LABEL_ENERGI
            )
            teks = input("Catatan singkat (boleh kosong): ")
            catatan, entri, diganti = tambah_catatan(
                muat_data(), date.today(), mood, energi, teks
            )
            simpan_data(catatan)
            print("Catatan hari ini " + ("diperbarui." if diganti else "tersimpan."))
            print(format_entri(entri))
        elif pilihan == "2":
            perintah_daftar(argparse.Namespace(hari=7))
        elif pilihan == "3":
            perintah_statistik(argparse.Namespace(hari=30))
        elif pilihan == "4":
            print("Sampai jumpa, jaga kesehatan ya.")
            return
        else:
            print("Pilihan tidak dikenal, masukkan angka 1 sampai 4.")


def buat_parser():
    parser = argparse.ArgumentParser(
        description="Pencatat mood dan jurnal harian di terminal."
    )
    sub = parser.add_subparsers(dest="perintah")

    p_tambah = sub.add_parser("tambah", help="tambah atau perbarui catatan")
    p_tambah.add_argument("--mood", type=int, required=True,
                          help="skala mood 1-5")
    p_tambah.add_argument("--energi", type=int, default=None,
                          help="skala energi 1-5 (opsional)")
    p_tambah.add_argument("--catatan", default="",
                          help="catatan singkat (opsional)")
    p_tambah.add_argument("--tanggal", default=None,
                          help="tanggal YYYY-MM-DD (bawaan: hari ini)")
    p_tambah.set_defaults(fungsi=perintah_tambah)

    p_daftar = sub.add_parser("daftar", help="lihat catatan terakhir")
    p_daftar.add_argument("--hari", type=int, default=7,
                          help="jumlah hari terakhir (bawaan: 7)")
    p_daftar.set_defaults(fungsi=perintah_daftar)

    p_stat = sub.add_parser("statistik", help="ringkasan mood dan energi")
    p_stat.add_argument("--hari", type=int, default=30,
                        help="jumlah hari terakhir (bawaan: 30)")
    p_stat.set_defaults(fungsi=perintah_statistik)

    p_hapus = sub.add_parser("hapus", help="hapus catatan pada satu tanggal")
    p_hapus.add_argument("--tanggal", required=True,
                         help="tanggal YYYY-MM-DD yang dihapus")
    p_hapus.set_defaults(fungsi=perintah_hapus)

    return parser


def main(argv=None):
    parser = buat_parser()
    args = parser.parse_args(argv)
    if getattr(args, "hari", 1) < 1:
        parser.error("--hari harus minimal 1")
    if not hasattr(args, "fungsi"):
        try:
            mode_interaktif()
        except (EOFError, KeyboardInterrupt):
            print("\nSampai jumpa.")
        return 0
    args.fungsi(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
