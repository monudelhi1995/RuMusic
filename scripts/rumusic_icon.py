#!/usr/bin/env python3
"""Generates every RuMusic app icon from one glyph so Android, iOS and desktop match.

The glyph is a pair of beamed music notes on a violet-to-pink gradient.
Run from anywhere: python scripts/rumusic_icon.py   (needs Pillow only)
Re-run after merging upstream if it overwrote any of the files below.
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
GRAD = ((0x7C, 0x3A, 0xED), (0xEC, 0x48, 0x99))  # top-left violet -> bottom-right pink

# Glyph on a 100-unit grid: note heads are ellipses (cx, cy, rx, ry, rotation in degrees).
SHAPES = [
    ("ellipse", (33, 71, 10, 7.5, -22)),
    ("ellipse", (67, 63, 10, 7.5, -22)),
    ("rect", (37.4, 30, 42.4, 71)),                                     # left stem, ends inside its head
    ("rect", (71.4, 22, 76.4, 63)),                                     # right stem
    ("poly", [(37.4, 30), (76.4, 22), (76.4, 32), (37.4, 40)]),         # beam
]


def _ellipse_half_extents(rx, ry, rot):
    a = math.radians(rot)
    return math.hypot(rx * math.cos(a), ry * math.sin(a)), math.hypot(rx * math.sin(a), ry * math.cos(a))


def _bounds():
    xs, ys = [], []
    for kind, d in SHAPES:
        if kind == "rect":
            xs += [d[0], d[2]]; ys += [d[1], d[3]]
        elif kind == "poly":
            xs += [x for x, _ in d]; ys += [y for _, y in d]
        elif kind == "ellipse":
            hx, hy = _ellipse_half_extents(*d[2:])
            xs += [d[0] - hx, d[0] + hx]; ys += [d[1] - hy, d[1] + hy]
    return min(xs), min(ys), max(xs), max(ys)


BOX = _bounds()


def _fit(size, frac):
    """Scale and offset that centre the glyph with its larger side = frac * size."""
    scale = size * frac / max(BOX[2] - BOX[0], BOX[3] - BOX[1])
    return scale, (size - (BOX[2] - BOX[0]) * scale) / 2 - BOX[0] * scale, (size - (BOX[3] - BOX[1]) * scale) / 2 - BOX[1] * scale


def _f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def _ellipse_end(cx, cy, rx, rot, sign):
    a = math.radians(rot)
    return cx + sign * rx * math.cos(a), cy + sign * rx * math.sin(a)


def path_data(scale, ox, oy):
    """One SVG/VectorDrawable path-data string per shape (separate paths, so overlaps stay filled)."""
    def p(x, y):
        return f"{_f(ox + x * scale)},{_f(oy + y * scale)}"
    out = []
    for kind, d in SHAPES:
        if kind == "rect":
            x0, y0, x1, y1 = d
            out.append(f"M{p(x0, y0)}L{p(x1, y0)}L{p(x1, y1)}L{p(x0, y1)}Z")
        elif kind == "poly":
            out.append("M" + "L".join(p(*pt) for pt in d) + "Z")
        elif kind == "ellipse":
            cx, cy, rx, ry, rot = d
            a, b = _ellipse_end(cx, cy, rx, rot, 1), _ellipse_end(cx, cy, rx, rot, -1)
            arc = f"A{_f(rx * scale)},{_f(ry * scale)} {_f(rot)} 1 1 "
            out.append(f"M{p(*a)}{arc}{p(*b)}{arc}{p(*a)}Z")
    return out


def glyph_mask(size, glyph_frac):
    """Anti-aliased L mask of the glyph, centred, larger side = glyph_frac * size."""
    big = size * 4
    scale, ox, oy = _fit(big, glyph_frac)
    m = Image.new("L", (big, big), 0)
    dr = ImageDraw.Draw(m)
    t = lambda x, y: (ox + x * scale, oy + y * scale)
    for kind, d in SHAPES:
        if kind == "rect":
            dr.rectangle([t(d[0], d[1]), t(d[2], d[3])], fill=255)
        elif kind == "poly":
            dr.polygon([t(*pt) for pt in d], fill=255)
        elif kind == "ellipse":
            cx, cy, rx, ry, rot = d
            a = math.radians(rot)
            pts = []
            for i in range(360):
                u = 2 * math.pi * i / 360
                x, y = rx * math.cos(u), ry * math.sin(u)
                pts.append(t(cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
            dr.polygon(pts, fill=255)
    return m.resize((size, size), Image.LANCZOS)


def gradient(size):
    g = Image.new("RGB", (size, size))
    px = g.load()
    for y in range(size):
        for x in range(size):
            k = (x + y) / (2 * (size - 1))
            px[x, y] = tuple(round(a + (b - a) * k) for a, b in zip(*GRAD))
    return g


def full_icon(size, shape):
    """Gradient tile + white glyph. shape: 'square' (iOS masks it), 'circle' (desktop)."""
    bg = gradient(size).convert("RGBA")
    bg.paste((255, 255, 255, 255), (0, 0), glyph_mask(size, 0.56))
    if shape == "circle":
        m = Image.new("L", (size * 4, size * 4), 0)
        ImageDraw.Draw(m).ellipse([0, 0, size * 4 - 1, size * 4 - 1], fill=255)
        bg.putalpha(m.resize((size, size), Image.LANCZOS))
    return bg


def glyph_png(size, color):
    im = Image.new("RGBA", (size, size), color + (0,))
    im.putalpha(glyph_mask(size, 0.73))
    return im


def vector(viewport, body):
    return (f'<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
            f'    android:width="{viewport}dp"\n    android:height="{viewport}dp"\n'
            f'    android:viewportWidth="{viewport}"\n    android:viewportHeight="{viewport}">\n{body}</vector>\n')


def glyph_path_xml(viewport, frac, color):
    scale, ox, oy = _fit(viewport, frac)
    return "".join(f'    <path\n        android:fillColor="{color}"\n        android:pathData="{d}" />\n'
                   for d in path_data(scale, ox, oy)), (scale, ox, oy)


def main():
    res = ROOT / "androidApp/src/main/res/drawable"
    shared = ROOT / "shared/src/commonMain/composeResources/drawable"
    desk = ROOT / "desktopApp/src/desktopMain/resources"
    ios = ROOT / "iosApp/Assets.xcassets/AppIcon.appiconset/AppIcon.png"

    # Android adaptive icon: 108dp canvas, launchers show the middle 72dp, so the glyph stays inside the 66dp safe zone.
    fg, _ = glyph_path_xml(108, 0.40, "#FFFFFFFF")
    (res / "ic_launcher_foreground.xml").write_text(vector(108, fg), encoding="utf-8")
    mono, _ = glyph_path_xml(108, 0.40, "#FF000000")
    (res / "ic_launcher_monochrome.xml").write_text(vector(108, mono), encoding="utf-8")
    c0, c1 = ("#FF%02X%02X%02X" % c for c in GRAD)
    (res / "app_icon_original_background.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
        '    xmlns:aapt="http://schemas.android.com/aapt"\n    android:width="108dp"\n    android:height="108dp"\n'
        '    android:viewportWidth="108"\n    android:viewportHeight="108">\n'
        '    <path android:pathData="M0,0h108v108h-108z">\n        <aapt:attr name="android:fillColor">\n'
        '            <gradient android:type="linear" android:startX="0" android:startY="0" android:endX="108" android:endY="108">\n'
        f'                <item android:offset="0" android:color="{c0}" />\n'
        f'                <item android:offset="1" android:color="{c1}" />\n'
        '            </gradient>\n        </aapt:attr>\n    </path>\n</vector>\n', encoding="utf-8")

    # In-app logo (About, onboarding, desktop window icon): white glyph, tinted at runtime.
    logo, (s, ox, oy) = glyph_path_xml(1000, 0.73, "#FFFFFFFF")
    (shared / "logo_foreground.xml").write_text(vector(1000, logo), encoding="utf-8")
    glyph_png(512, (255, 255, 255)).save(shared / "logo.png")

    # Desktop.
    (desk / "logo.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" width="1000" height="1000">\n'
        + "".join(f'    <path fill="#FFFFFF" d="{d}"/>\n' for d in path_data(s, ox, oy))
        + '</svg>\n', encoding="utf-8")
    glyph_png(512, (255, 255, 255)).save(desk / "logo.png")
    glyph_png(512, (0x1C, 0x1C, 0x1E)).save(desk / "logo_dark.png")
    full_icon(256, "circle").save(desk / "logo.ico", sizes=[(n, n) for n in (16, 32, 48, 64, 128, 256)])
    full_icon(1024, "circle").save(desk / "logo.icns")

    # iOS: opaque full-bleed square; iOS applies its own rounded mask.
    full_icon(1024, "square").convert("RGB").save(ios)
    print("RuMusic icons written.")


if __name__ == "__main__":
    main()
