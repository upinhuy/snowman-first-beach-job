#!/usr/bin/env python3
"""Snowman on His First Beach Job: The Melting Ice Cream Seller.

Draws one original 1024x1024 picture using ONLY the Python standard
library: a cheerful snowman on his first day selling ice cream at the
beach, grinning proudly behind his little cart while visibly melting in
the summer sun -- a puddle at his feet, drips sliding off him, a scoop
of ice cream sliding off his head, sunglasses slipping down his nose.
No text, no logos, no known characters.

Pure stdlib on purpose: the grader runs `python3 -P -s /bot/main.py` in
the pinned `python:3.13-slim` image, which carries no Pillow (and no
network to install it), so the picture is rasterised by hand into a
byte buffer and written out as a PNG with zlib + struct.

The program writes exactly one file: $MAKEFUN_OUTPUT_DIR/entry.png
(/output/entry.png in the grader, ./output/entry.png on a local run
when /output does not exist).
"""

import binascii
import math
import os
import random
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

W = H = 1024

SKY_TOP = (110, 190, 245)
SKY_BOT = (205, 238, 252)
SEA_TOP = (43, 178, 201)
SEA_BOT = (94, 211, 214)
SAND_TOP = (247, 220, 154)
SAND_BOT = (240, 198, 120)
SNOW = (250, 252, 255)
SNOW_SHADE = (214, 228, 240)
CORAL = (255, 107, 97)
CORAL_DARK = (232, 84, 76)
MINT = (64, 199, 171)
MINT_DARK = (38, 164, 138)
CREAM = (255, 244, 214)
INK = (43, 52, 66)
CARROT = (255, 122, 26)


def lerp(a, b, t):
    return (int(a[0] + (b[0] - a[0]) * t),
            int(a[1] + (b[1] - a[1]) * t),
            int(a[2] + (b[2] - a[2]) * t))


class Canvas:
    """An RGB raster with C-speed row fills (slice assignment)."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.rows = [bytearray(bytes(bg) * w) for _ in range(h)]

    def hline(self, x0, x1, y, color):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, int(x0))
        x1 = min(self.w, int(x1))
        if x1 <= x0:
            return
        row = self.rows[y]
        row[x0 * 3:x1 * 3] = bytes(color) * (x1 - x0)

    def vline(self, x, y0, y1, color, width=1):
        for xx in range(int(x - width // 2), int(x + width // 2) + 1):
            for y in range(max(0, int(y0)), min(self.h, int(y1))):
                self.hline(xx, xx + 1, y, color)

    def vgrad(self, y0, y1, top, bot):
        for y in range(max(0, y0), min(self.h, y1)):
            t = (y - y0) / max(1, y1 - y0 - 1)
            self.hline(0, self.w, y, lerp(top, bot, t))

    def disc(self, cx, cy, r, color):
        self.ellipse(int(cx), int(cy), r, r, color)

    def ellipse(self, cx, cy, rx, ry, color):
        cx, cy = int(cx), int(cy)
        rx, ry = int(rx), int(ry)
        if rx <= 0 or ry <= 0:
            return
        for y in range(max(0, cy - ry), min(self.h, cy + ry + 1)):
            dy = (y - cy) / ry
            d = 1.0 - dy * dy
            if d < 0:
                continue
            dx = int(rx * math.sqrt(d))
            self.hline(cx - dx, cx + dx + 1, y, color)

    def ring(self, cx, cy, rx, ry, color, width):
        self.arc(cx, cy, rx, ry, 0, 360, color, width)

    def arc(self, cx, cy, rx, ry, a0, a1, color, width):
        # Angles in degrees, 0 = 3 o'clock, increasing clockwise (y down),
        # the same convention Pillow's arc uses.
        span = abs(a1 - a0)
        steps = max(2, int(span / 180.0 * math.pi * max(rx, ry) / 5.0))
        prev = None
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev is not None:
                self.thick_line(prev, p, color, width)
            prev = p

    def polygon(self, pts, color):
        ys = [p[1] for p in pts]
        y0, y1 = int(math.ceil(min(ys))), int(math.floor(max(ys)))
        n = len(pts)
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            xs = []
            for i in range(n):
                x0, ya = pts[i]
                x1, yb = pts[(i + 1) % n]
                if (ya <= y < yb) or (yb <= y < ya):
                    t = (y - ya) / (yb - ya)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.hline(int(math.ceil(xs[i])),
                           int(math.floor(xs[i + 1])) + 1, y, color)

    def pieslice(self, cx, cy, rx, ry, a0, a1, color):
        pts = [(cx, cy)]
        span = abs(a1 - a0)
        steps = max(2, int(span / 180.0 * math.pi * max(rx, ry) / 6.0))
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
        self.polygon(pts, color)

    def thick_line(self, p0, p1, color, width):
        x0, y0 = p0
        x1, y1 = p1
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        if length == 0:
            self.disc(int(x0), int(y0), width / 2, color)
            return
        nx, ny = -dy / length * width / 2, dx / length * width / 2
        self.polygon([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                      (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], color)
        self.disc(int(x0), int(y0), width / 2, color)
        self.disc(int(x1), int(y1), width / 2, color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, int(y0)), min(self.h, int(y1))):
            self.hline(int(x0), int(x1), y, color)

    def rect_outline(self, x0, y0, x1, y1, color, width=1):
        self.rect(x0, y0, x1, y0 + width, color)
        self.rect(x0, y1 - width, x1, y1, color)
        self.rect(x0, y0, x0 + width, y1, color)
        self.rect(x1 - width, y0, x1, y1, color)


def write_png(path, canvas):
    raw = bytearray()
    for row in canvas.rows:
        raw.append(0)
        raw += row
    comp = zlib.compress(bytes(raw), 6)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        return out + struct.pack(">I",
                                 binascii.crc32(typ + data) & 0xffffffff)

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", comp) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)


def cloud(c, cx, cy, s):
    """A soft flat cartoon cloud made of overlapping circles."""
    for dx, dy, r in [(-1.1, 0.15, 0.55), (-0.4, -0.25, 0.7),
                      (0.4, -0.15, 0.75), (1.15, 0.2, 0.5)]:
        c.ellipse(cx + dx * s, cy + dy * s, r * s, r * s * 0.82,
                  (255, 255, 255))
    c.rect(cx - 1.6 * s, cy - 0.1 * s, cx + 1.6 * s, cy + 0.45 * s,
           (255, 255, 255))


def sun(c):
    cx, cy, r = 150, 135, 78
    for i in range(12):
        a = i * math.pi / 6
        x0 = cx + math.cos(a) * (r + 12)
        y0 = cy + math.sin(a) * (r + 12)
        x1 = cx + math.cos(a) * (r + 42)
        y1 = cy + math.sin(a) * (r + 42)
        c.thick_line((x0, y0), (x1, y1), (255, 205, 66), 10)
    c.ellipse(cx, cy, r, r, (255, 214, 90))
    c.ring(cx, cy, r, r, (255, 190, 40), 6)
    # happy closed-eye sun face
    c.arc(cx - 20, cy - 4, 14, 14, 200, 340, (235, 150, 30), 5)
    c.arc(cx + 20, cy - 4, 14, 14, 200, 340, (235, 150, 30), 5)
    c.arc(cx, cy + 20, 20, 16, 15, 165, (235, 150, 30), 5)


def background(c):
    c.vgrad(0, 560, SKY_TOP, SKY_BOT)
    sun(c)
    cloud(c, 700, 120, 62)
    cloud(c, 400, 210, 46)
    cloud(c, 950, 250, 40)
    # sea
    c.vgrad(560, 700, SEA_TOP, SEA_BOT)
    for y, x0, x1 in [(592, 60, 300), (612, 700, 980), (648, 180, 520),
                      (668, 620, 940)]:
        c.thick_line((x0, y), (x1, y), (255, 255, 255), 7)
    # sand
    c.vgrad(700, H, SAND_TOP, SAND_BOT)
    # sand speckles
    rnd = random.Random(7)
    for _ in range(90):
        x = rnd.randint(20, 1004)
        y = rnd.randint(730, 1010)
        c.ellipse(x, y, 4, 3, (226, 182, 104))


def umbrella(c):
    """Big striped beach umbrella, top right, shading the cart."""
    cx, cy = 845, 330
    rx, ry = 195, 150
    c.thick_line((cx, 300), (cx, 820), (150, 105, 60), 9)
    # canopy: alternating coral / cream wedges
    for i in range(8):
        a0 = 180 + i * 22.5
        a1 = 180 + (i + 1) * 22.5
        col = CORAL if i % 2 == 0 else CREAM
        c.pieslice(cx, cy, rx, ry, a0, a1, col)
    c.arc(cx, cy, rx, ry, 180, 360, CORAL_DARK, 6)
    # scalloped bottom edge (shallow, hugging the canopy)
    for i in range(8):
        x0 = cx - rx + i * (2 * rx / 8)
        x1 = cx - rx + (i + 1) * (2 * rx / 8)
        c.ellipse((x0 + x1) / 2, cy + 1, (x1 - x0) / 2, 9,
                  CORAL if i % 2 == 0 else CREAM)
    c.ellipse(cx, cy - ry + 6, 16, 12, CORAL_DARK)


def beach_props(c):
    """Starfish, shells and a beach ball on the sand for charm."""
    # starfish, bottom left
    sx, sy = 130, 930
    star = [(0, -34), (10, -10), (34, -8), (16, 8), (20, 32),
            (0, 18), (-20, 32), (-16, 8), (-34, -8), (-10, -10)]
    c.polygon([(sx + x, sy + y) for x, y in star], (255, 140, 110))
    for dx, dy in [(0, 0), (-12, 12), (12, 12), (0, -12)]:
        c.disc(sx + dx, sy + dy, 3, (255, 205, 180))
    # shells, bottom right
    for cx, cy, r, col in [(905, 905, 22, (255, 214, 170)),
                           (955, 950, 16, (255, 190, 205))]:
        c.ellipse(cx, cy, r, r * 0.7, col)
        c.ring(cx, cy, r, r * 0.7, (220, 160, 110), 3)
    # beach ball, left of the cart
    bx, by, br = 205, 880, 46
    c.ellipse(bx, by, br, br, (255, 255, 255))
    c.ring(bx, by, br, br, (220, 120, 90), 4)
    for i, col in enumerate([(255, 107, 97), (64, 199, 171),
                             (255, 205, 66)]):
        a0 = -90 + i * 120
        c.pieslice(bx, by, br, br, a0, a0 + 60, col)
    c.ellipse(bx, by, 12, 12, (255, 255, 255))
    c.ring(bx, by, 12, 12, (220, 120, 90), 3)


def snowman(c):
    """The star: a proud, melting snowman behind his ice-cream cart."""
    # --- melt puddle under him (drawn first, widest) ---
    c.ellipse(512, 968, 250, 34, (190, 224, 245))
    c.ellipse(512, 962, 190, 24, (214, 236, 250))
    # drips escaping the puddle
    for cx, cy, r in [(300, 940, 12), (730, 950, 10), (690, 985, 8)]:
        c.disc(cx, cy, r, (190, 224, 245))

    # --- body: three balls, leaning slightly, already sagging ---
    c.ellipse(512, 872, 168, 158, SNOW)
    c.ring(512, 872, 168, 158, SNOW_SHADE, 5)
    c.ellipse(512, 640, 128, 122, SNOW)
    c.ring(512, 640, 128, 122, SNOW_SHADE, 5)
    # head, tilted a little to his left
    c.ellipse(522, 462, 98, 94, SNOW)
    c.ring(522, 462, 98, 94, SNOW_SHADE, 5)
    # shading crescents on the right side of each ball
    for cx, cy, r in [(512, 872, 168), (512, 640, 128), (522, 462, 98)]:
        c.arc(cx, cy, r, r, -55, 75, SNOW_SHADE, 10)

    # --- melting drips sliding down his body ---
    for x, y0, y1 in [(430, 545, 640), (600, 560, 700), (470, 760, 850)]:
        c.thick_line((x, y0), (x, y1), (190, 224, 245), 12)
        c.disc(x, y1, 12, (190, 224, 245))

    # --- striped apron over his middle ball ---
    apron = [(440, 600), (584, 600), (600, 760), (424, 760)]
    c.polygon(apron, (255, 255, 255))
    for i in range(5):
        x0 = 440 + i * 29
        x1 = x0 + 15
        c.polygon([(x0, 600), (x1, 600), (x1 + 6, 760), (x0 + 3, 760)],
                  CORAL)
    for i in range(4):
        c.thick_line(apron[i], apron[(i + 1) % 4], CORAL_DARK, 4)

    # --- coal buttons ---
    for cy in (640, 700):
        c.disc(512, cy, 9, INK)

    # --- waving left arm: a twig arm thrown up in a big hello ---
    c.thick_line((400, 610), (310, 470), (122, 84, 52), 11)
    for dx, dy in [(-18, -22), (2, -26), (20, -14)]:
        c.thick_line((310, 470), (310 + dx, 470 + dy), (122, 84, 52), 7)
    # --- drooping right arm, holding out a melting cone ---
    c.thick_line((620, 620), (700, 700), (122, 84, 52), 11)
    c.thick_line((700, 700), (712, 762), (122, 84, 52), 11)
    # twig fingers around the cone
    c.thick_line((712, 762), (694, 782), (122, 84, 52), 7)
    c.thick_line((712, 762), (730, 782), (122, 84, 52), 7)

    # --- face: big proud smile, blush, carrot nose drooping down ---
    for ex in (486, 558):
        c.ellipse(ex, 448, 11, 13, INK)
        c.ellipse(ex - 3, 443, 4, 4, (255, 255, 255))
    # eyebrows raised with pride
    c.arc(487, 428, 13, 8, 200, 340, INK, 5)
    c.arc(559, 428, 13, 8, 200, 340, INK, 5)
    # carrot nose, tilted down and drooping
    c.polygon([(522, 468), (596, 500), (520, 492)], CARROT)
    c.thick_line((560, 484), (556, 506), (214, 84, 10), 4)
    # huge proud smile
    c.arc(522, 503, 44, 33, 15, 165, INK, 8)
    # blush
    for bx in (462, 588):
        c.ellipse(bx, 500, 16, 10, (255, 170, 175))

    # --- sunglasses slipping down his nose ---
    c.thick_line((470, 436), (574, 446), INK, 6)
    c.ellipse(488, 444, 22, 18, (30, 40, 55))
    c.ellipse(556, 452, 22, 18, (30, 40, 55))
    c.thick_line((510, 446), (534, 449), INK, 6)
    # glint on the lenses
    c.thick_line((478, 436), (490, 450), (255, 255, 255), 4)
    c.thick_line((546, 444), (558, 458), (255, 255, 255), 4)

    # --- little paper party hat, tilted, with a drip on it ---
    c.polygon([(500, 386), (560, 380), (540, 330)], MINT)
    for i in range(3):
        a = [(500, 386), (560, 380), (540, 330)][i]
        b = [(500, 386), (560, 380), (540, 330)][(i + 1) % 3]
        c.thick_line(a, b, MINT_DARK, 4)
    c.disc(540, 328, 9, CORAL)
    c.thick_line((540, 337), (540, 352), (190, 224, 245), 6)
    c.disc(540, 356, 7, (190, 224, 245))

    # --- a scoop of ice cream sliding off the top of his head ---
    c.ellipse(500, 372, 34, 26, (255, 150, 195))
    c.ellipse(470, 380, 18, 14, (255, 150, 195))
    c.thick_line((478, 392), (478, 420), (255, 150, 195), 8)
    c.disc(478, 424, 8, (255, 150, 195))
    for dx, dy in [(-12, -8), (8, -12), (16, 2)]:
        c.disc(500 + dx, 368 + dy, 4, (255, 255, 255))

    # --- the melting cone in his drooping hand ---
    cone = [(690, 780), (736, 780), (713, 838)]
    c.polygon(cone, (232, 178, 110))
    for i in range(3):
        c.thick_line(cone[i], cone[(i + 1) % 3], (190, 135, 70), 4)
    c.thick_line((700, 798), (726, 798), (190, 135, 70), 3)
    c.thick_line((706, 814), (720, 814), (190, 135, 70), 3)
    # pink scoop melting over the cone, dripping down it
    c.ellipse(713, 766, 30, 24, (255, 150, 195))
    c.ellipse(690, 774, 14, 12, (255, 150, 195))
    c.ellipse(736, 774, 14, 12, (255, 150, 195))
    c.thick_line((700, 782), (700, 812), (255, 150, 195), 7)
    c.disc(700, 816, 7, (255, 150, 195))
    # cherry on top, sliding off
    c.disc(726, 738, 8, (220, 30, 50))


def cart(c):
    """The little ice-cream cart he proudly runs."""
    # poles holding the awning
    for px in (300, 724):
        c.thick_line((px, 600), (px, 830), (150, 105, 60), 8)
    # striped awning
    for i in range(8):
        x0 = 268 + i * 62
        x1 = x0 + 62
        col = CORAL if i % 2 == 0 else CREAM
        c.polygon([(x0, 600), (x1, 600), (x1 - 10, 668), (x0 + 10, 668)],
                  col)
    c.thick_line((268, 600), (764, 600), CORAL_DARK, 5)
    for i in range(8):
        x0 = 278 + i * 62
        x1 = x0 + 42
        c.ellipse((x0 + x1) / 2, 668, (x1 - x0) / 2, 8,
                  CORAL if i % 2 == 0 else CREAM)
    # counter top
    c.rect(272, 800, 752, 826, CREAM)
    c.rect_outline(272, 800, 752, 826, (190, 135, 70), 4)
    # striped body
    c.rect(288, 826, 736, 940, MINT)
    for i in range(6):
        x0 = 288 + i * 75
        c.rect(x0, 826, x0 + 37, 940, (255, 255, 255))
    c.rect_outline(288, 826, 736, 940, MINT_DARK, 5)
    # wheels
    for wx in (368, 656):
        c.disc(wx, 948, 30, (90, 70, 55))
        c.disc(wx, 948, 13, (200, 200, 200))
    # cones for sale on the counter
    for cx, scoop in [(360, (255, 150, 195)), (452, (255, 214, 90)),
                      (544, (150, 220, 255))]:
        c.polygon([(cx - 16, 800), (cx + 16, 800), (cx, 838)],
                  (232, 178, 110))
        c.ellipse(cx, 782, 20, 16, scoop)
        c.disc(cx, 764, 7, (220, 30, 50))
    # a little stack of spare cones on the counter
    for i in range(3):
        y = 800 - i * 10
        c.polygon([(620, y), (668, y), (644, y + 12)], (232, 178, 110))


def main():
    c = Canvas(W, H, SKY_TOP)
    background(c)
    umbrella(c)
    beach_props(c)
    snowman(c)
    cart(c)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "output")
        os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    write_png(out, c)
    size = os.path.getsize(out)
    print(f"wrote {out}  1024x1024  {size} bytes")
    assert size <= 1048576, "entry.png exceeds 1 MiB"


if __name__ == "__main__":
    main()
