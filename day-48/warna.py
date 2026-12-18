#!/usr/bin/env python3
"""Konverter Warna HEX / RGB / HSL / HSV.

Proyek harian ke-48. Python standar saja, tanpa library tambahan.

Fitur:
- Ubah warna antara HEX, RGB, HSL, dan HSV.
- Campur dua warna dengan perbandingan tertentu.
- Buat gradasi (gradient) antara dua warna.
- Buat palet harmoni: komplementer, analog, triadik, dan monokromatik.
- Hitung rasio kontras dua warna (pedoman WCAG) untuk teks di atas latar.
- Mode interaktif bila dijalankan tanpa argumen.

Contoh:
    python3 warna.py ubah "#1e90ff"
    python3 warna.py ubah "rgb(30, 144, 255)"
    python3 warna.py campur "#ff0000" "#0000ff" --rasio 0.5
    python3 warna.py gradasi "#000000" "#ffffff" --langkah 5
    python3 warna.py palet "#1e90ff" --jenis triadik
    python3 warna.py kontras "#ffffff" "#1e90ff"
"""

import argparse
import colorsys
import re
import sys


def parse_warna(teks):
    """Ubah teks warna menjadi tuple RGB (0-255).

    Format yang diterima:
    - HEX: #rgb, #rrggbb, rgb, rrggbb
    - rgb(r, g, b)
    - hsl(h, s%, l%)
    - hsv(h, s%, v%)
    """
    t = teks.strip().lower()

    m = re.fullmatch(r"rgb\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)", t)
    if m:
        rgb = tuple(int(x) for x in m.groups())
        if any(v > 255 for v in rgb):
            raise ValueError("Nilai RGB harus antara 0 sampai 255.")
        return rgb

    m = re.fullmatch(r"hsl\(\s*([\d.]+)\s*,\s*([\d.]+)%\s*,\s*([\d.]+)%\s*\)", t)
    if m:
        h, s, l = (float(x) for x in m.groups())
        r, g, b = colorsys.hls_to_rgb((h % 360) / 360, l / 100, s / 100)
        return tuple(round(v * 255) for v in (r, g, b))

    m = re.fullmatch(r"hsv\(\s*([\d.]+)\s*,\s*([\d.]+)%\s*,\s*([\d.]+)%\s*\)", t)
    if m:
        h, s, v = (float(x) for x in m.groups())
        r, g, b = colorsys.hsv_to_rgb((h % 360) / 360, s / 100, v / 100)
        return tuple(round(x * 255) for x in (r, g, b))

    hex_teks = t[1:] if t.startswith("#") else t
    if re.fullmatch(r"[0-9a-f]{3}", hex_teks):
        hex_teks = "".join(c * 2 for c in hex_teks)
    if re.fullmatch(r"[0-9a-f]{6}", hex_teks):
        return tuple(int(hex_teks[i:i + 2], 16) for i in (0, 2, 4))

    raise ValueError(
        "Format warna tidak dikenal: %r. Contoh: #1e90ff, "
        "rgb(30, 144, 255), hsl(210, 100%%, 56%%)." % teks
    )


def ke_hex(rgb):
    return "#%02x%02x%02x" % rgb


def ke_hsl(rgb):
    r, g, b = (v / 255 for v in rgb)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return round(h * 360) % 360, round(s * 100), round(l * 100)


def ke_hsv(rgb):
    r, g, b = (v / 255 for v in rgb)
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    return round(h * 360) % 360, round(s * 100), round(v * 100)


def format_semua(rgb):
    h, s, l = ke_hsl(rgb)
    hv, sv, vv = ke_hsv(rgb)
    return "\n".join([
        "HEX : %s" % ke_hex(rgb),
        "RGB : rgb(%d, %d, %d)" % rgb,
        "HSL : hsl(%d, %d%%, %d%%)" % (h, s, l),
        "HSV : hsv(%d, %d%%, %d%%)" % (hv, sv, vv),
    ])


def campur(rgb1, rgb2, rasio):
    """Campur dua warna. rasio 0 = warna pertama, 1 = warna kedua."""
    if not 0 <= rasio <= 1:
        raise ValueError("Rasio harus antara 0 sampai 1.")
    return tuple(round(a + (b - a) * rasio) for a, b in zip(rgb1, rgb2))


def gradasi(rgb1, rgb2, langkah):
    if langkah < 2:
        raise ValueError("Jumlah langkah gradasi minimal 2.")
    return [campur(rgb1, rgb2, i / (langkah - 1)) for i in range(langkah)]


def geser_hue(rgb, derajat):
    r, g, b = (v / 255 for v in rgb)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    h = (h + derajat / 360) % 1.0
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return tuple(round(v * 255) for v in (r, g, b))


def palet(rgb, jenis):
    if jenis == "komplementer":
        return [rgb, geser_hue(rgb, 180)]
    if jenis == "analog":
        return [geser_hue(rgb, -30), rgb, geser_hue(rgb, 30)]
    if jenis == "triadik":
        return [rgb, geser_hue(rgb, 120), geser_hue(rgb, 240)]
    if jenis == "monokromatik":
        r, g, b = (v / 255 for v in rgb)
        h, l, s = colorsys.rgb_to_hls(r, g, b)
        hasil = []
        for terang in (0.2, 0.35, 0.5, 0.65, 0.8):
            rr, gg, bb = colorsys.hls_to_rgb(h, terang, s)
            hasil.append(tuple(round(v * 255) for v in (rr, gg, bb)))
        return hasil
    raise ValueError("Jenis palet tidak dikenal: %s" % jenis)


def luminansi(rgb):
    """Luminansi relatif menurut WCAG."""
    def saluran(v):
        v = v / 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (saluran(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def rasio_kontras(rgb1, rgb2):
    l1, l2 = luminansi(rgb1), luminansi(rgb2)
    terang, gelap = max(l1, l2), min(l1, l2)
    return (terang + 0.05) / (gelap + 0.05)


def perintah_ubah(args):
    print(format_semua(parse_warna(args.warna)))


def perintah_campur(args):
    hasil = campur(parse_warna(args.warna1), parse_warna(args.warna2), args.rasio)
    print("Hasil campuran (rasio %.2f):" % args.rasio)
    print(format_semua(hasil))


def perintah_gradasi(args):
    warna = gradasi(parse_warna(args.warna1), parse_warna(args.warna2), args.langkah)
    for i, rgb in enumerate(warna, 1):
        print("%2d. %s  rgb(%d, %d, %d)" % ((i,) + (ke_hex(rgb),) + rgb))


def perintah_palet(args):
    for i, rgb in enumerate(palet(parse_warna(args.warna), args.jenis), 1):
        print("%d. %s  rgb(%d, %d, %d)" % ((i,) + (ke_hex(rgb),) + rgb))


def perintah_kontras(args):
    rgb1, rgb2 = parse_warna(args.warna1), parse_warna(args.warna2)
    rasio = rasio_kontras(rgb1, rgb2)
    print("Kontras %s vs %s: %.2f : 1" % (ke_hex(rgb1), ke_hex(rgb2), rasio))
    print("Teks normal (AA, minimal 4.5) : %s" % ("LULUS" if rasio >= 4.5 else "tidak lulus"))
    print("Teks besar  (AA, minimal 3.0) : %s" % ("LULUS" if rasio >= 3.0 else "tidak lulus"))
    print("Teks normal (AAA, minimal 7.0): %s" % ("LULUS" if rasio >= 7.0 else "tidak lulus"))


def tanya(teks):
    return input(teks).strip()


def mode_interaktif():
    print("=== Konverter Warna ===")
    print("1. Ubah format warna")
    print("2. Campur dua warna")
    print("3. Gradasi dua warna")
    print("4. Palet harmoni")
    print("5. Rasio kontras (WCAG)")
    print("0. Keluar")
    while True:
        pilihan = tanya("\nPilih menu (0-5): ")
        try:
            if pilihan == "0":
                print("Sampai jumpa!")
                return
            elif pilihan == "1":
                print(format_semua(parse_warna(tanya("Warna (mis. #1e90ff): "))))
            elif pilihan == "2":
                a = parse_warna(tanya("Warna pertama: "))
                b = parse_warna(tanya("Warna kedua: "))
                rasio = float(tanya("Rasio campuran 0-1 (0.5 = tengah): ") or 0.5)
                print(format_semua(campur(a, b, rasio)))
            elif pilihan == "3":
                a = parse_warna(tanya("Warna awal: "))
                b = parse_warna(tanya("Warna akhir: "))
                langkah = int(tanya("Jumlah langkah (mis. 5): ") or 5)
                for i, rgb in enumerate(gradasi(a, b, langkah), 1):
                    print("%2d. %s" % (i, ke_hex(rgb)))
            elif pilihan == "4":
                rgb = parse_warna(tanya("Warna dasar: "))
                jenis = tanya("Jenis (komplementer/analog/triadik/monokromatik): ") or "analog"
                for i, warna in enumerate(palet(rgb, jenis), 1):
                    print("%d. %s" % (i, ke_hex(warna)))
            elif pilihan == "5":
                a = parse_warna(tanya("Warna teks: "))
                b = parse_warna(tanya("Warna latar: "))
                rasio = rasio_kontras(a, b)
                print("Rasio kontras: %.2f : 1 (%s untuk teks normal AA)"
                      % (rasio, "LULUS" if rasio >= 4.5 else "tidak lulus"))
            else:
                print("Pilihan tidak dikenal, coba lagi.")
        except (ValueError, EOFError) as e:
            if isinstance(e, EOFError):
                print("\nSampai jumpa!")
                return
            print("Error:", e)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Konverter Warna HEX/RGB/HSL/HSV")
    sub = parser.add_subparsers(dest="perintah")

    p = sub.add_parser("ubah", help="Ubah warna ke semua format")
    p.add_argument("warna")
    p.set_defaults(fungsi=perintah_ubah)

    p = sub.add_parser("campur", help="Campur dua warna")
    p.add_argument("warna1")
    p.add_argument("warna2")
    p.add_argument("--rasio", type=float, default=0.5)
    p.set_defaults(fungsi=perintah_campur)

    p = sub.add_parser("gradasi", help="Buat gradasi antara dua warna")
    p.add_argument("warna1")
    p.add_argument("warna2")
    p.add_argument("--langkah", type=int, default=5)
    p.set_defaults(fungsi=perintah_gradasi)

    p = sub.add_parser("palet", help="Buat palet harmoni dari satu warna")
    p.add_argument("warna")
    p.add_argument("--jenis", default="analog",
                   choices=["komplementer", "analog", "triadik", "monokromatik"])
    p.set_defaults(fungsi=perintah_palet)

    p = sub.add_parser("kontras", help="Hitung rasio kontras WCAG dua warna")
    p.add_argument("warna1")
    p.add_argument("warna2")
    p.set_defaults(fungsi=perintah_kontras)

    args = parser.parse_args(argv)
    if not hasattr(args, "fungsi"):
        mode_interaktif()
        return 0
    try:
        args.fungsi(args)
    except ValueError as e:
        print("Error:", e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
