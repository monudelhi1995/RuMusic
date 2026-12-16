#!/usr/bin/env python3
"""Generates every RuMusic app icon from one glyph so Android, iOS and desktop match.

The glyph is a pair of beamed music notes on a violet-to-pink gradient.
Run from anywhere: python scripts/rumusic_icon.py   (needs Pillow only)
Re-run after merging upstream if it overwrote any of the files below.
"""
import math
import re
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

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


def vector(viewport, body, dp=None):
    dp = dp or viewport
    ns = '\n    xmlns:aapt="http://schemas.android.com/aapt"' if "aapt:" in body else ""
    return (f'<vector xmlns:android="http://schemas.android.com/apk/res/android"{ns}\n'
            f'    android:width="{dp}dp"\n    android:height="{dp}dp"\n'
            f'    android:viewportWidth="{viewport}"\n    android:viewportHeight="{viewport}">\n{body}</vector>\n')


def glyph_path_xml(viewport, frac, color):
    scale, ox, oy = _fit(viewport, frac)
    return "".join(f'    <path\n        android:fillColor="{color}"\n        android:pathData="{d}" />\n'
                   for d in path_data(scale, ox, oy)), (scale, ox, oy)


# Alternate icon themes: (background, glyph fill, fill direction). Colours were sampled once from the old
# Metrolist art, so re-runs don't depend on it. Background: hex (solid), "webp" (keeps the theme's
# drawable-nodpi/app_icon_<name>_background.webp), ("linear", stops) top-left -> bottom-right, or
# ("radial", stops) centre -> edge. Stops: hex list (evenly spaced) or (offset, hex) pairs.
# Direction: "TL" = top-left -> bottom-right, "TR" = top-right -> bottom-left.
PRIDE = ["E40303", "FF8C00", "FFED00", "00A33A", "2F6BFF", "8A2BE2"]
VARIANTS = {
    "arctic_haze":    ("webp", ["385972", "537690"], "TR"),
    "aurum_dark":     ("09090A", [(0, "F6E0A0"), (0.45, "DCAE4C"), (1, "B27F26")], "TL"),
    "aurum_light":    (("linear", [(0, "F2D58A"), (0.5, "D3A443"), (1, "A8761F")]), ["0B0A08"], "TL"),
    "gradient":       ("000000", ["5693FE", "7B9CFE", "A0A6FF"], "TR"),
    "gradient_light": ("FFFFFF", ["508EFB", "7798FB", "9CA3FB"], "TR"),
    "haze_dark":      ("webp", ["FFFFFF"], "TL"),
    "lavender_leap":  ("webp", ["704FBE", "54379E"], "TR"),
    "leap_dark":      ("webp", ["FFFFFF"], "TL"),
    "metromallow":    ("webp", ["FFFBF5", "E3D5C4", "BFA88E"], "TL"),  # darkened from sampled FBF6EF..D5C4B2 for contrast
    "pride_special":  ("webp", ["FFFFFF"], "TL"),
    "pride_spectrum": (("radial", ["1C1233", "07060F"]), PRIDE, "TR"),
    "static":         ("webp", ["FFFFFF"], "TL"),
    "train_black":    ("000000", ["FFFFFF"], "TL"),
    "train_white":    ("FFFFFF", ["000000"], "TL"),
    "zenith_black":   ("FFFFFF", ["000000"], "TL"),
    "zenith_white":   ("000000", ["FFFFFF"], "TL"),
}
VECTOR_FG = {"aurum_dark", "aurum_light", "zenith_black", "zenith_white"}   # the rest have drawable-nodpi webp art
FULL = {"gradient", "gradient_light", "train_black", "train_white"}        # also have a baked *_full.webp preview


def _rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _stops(stops):
    if isinstance(stops[0], tuple):
        return stops
    return [(i / max(1, len(stops) - 1), c) for i, c in enumerate(stops)]


def _ramp(t, stops):
    """Colour an L image of positions 0..255 with the gradient stops."""
    st = [(o, _rgb(c)) for o, c in _stops(stops)]
    lut = []
    for i in range(256):
        k = i / 255
        lo = max((s for s in st if s[0] <= k), key=lambda s: s[0], default=st[0])
        hi = min((s for s in st if s[0] >= k), key=lambda s: s[0], default=st[-1])
        f = 0 if hi[0] == lo[0] else (k - lo[0]) / (hi[0] - lo[0])
        lut.append(tuple(round(a + (b - a) * f) for a, b in zip(lo[1], hi[1])))
    return Image.merge("RGB", [t.point([c[ch] for c in lut]) for ch in range(3)])


def _diag(w, h, direction):
    """Positions along a diagonal of a w x h box (0 at the start corner, 255 at the opposite one)."""
    gy = Image.linear_gradient("L")
    gx = gy.transpose(Image.Transpose.TRANSPOSE)
    if direction == "TR":
        gx = gx.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return ImageChops.add(gx, gy, scale=2).resize((max(1, w), max(1, h)), Image.BILINEAR)


def _glyph_box(size, frac):
    scale, ox, oy = _fit(size, frac)
    return ox + BOX[0] * scale, oy + BOX[1] * scale, ox + BOX[2] * scale, oy + BOX[3] * scale


def glyph_art(size, frac, fill, direction, shadow):
    """Transparent size x size image: the glyph filled with the theme's colour/gradient, optional soft shadow."""
    mask = glyph_mask(size, frac)
    x0, y0, x1, y1 = (round(v) for v in _glyph_box(size, frac))
    t = Image.new("L", (size, size), 0)
    t.paste(_diag(x1 - x0, y1 - y0, direction), (x0, y0))
    im = _ramp(t, fill).convert("RGBA")
    im.putalpha(mask)
    if not shadow:
        return im
    sh = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    sh.putalpha(ImageChops.offset(mask.point(lambda v: v * 2 // 5), 0, round(size * 0.012))
                .filter(ImageFilter.GaussianBlur(size * 0.015)))
    return Image.alpha_composite(sh, im)


def _background(name, spec, size):
    if spec == "webp":
        return Image.open(ROOT / f"androidApp/src/main/res/drawable-nodpi/app_icon_{name}_background.webp") \
            .convert("RGB").resize((size, size), Image.LANCZOS)
    if isinstance(spec, str):
        return Image.new("RGB", (size, size), _rgb(spec))
    kind, stops = spec
    if kind == "linear":
        return _ramp(_diag(size, size, "TL"), stops)
    r = round(size * 0.8)  # Android gradientRadius 800 on a 1000 viewport
    return _ramp(Image.radial_gradient("L").resize((2 * r, 2 * r), Image.BILINEAR)
                 .crop((r - size // 2, r - size // 2, r - size // 2 + size, r - size // 2 + size)), stops)


def _vector_fg(frac, fill, direction):
    """1000-viewport, 108dp VectorDrawable: one <path> per glyph shape (overlaps stay filled)."""
    stops = _stops(fill)
    if len(stops) == 1:
        return vector(1000, glyph_path_xml(1000, frac, "#FF" + stops[0][1])[0], 108)
    x0, y0, x1, y1 = (_f(v) for v in _glyph_box(1000, frac))
    sx, ex = (x1, x0) if direction == "TR" else (x0, x1)
    items = "".join(f'                    <item android:color="#FF{c}" android:offset="{_f(o)}" />\n' for o, c in stops)
    body = "".join(
        f'    <path android:pathData="{d}">\n        <aapt:attr name="android:fillColor">\n'
        f'            <gradient\n                android:type="linear"\n'
        f'                android:startX="{sx}"\n                android:startY="{y0}"\n'
        f'                android:endX="{ex}"\n                android:endY="{y1}">\n{items}'
        f'            </gradient>\n        </aapt:attr>\n    </path>\n'
        for d in path_data(*_fit(1000, frac)))
    return vector(1000, body, 108)


def tv_banner(w=320, h=180):
    im = _ramp(_diag(w, h, "TL"), ["%02X%02X%02X" % c for c in GRAD])
    m = glyph_mask(h, 0.48)
    gx0, gy0, gx1, gy1 = m.getbbox()
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 42)
    except OSError:
        font = ImageFont.load_default(size=42)  # shortcut: only Segoe UI Bold on Windows, else Pillow's default
    dr = ImageDraw.Draw(im)
    tx0, ty0, tx1, ty1 = dr.textbbox((0, 0), "RuMusic", font=font)
    gap = 12
    left = (w - ((gx1 - gx0) + gap + (tx1 - tx0))) // 2
    im.paste((255, 255, 255), (left - gx0, 0), m)
    dr.text((left + (gx1 - gx0) + gap - tx0, (h - (ty1 - ty0)) // 2 - ty0), "RuMusic", font=font, fill=(255, 255, 255))
    return im


def variants():
    """Alternate icon themes (Android + iOS), TV banner, notification icon and other copies of the logo."""
    res = ROOT / "androidApp/src/main/res"
    for name, (bg, fill, direction) in VARIANTS.items():
        inset = int(re.search(r'inset="(\d+)%"', (res / f"drawable/app_icon_{name}_adaptive_foreground.xml")
                              .read_text(encoding="utf-8")).group(1)) / 100
        frac = 0.40 / (1 - 2 * inset)  # same on-screen size as the default launcher glyph (0.40 of 108dp)
        if name in VECTOR_FG:
            (res / f"drawable/app_icon_{name}_foreground.xml").write_text(_vector_fg(frac, fill, direction), encoding="utf-8")
        else:
            glyph_art(512, frac, fill, direction, bg == "webp").save(
                res / f"drawable-nodpi/app_icon_{name}_foreground.webp", quality=92, method=6)
        icon = _background(name, bg, 1024).convert("RGBA")
        icon.alpha_composite(glyph_art(1024, 0.56, fill, direction, bg == "webp"))
        icon = icon.convert("RGB")
        icon.save(ROOT / f"iosApp/Assets.xcassets/{name.upper()}.appiconset/AppIcon.png")
        if name in FULL:
            icon.resize((512, 512), Image.LANCZOS).save(res / f"drawable-nodpi/app_icon_{name}_full.webp", quality=92, method=6)

    tv_banner().save(res / "mipmap-xhdpi/tv_banner.png")
    note, _ = glyph_path_xml(24, 0.84, "#FFFFFFFF")
    (res / "drawable/ic_notification.xml").write_text(vector(24, note), encoding="utf-8")

    # Flatpak and Play Store copies: same art as the desktop / iOS icons.
    s, ox, oy = _fit(1000, 0.56)
    c0, c1 = ("#%02X%02X%02X" % c for c in GRAD)
    (ROOT / "flatpak/com.metrolist.desktop.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" width="1000" height="1000">\n'
        f'    <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c0}"/>'
        f'<stop offset="1" stop-color="{c1}"/></linearGradient></defs>\n'
        '    <circle cx="500" cy="500" r="500" fill="url(#g)"/>\n'
        + "".join(f'    <path fill="#FFFFFF" d="{d}"/>\n' for d in path_data(s, ox, oy))
        + '</svg>\n', encoding="utf-8")
    full_icon(512, "circle").save(ROOT / "flatpak/com.metrolist.desktop.png")
    full_icon(512, "square").convert("RGB").save(ROOT / "assets/ic_launcher-playstore.png")


def main():
    res = ROOT / "androidApp/src/main/res/drawable"
    shared = ROOT / "shared/src/commonMain/composeResources/drawable"
    desk = ROOT / "desktopApp/src/desktopMain/resources"
    ios = ROOT / "iosApp/Assets.xcassets/AppIcon.appiconset/AppIcon.png"

    # Android adaptive icon: 108dp canvas, launchers show the middle 72dp, so the glyph stays inside the 66dp safe zone.
    fg, _ = glyph_path_xml(108, 0.40, "#FFFFFFFF")
    (res / "ic_launcher_foreground.xml").write_text(vector(108, fg), encoding="utf-8")
    mono, _ = glyph_path_xml(108, 0.40, "#FF000000")
    for n in ("ic_launcher", "app_icon_gradient", "app_icon_train"):
        (res / f"{n}_monochrome.xml").write_text(vector(108, mono), encoding="utf-8")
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
    variants()
    print("RuMusic icons written.")


if __name__ == "__main__":
    main()
