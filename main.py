#!/usr/bin/env python3
"""Snowman on His First Beach Job: The Melting Ice Cream Seller.

Draws one original 1024x1024 picture with Pillow only: a cheerful snowman
on his first day selling ice cream at the beach, grinning proudly behind
his little cart while visibly melting in the summer sun -- a puddle at his
feet, drips sliding off him, a scoop of ice cream sliding off his head,
sunglasses slipping down his nose. No text, no logos, no known characters.

The program writes exactly one file: /output/entry.png (or ./output/
entry.png when /output does not exist, e.g. a local run).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

SS = 2            # supersample factor; final image is 1024x1024
W = H = 1024 * SS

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
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(draw, box, top, bot):
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0 - 1)
        draw.line([(x0, y), (x1, y)], fill=lerp(top, bot, t))


def ellipse(draw, cx, cy, rx, ry, **kw):
    draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], **kw)


def cloud(draw, cx, cy, s):
    """A soft flat cartoon cloud made of overlapping circles."""
    for dx, dy, r in [(-1.1, 0.15, 0.55), (-0.4, -0.25, 0.7),
                      (0.4, -0.15, 0.75), (1.15, 0.2, 0.5)]:
        ellipse(draw, cx + dx * s, cy + dy * s, r * s, r * s * 0.82,
                fill=(255, 255, 255))
    draw.rectangle([cx - 1.6 * s, cy - 0.1 * s, cx + 1.6 * s, cy + 0.45 * s],
                   fill=(255, 255, 255))


def sun(draw):
    cx, cy, r = 150 * SS, 135 * SS, 78 * SS
    for i in range(12):
        import math
        a = i * math.pi / 6
        x0 = cx + math.cos(a) * (r + 12 * SS)
        y0 = cy + math.sin(a) * (r + 12 * SS)
        x1 = cx + math.cos(a) * (r + 42 * SS)
        y1 = cy + math.sin(a) * (r + 42 * SS)
        draw.line([(x0, y0), (x1, y1)], fill=(255, 205, 66),
                  width=10 * SS)
    ellipse(draw, cx, cy, r, r, fill=(255, 214, 90),
            outline=(255, 190, 40), width=6 * SS)
    # happy closed-eye sun face
    draw.arc([cx - 34 * SS, cy - 18 * SS, cx - 6 * SS, cy + 14 * SS],
             200, 340, fill=(235, 150, 30), width=5 * SS)
    draw.arc([cx + 6 * SS, cy - 18 * SS, cx + 34 * SS, cy + 14 * SS],
             200, 340, fill=(235, 150, 30), width=5 * SS)
    draw.arc([cx - 20 * SS, cy + 6 * SS, cx + 20 * SS, cy + 34 * SS],
             15, 165, fill=(235, 150, 30), width=5 * SS)


def background(draw):
    vgrad(draw, (0, 0, W, 560 * SS), SKY_TOP, SKY_BOT)
    sun(draw)
    cloud(draw, 700 * SS, 120 * SS, 62 * SS)
    cloud(draw, 400 * SS, 210 * SS, 46 * SS)
    cloud(draw, 950 * SS, 250 * SS, 40 * SS)
    # sea
    vgrad(draw, (0, 560 * SS, W, 700 * SS), SEA_TOP, SEA_BOT)
    for y, x0, x1 in [(592, 60, 300), (612, 700, 980), (648, 180, 520),
                      (668, 620, 940)]:
        draw.line([(x0 * SS, y * SS), (x1 * SS, y * SS)],
                  fill=(255, 255, 255), width=7 * SS)
    # sand
    vgrad(draw, (0, 700 * SS, W, H), SAND_TOP, SAND_BOT)
    # sand speckles
    import random
    rnd = random.Random(7)
    for _ in range(90):
        x = rnd.randint(20, 1004) * SS
        y = rnd.randint(730, 1010) * SS
        draw.ellipse([x, y, x + 4 * SS, y + 3 * SS],
                     fill=(226, 182, 104))


def umbrella(draw):
    """Big striped beach umbrella, top right, shading the cart."""
    cx, cy = 845 * SS, 330 * SS
    rx, ry = 195 * SS, 150 * SS
    pole_x = 845 * SS
    draw.line([(pole_x, 300 * SS), (pole_x, 820 * SS)],
              fill=(150, 105, 60), width=9 * SS)
    # canopy: alternating coral / cream wedges
    for i in range(8):
        a0 = 180 + i * 22.5
        a1 = 180 + (i + 1) * 22.5
        col = CORAL if i % 2 == 0 else CREAM
        draw.pieslice([cx - rx, cy - ry, cx + rx, cy + ry], a0, a1,
                      fill=col)
    draw.arc([cx - rx, cy - ry, cx + rx, cy + ry], 180, 360,
             fill=CORAL_DARK, width=6 * SS)
    # scalloped bottom edge (shallow, hugging the canopy)
    for i in range(8):
        x0 = cx - rx + i * (2 * rx / 8)
        x1 = cx - rx + (i + 1) * (2 * rx / 8)
        draw.ellipse([x0, cy - 8 * SS, x1, cy + 10 * SS],
                     fill=CORAL if i % 2 == 0 else CREAM)
    ellipse(draw, cx, cy - ry + 6 * SS, 16 * SS, 12 * SS, fill=CORAL_DARK)


def beach_props(draw):
    """Starfish, shells and a beach ball on the sand for charm."""
    # starfish, bottom left
    sx, sy = 130 * SS, 930 * SS
    star = [(0, -34), (10, -10), (34, -8), (16, 8), (20, 32),
            (0, 18), (-20, 32), (-16, 8), (-34, -8), (-10, -10)]
    pts = [(sx + x * SS, sy + y * SS) for x, y in star]
    draw.polygon(pts, fill=(255, 140, 110), outline=(228, 105, 80),
                 width=4 * SS)
    for dx, dy in [(0, 0), (-12, 12), (12, 12), (0, -12)]:
        ellipse(draw, sx + dx * SS, sy + dy * SS, 3 * SS, 3 * SS,
                fill=(255, 205, 180))
    # shells, bottom right
    for cx, cy, r, col in [(905, 905, 22, (255, 214, 170)),
                           (955, 950, 16, (255, 190, 205))]:
        ellipse(draw, cx * SS, cy * SS, r * SS, (r * 0.7) * SS,
                fill=col, outline=(220, 160, 110), width=3 * SS)
    # beach ball, left of the cart
    bx, by, br = 205 * SS, 880 * SS, 46 * SS
    ellipse(draw, bx, by, br, br, fill=(255, 255, 255),
            outline=(220, 120, 90), width=4 * SS)
    for i, col in enumerate([(255, 107, 97), (64, 199, 171),
                             (255, 205, 66)]):
        a0 = -90 + i * 120
        draw.pieslice([bx - br, by - br, bx + br, by + br], a0, a0 + 60,
                      fill=col)
    ellipse(draw, bx, by, 12 * SS, 12 * SS, fill=(255, 255, 255),
            outline=(220, 120, 90), width=3 * SS)


def snowman(draw):
    """The star: a proud, melting snowman behind his ice-cream cart."""
    # --- melt puddle under him (drawn first, widest) ---
    ellipse(draw, 512 * SS, 968 * SS, 250 * SS, 34 * SS,
            fill=(190, 224, 245))
    ellipse(draw, 512 * SS, 962 * SS, 190 * SS, 24 * SS,
            fill=(214, 236, 250))
    # drips escaping the puddle
    for cx, cy, r in [(300, 940, 12), (730, 950, 10), (690, 985, 8)]:
        ellipse(draw, cx * SS, cy * SS, r * SS, r * SS,
                fill=(190, 224, 245))

    # --- body: three balls, leaning slightly, already sagging ---
    # bottom ball (mostly hidden behind the cart later)
    ellipse(draw, 512 * SS, 872 * SS, 168 * SS, 158 * SS, fill=SNOW)
    ellipse(draw, 512 * SS, 872 * SS, 168 * SS, 158 * SS,
            outline=SNOW_SHADE, width=5 * SS)
    # middle ball
    ellipse(draw, 512 * SS, 640 * SS, 128 * SS, 122 * SS, fill=SNOW)
    ellipse(draw, 512 * SS, 640 * SS, 128 * SS, 122 * SS,
            outline=SNOW_SHADE, width=5 * SS)
    # head, tilted a little to his left
    ellipse(draw, 522 * SS, 462 * SS, 98 * SS, 94 * SS, fill=SNOW)
    ellipse(draw, 522 * SS, 462 * SS, 98 * SS, 94 * SS,
            outline=SNOW_SHADE, width=5 * SS)
    # shading crescents on the right side of each ball
    for cx, cy, r in [(512, 872, 168), (512, 640, 128), (522, 462, 98)]:
        draw.arc([cx * SS - r * SS, cy * SS - r * SS,
                  cx * SS + r * SS, cy * SS + r * SS],
                 -55, 75, fill=SNOW_SHADE, width=10 * SS)

    # --- melting drips sliding down his body ---
    for x, y0, y1 in [(430, 545, 640), (600, 560, 700), (470, 760, 850)]:
        draw.line([(x * SS, y0 * SS), (x * SS, y1 * SS)],
                  fill=(190, 224, 245), width=12 * SS)
        ellipse(draw, x * SS, y1 * SS, 11 * SS, 13 * SS,
                fill=(190, 224, 245))

    # --- striped apron over his middle ball ---
    apron = [(440 * SS, 600 * SS), (584 * SS, 600 * SS),
             (600 * SS, 760 * SS), (424 * SS, 760 * SS)]
    draw.polygon(apron, fill=(255, 255, 255))
    for i in range(5):
        x0 = 440 * SS + i * 29 * SS
        x1 = x0 + 15 * SS
        draw.polygon([(x0, 600 * SS), (x1, 600 * SS),
                      (x1 + 6 * SS, 760 * SS), (x0 + 3 * SS, 760 * SS)],
                     fill=CORAL)
    draw.polygon(apron, outline=CORAL_DARK, width=4 * SS)

    # --- coal buttons ---
    for cy in (640, 700):
        ellipse(draw, 512 * SS, cy * SS, 9 * SS, 9 * SS, fill=INK)

    # --- waving left arm: a twig arm thrown up in a big hello ---
    draw.line([(400 * SS, 610 * SS), (310 * SS, 470 * SS)],
              fill=(122, 84, 52), width=11 * SS)
    for dx, dy in [(-18, -22), (2, -26), (20, -14)]:
        draw.line([(310 * SS, 470 * SS),
                   ((310 + dx) * SS, (470 + dy) * SS)],
                  fill=(122, 84, 52), width=7 * SS)
    # --- drooping right arm, holding out a melting cone ---
    draw.line([(620 * SS, 620 * SS), (700 * SS, 700 * SS),
               (712 * SS, 762 * SS)], fill=(122, 84, 52), width=11 * SS,
              joint="curve")
    # twig fingers around the cone
    draw.line([(712 * SS, 762 * SS), (694 * SS, 782 * SS)],
              fill=(122, 84, 52), width=7 * SS)
    draw.line([(712 * SS, 762 * SS), (730 * SS, 782 * SS)],
              fill=(122, 84, 52), width=7 * SS)

    # --- face: big proud smile, blush, carrot nose drooping down ---
    # eyes (happy, looking at his customer)
    for ex in (486, 558):
        ellipse(draw, ex * SS, 448 * SS, 11 * SS, 13 * SS, fill=INK)
        ellipse(draw, (ex - 3) * SS, 443 * SS, 4 * SS, 4 * SS,
                fill=(255, 255, 255))
    # eyebrows raised with pride
    draw.arc([474 * SS, 420 * SS, 500 * SS, 436 * SS], 200, 340,
             fill=INK, width=5 * SS)
    draw.arc([546 * SS, 420 * SS, 572 * SS, 436 * SS], 200, 340,
             fill=INK, width=5 * SS)
    # carrot nose, tilted down and drooping
    draw.polygon([(522 * SS, 468 * SS), (596 * SS, 500 * SS),
                  (520 * SS, 492 * SS)], fill=CARROT)
    draw.line([(560 * SS, 484 * SS), (556 * SS, 506 * SS)],
              fill=(214, 84, 10), width=4 * SS)
    # huge proud smile
    draw.arc([478 * SS, 470 * SS, 566 * SS, 536 * SS], 15, 165,
             fill=INK, width=8 * SS)
    # blush
    for bx in (462, 588):
        ellipse(draw, bx * SS, 500 * SS, 16 * SS, 10 * SS,
                fill=(255, 170, 175))

    # --- sunglasses slipping down his nose ---
    draw.line([(470 * SS, 436 * SS), (574 * SS, 446 * SS)],
              fill=INK, width=6 * SS)
    ellipse(draw, 488 * SS, 444 * SS, 22 * SS, 18 * SS, fill=(30, 40, 55))
    ellipse(draw, 556 * SS, 452 * SS, 22 * SS, 18 * SS, fill=(30, 40, 55))
    draw.line([(510 * SS, 446 * SS), (534 * SS, 449 * SS)],
              fill=INK, width=6 * SS)
    # glint on the lenses
    draw.line([(478 * SS, 436 * SS), (490 * SS, 450 * SS)],
              fill=(255, 255, 255), width=4 * SS)
    draw.line([(546 * SS, 444 * SS), (558 * SS, 458 * SS)],
              fill=(255, 255, 255), width=4 * SS)

    # --- little paper party hat, tilted, with a drip on it ---
    draw.polygon([(500 * SS, 386 * SS), (560 * SS, 380 * SS),
                  (540 * SS, 330 * SS)], fill=MINT)
    draw.polygon([(500 * SS, 386 * SS), (560 * SS, 380 * SS),
                  (540 * SS, 330 * SS)], outline=MINT_DARK, width=4 * SS)
    ellipse(draw, 540 * SS, 328 * SS, 9 * SS, 9 * SS, fill=CORAL)
    draw.line([(540 * SS, 337 * SS), (540 * SS, 352 * SS)],
              fill=(190, 224, 245), width=6 * SS)
    ellipse(draw, 540 * SS, 356 * SS, 6 * SS, 7 * SS,
            fill=(190, 224, 245))

    # --- a scoop of ice cream sliding off the top of his head ---
    ellipse(draw, 500 * SS, 372 * SS, 34 * SS, 26 * SS,
            fill=(255, 150, 195))
    ellipse(draw, 470 * SS, 380 * SS, 18 * SS, 14 * SS,
            fill=(255, 150, 195))
    draw.line([(478 * SS, 392 * SS), (478 * SS, 420 * SS)],
              fill=(255, 150, 195), width=8 * SS)
    ellipse(draw, 478 * SS, 424 * SS, 7 * SS, 9 * SS,
            fill=(255, 150, 195))
    for dx, dy in [(-12, -8), (8, -12), (16, 2)]:
        ellipse(draw, (500 + dx) * SS, (368 + dy) * SS, 4 * SS, 4 * SS,
                fill=(255, 255, 255))

    # --- the melting cone in his drooping hand ---
    cone = [(690 * SS, 780 * SS), (736 * SS, 780 * SS),
            (713 * SS, 838 * SS)]
    draw.polygon(cone, fill=(232, 178, 110))
    draw.polygon(cone, outline=(190, 135, 70), width=4 * SS)
    draw.line([(700 * SS, 798 * SS), (726 * SS, 798 * SS)],
              fill=(190, 135, 70), width=3 * SS)
    draw.line([(706 * SS, 814 * SS), (720 * SS, 814 * SS)],
              fill=(190, 135, 70), width=3 * SS)
    # pink scoop melting over the cone, dripping down it
    ellipse(draw, 713 * SS, 766 * SS, 30 * SS, 24 * SS,
            fill=(255, 150, 195))
    ellipse(draw, 690 * SS, 774 * SS, 14 * SS, 12 * SS,
            fill=(255, 150, 195))
    ellipse(draw, 736 * SS, 774 * SS, 14 * SS, 12 * SS,
            fill=(255, 150, 195))
    draw.line([(700 * SS, 782 * SS), (700 * SS, 812 * SS)],
              fill=(255, 150, 195), width=7 * SS)
    ellipse(draw, 700 * SS, 816 * SS, 6 * SS, 8 * SS,
            fill=(255, 150, 195))
    # cherry on top, sliding off
    ellipse(draw, 726 * SS, 738 * SS, 8 * SS, 8 * SS, fill=(220, 30, 50))


def cart(draw):
    """The little ice-cream cart he proudly runs."""
    # poles holding the awning
    for px in (300, 724):
        draw.line([(px * SS, 600 * SS), (px * SS, 830 * SS)],
                  fill=(150, 105, 60), width=8 * SS)
    # striped awning
    for i in range(8):
        x0 = 268 * SS + i * 62 * SS
        x1 = x0 + 62 * SS
        col = CORAL if i % 2 == 0 else CREAM
        draw.polygon([(x0, 600 * SS), (x1, 600 * SS),
                      (x1 - 10 * SS, 668 * SS), (x0 + 10 * SS, 668 * SS)],
                     fill=col)
    draw.line([(268 * SS, 600 * SS), (764 * SS, 600 * SS)],
              fill=CORAL_DARK, width=5 * SS)
    for i in range(8):
        x0 = 278 * SS + i * 62 * SS
        x1 = x0 + 42 * SS
        draw.ellipse([x0, 660 * SS, x1, 676 * SS],
                     fill=CORAL if i % 2 == 0 else CREAM)
    # counter top
    draw.rectangle([272 * SS, 800 * SS, 752 * SS, 826 * SS],
                   fill=(255, 244, 214), outline=(190, 135, 70), width=4 * SS)
    # striped body
    draw.rectangle([288 * SS, 826 * SS, 736 * SS, 940 * SS], fill=MINT)
    for i in range(6):
        x0 = 288 * SS + i * 75 * SS
        draw.rectangle([x0, 826 * SS, x0 + 37 * SS, 940 * SS],
                       fill=(255, 255, 255))
    draw.rectangle([288 * SS, 826 * SS, 736 * SS, 940 * SS],
                   outline=MINT_DARK, width=5 * SS)
    # wheels
    for wx in (368, 656):
        ellipse(draw, wx * SS, 948 * SS, 30 * SS, 30 * SS, fill=(90, 70, 55))
        ellipse(draw, wx * SS, 948 * SS, 13 * SS, 13 * SS,
                fill=(200, 200, 200))
    # cones for sale on the counter
    for cx, scoop in [(360, (255, 150, 195)), (452, (255, 214, 90)),
                      (544, (150, 220, 255))]:
        draw.polygon([(cx - 16) * SS, 800 * SS, (cx + 16) * SS, 800 * SS,
                      cx * SS, 838 * SS], fill=(232, 178, 110),
                     outline=(190, 135, 70))
        ellipse(draw, cx * SS, 782 * SS, 20 * SS, 16 * SS, fill=scoop)
        ellipse(draw, cx * SS, 764 * SS, 7 * SS, 7 * SS, fill=(220, 30, 50))
    # a little stack of spare cones on the counter
    for i in range(3):
        y = 800 - i * 10
        draw.polygon([(620 * SS, y * SS), (668 * SS, y * SS),
                      (644 * SS, (y + 12) * SS)],
                     fill=(232, 178, 110), outline=(190, 135, 70))


def main():
    img = Image.new("RGB", (W, H), SKY_TOP)
    draw = ImageDraw.Draw(img)
    background(draw)
    umbrella(draw)
    beach_props(draw)
    snowman(draw)
    cart(draw)
    # soft vignette for a finished look
    vignette = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vignette)
    vd.ellipse([-W * 0.15, -H * 0.15, W * 1.15, H * 1.15], fill=255)
    vignette = vignette.filter(ImageFilter.GaussianBlur(120 * SS))
    dark = Image.new("RGB", (W, H), (30, 60, 90))
    img = Image.composite(img, Image.blend(img, dark, 0.18), vignette)
    img = img.resize((1024, 1024), Image.LANCZOS)

    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "output", "entry.png")
        os.makedirs(os.path.dirname(out), exist_ok=True)
    img.save(out, "PNG", optimize=True)
    size = os.path.getsize(out)
    print(f"wrote {out} 1024x1024  {size} bytes")
    assert size <= 1048576, "entry.png exceeds 1 MiB"


if __name__ == "__main__":
    main()
