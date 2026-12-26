#!/usr/bin/env python3
"""Check solid sRGB pairs and character coverage in local font files."""

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

RU = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
SAMPLE = RU + RU.lower() + "0123456789«»№—–"
THRESHOLD = {"text": 4.5, "large": 3.0, "control": 3.0}


def luminance(rgb):
    rgb = rgb.removeprefix("#")
    if not re.fullmatch(r"[a-fA-F0-9]{3}(?:[a-fA-F0-9]{3})?", rgb):
        raise ValueError(f"{rgb!r} must be RGB or RRGGBB without alpha")
    if len(rgb) == 3:
        rgb = "".join(2 * c for c in rgb)

    def linear(channel):
        v = int(channel, 16) / 255
        return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4

    weights = (.2126, .7152, .0722)
    return sum(w * linear(rgb[i:i+2]) for w, i in zip(weights, (0, 2, 4)))


def contrast(foreground, background):
    dark, light = sorted((luminance(foreground), luminance(background)))
    return (light + .05) / (dark + .05)


def check_pair(role, foreground, background):
    if role not in THRESHOLD:
        raise ValueError("use text, large or control")
    ratio = contrast(foreground, background)
    minimum = THRESHOLD[role]
    # Compare before rounding for display.
    passed = ratio >= minimum
    print(f"{'OK' if passed else 'FAIL'} {role} {foreground} / {background}  "
          f"{ratio:.3f}:1  minimum {minimum}:1")
    return passed


def configure_woff2():
    from fontTools.ttLib import woff2

    if woff2.haveBrotli:
        return
    decoder = shutil.which("brotli")
    if not decoder or not Path(decoder).is_absolute():
        raise ImportError("WOFF2 needs brotli or brotlicffi")

    # The fontTools reader only calls decompress(). Keep this fallback local
    # to the CLI process on machines with the Brotli executable.
    class LocalBrotli:
        @staticmethod
        def decompress(data):
            return subprocess.run([decoder, "-d", "-c"], input=data,
                                  stdout=subprocess.PIPE, check=True, timeout=10).stdout

    woff2.brotli = LocalBrotli
    woff2.haveBrotli = True


def missing_chars(table, sample):
    return "".join(dict.fromkeys(c for c in sample if not c.isspace()
                                 and table.get(ord(c)) in (None, ".notdef")))


def check_font(path, sample):
    from fontTools.ttLib import TTFont

    with open(path, "rb") as source:
        if source.read(4) == b"wOF2":
            configure_woff2()
    with TTFont(path, lazy=True) as font:
        missing = missing_chars(font.getBestCmap() or {}, sample)
    if missing:
        print(f"FAIL {path}  Missing characters: {missing}")
    else:
        print(f"OK {path}  Sample covered in cmap")
    return not missing


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pair", nargs=3, action="append", default=[],
                        metavar=("ROLE", "FG", "BG"), help="text, large or control with two hex colours")
    parser.add_argument("--font", action="append", default=[], help="Local TTF, OTF, WOFF or WOFF2")
    parser.add_argument("--text", default=SAMPLE, help="Override the default Russian sample")
    args = parser.parse_args()
    if args.font and not args.text.strip():
        parser.error("Provide at least one visible character")
    if not args.font and not args.pair:
        parser.error("Use --pair or --font")
    result = 0
    tasks = [(check_pair, pair) for pair in args.pair]
    tasks.extend((check_font, (path, args.text)) for path in args.font)
    for check, values in tasks:
        try:
            if not check(*values):
                result = max(result, 1)
        except Exception as exc:
            print(f"SKIP {values[0]}  {exc}", file=sys.stderr)
            result = 2
    return result


if __name__ == "__main__":
    sys.exit(main())
