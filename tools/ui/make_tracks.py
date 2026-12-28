"""Draws the tracks penguins leave on the snow: one small picture for every species, in the order of Catalog.RARITY.
python3 tools/ui/make_tracks.py -> assets/ui/tracks.png (6 in a row)"""
import math
import os
import re

from PIL import Image, ImageDraw

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
CELL, BIG, COLUMNS = 96, 384, 6
HALF = BIG / 2


def p(points):
    """From -1..1 (y up) to the cell."""
    return [(HALF + x * HALF * 0.86, HALF - y * HALF * 0.86) for x, y in points]


def ball(d, x, y, r, c, ry=None):
    ry = ry or r
    d.ellipse([*p([(x - r, y + ry)])[0], *p([(x + r, y - ry)])[0]], fill=c)


def poly(d, points, c):
    d.polygon(p(points), fill=c)


def line(d, points, c, w=0.16):
    q = p(points)
    wide = w * HALF * 0.86
    d.line(q, fill=c, width=round(wide), joint="curve")
    for x, y in (q[0], q[-1]):
        d.ellipse([x - wide / 2, y - wide / 2, x + wide / 2, y + wide / 2], fill=c)


def ray(n, out, into, turn=90.0):
    return [((out if i % 2 == 0 else into) * math.cos(math.radians(turn + i * 180 / n)), (out if i % 2 == 0 else into) * math.sin(math.radians(turn + i * 180 / n))) for i in range(2 * n)]


def heart(d, c):
    q = []
    for i in range(80):
        t = i / 80 * 2 * math.pi
        q.append((16 * math.sin(t) ** 3 / 18, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t) + 2) / 17))
    poly(d, q, c)
    ball(d, -0.4, 0.42, 0.14, "#ffffff90")


def star(d, c, n=5, into=0.45):
    poly(d, ray(n, 0.98, into), c)


def gem(d, c, light):
    poly(d, [(-0.55, 0.6), (0.55, 0.6), (0.95, 0.15), (0, -0.9), (-0.95, 0.15)], c)
    poly(d, [(-0.3, 0.15), (0.3, 0.15), (0, -0.9)], light)
    poly(d, [(-0.55, 0.6), (0.55, 0.6), (0.3, 0.15), (-0.3, 0.15)], light)


def bolt(d, c):
    poly(d, [(0.2, 0.98), (-0.6, -0.1), (-0.08, -0.1), (-0.25, -0.98), (0.62, 0.22), (0.1, 0.22)], c)


def feather(d, c):
    ball(d, 0, 0.15, 0.4, c, 0.75)
    line(d, [(0, 0.7), (0, -0.92)], "#ffffff", 0.09)


def foot(d, c, dino=False):
    ball(d, 0, -0.45, 0.42, c)
    for x, y in ((-0.6, 0.6), (0, 0.85), (0.6, 0.6)):
        if dino:
            poly(d, [(x * 0.3 - 0.2, -0.4), (x * 0.3 + 0.2, -0.4), (x * 1.2, y)], c)
        else:
            line(d, [(0, -0.45), (x, y * 0.8)], c, 0.34)


def bubbles(d, c):
    for x, y, r in ((-0.2, -0.15, 0.68), (0.62, 0.62, 0.28)):
        ball(d, x, y, r, c)
        ball(d, x - r * 0.35, y + r * 0.35, r * 0.25, "#ffffffd0")


def cookie(d, c, dots):
    ball(d, 0, 0, 0.88, c)
    for x, y in ((-0.4, 0.35), (0.3, 0.5), (0.05, -0.05), (-0.45, -0.35), (0.45, -0.3)):
        ball(d, x, y, 0.13, dots)


def flake(d, c):
    for i in range(6):
        a = math.radians(90 + 60 * i)
        at = lambda r, t=0.0: (r * math.cos(a) - t * math.sin(a), r * math.sin(a) + t * math.cos(a))
        line(d, [(0, 0), at(0.9)], c, 0.17)
        line(d, [at(0.8, 0.27), at(0.52), at(0.8, -0.27)], c, 0.13)


def flower(d, c, middle):
    for i in range(5):
        a = math.radians(90 + 72 * i)
        ball(d, 0.52 * math.cos(a), 0.52 * math.sin(a), 0.42, c)
    ball(d, 0, 0, 0.28, middle)


def anchor(d, c):
    line(d, [(0, 0.55), (0, -0.8)], c)
    line(d, [(-0.42, 0.3), (0.42, 0.3)], c)
    line(d, [(0.8 * math.cos(math.radians(a)), -0.1 + 0.75 * math.sin(math.radians(a))) for a in range(180, 361, 10)], c)
    ball(d, 0, 0.72, 0.24, c)
    ball(d, 0, 0.72, 0.10, "#ffffff")


def rainbow(d):
    for r, c in ((0.95, "#ff5f6d"), (0.79, "#ffb23b"), (0.63, "#ffe14d"), (0.47, "#5fd068"), (0.31, "#49a8ff")):
        poly(d, [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)) - 0.4) for a in range(0, 181, 6)], c)
    q = p([(-0.16, -0.24), (0.16, -0.4)])
    d.rectangle([q[0][0], q[0][1], q[1][0], q[1][1] + 1], fill=(0, 0, 0, 0))


def crown(d, c, gems):
    poly(d, [(-0.85, -0.6), (-0.95, 0.5), (-0.45, 0.05), (0, 0.85), (0.45, 0.05), (0.95, 0.5), (0.85, -0.6)], c)
    for x in (-0.45, 0, 0.45):
        ball(d, x, -0.33, 0.13, gems)


def fish(d, c):
    ball(d, -0.15, 0, 0.72, c, 0.45)
    poly(d, [(0.4, 0), (0.95, 0.5), (0.95, -0.5)], c)
    ball(d, -0.5, 0.12, 0.09, "#ffffff")


def moon(d, c):
    ball(d, -0.05, 0, 0.85, c)
    ball(d, 0.38, 0.22, 0.72, (0, 0, 0, 0))


def coin(d, c, dark):
    ball(d, 0, 0, 0.9, dark)
    ball(d, 0, 0, 0.72, c)
    fish_ = p([(-0.1, 0)])[0]
    d.ellipse([fish_[0] - 60, fish_[1] - 36, fish_[0] + 60, fish_[1] + 36], fill=dark)
    poly(d, [(0.2, 0), (0.5, 0.28), (0.5, -0.28)], dark)


def swirl(d, c):
    line(d, [(0.0 + 0.09 * t * math.cos(t * 0.9), 0.09 * t * math.sin(t * 0.9)) for t in [i / 6 for i in range(0, 60)]], c, 0.2)


def drop(d, c):
    ball(d, 0, -0.3, 0.6, c)
    poly(d, [(-0.55, -0.08), (0, 0.95), (0.55, -0.08)], c)
    ball(d, -0.22, -0.35, 0.14, "#ffffffc0")


def flame(d, c, light):
    poly(d, [(-0.6, -0.35), (-0.68, 0.25), (-0.35, 0.05), (0.02, 0.98), (0.35, 0.25), (0.55, 0.45), (0.62, -0.35)], c)
    ball(d, 0, -0.35, 0.62, c, 0.6)
    ball(d, 0, -0.5, 0.33, light, 0.38)


def shield(d, c, light):
    poly(d, [(-0.75, 0.8), (0.75, 0.8), (0.72, -0.1), (0, -0.95), (-0.72, -0.1)], c)
    poly(d, [(x * 0.5, y * 0.5 + 0.12) for x, y in ray(5, 0.98, 0.45)], light)


def shell(d, c, dark):
    poly(d, [(-0.25, -0.8), (0.25, -0.8), (0, 0)] , c)
    poly(d, [(0, -0.75)] + [(0.95 * math.cos(math.radians(a)), 0.95 * math.sin(math.radians(a)) - 0.15) for a in range(-5, 186, 5)], c)
    for a in (40, 65, 90, 115, 140):
        line(d, [(0, -0.6), (0.78 * math.cos(math.radians(a)), 0.78 * math.sin(math.radians(a)) - 0.15)], dark, 0.06)


def paw(d, c):
    ball(d, 0, -0.35, 0.5, c, 0.42)
    for x, y in ((-0.62, 0.15), (-0.24, 0.55), (0.24, 0.55), (0.62, 0.15)):
        ball(d, x, y, 0.2, c, 0.26)


def gear(d, c):
    poly(d, [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for i in range(8) for a, r in ((i * 45 - 13, 0.68), (i * 45 - 9, 0.95), (i * 45 + 9, 0.95), (i * 45 + 13, 0.68))], c)
    ball(d, 0, 0, 0.3, (0, 0, 0, 0))


def melon(d):
    for r, c in ((0.98, "#3f9b46"), (0.84, "#d8f0b0"), (0.74, "#f4505c")):
        poly(d, [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)) + 0.5) for a in range(180, 361, 6)], c)
    for x, y in ((-0.35, 0.25), (0, 0.0), (0.35, 0.25)):
        ball(d, x, y, 0.07, "#3b2b2b", 0.11)


def balloon(d, c):
    line(d, [(0, -0.4), (0.08, -0.7), (-0.05, -0.95)], "#7b8794", 0.07)
    ball(d, 0, 0.25, 0.58, c, 0.7)
    poly(d, [(-0.14, -0.55), (0.14, -0.55), (0, -0.38)], c)
    ball(d, -0.2, 0.5, 0.13, "#ffffffb0", 0.18)


def flask(d, glass, juice):
    poly(d, [(-0.2, 0.9), (0.2, 0.9), (0.2, 0.25), (0.8, -0.8), (-0.8, -0.8), (-0.2, 0.25)], glass)
    poly(d, [(-0.4, -0.1), (0.4, -0.1), (0.72, -0.7), (-0.72, -0.7)], juice)
    ball(d, 0.1, -0.4, 0.12, "#ffffffc0")


def propeller(d, c, middle):
    for i in range(3):
        a = math.radians(90 + 120 * i)
        poly(d, [(0, 0)] + [(0.55 * math.cos(a) + 0.42 * math.cos(a) * math.cos(t) - 0.24 * math.sin(a) * math.sin(t), 0.55 * math.sin(a) + 0.42 * math.sin(a) * math.cos(t) + 0.24 * math.cos(a) * math.sin(t)) for t in [math.radians(k) for k in range(0, 360, 12)]], c)
    ball(d, 0, 0, 0.2, middle)


def butterfly(d, c, light):
    for s in (-1, 1):
        ball(d, s * 0.47, 0.36, 0.44, c)
        ball(d, s * 0.38, -0.42, 0.34, c)
        ball(d, s * 0.47, 0.36, 0.18, light)
    ball(d, 0, 0, 0.1, "#5b4a6b", 0.62)


def antlers(d, c, light):
    for s in (-1, 1):
        line(d, [(s * 0.12, -0.85), (s * 0.30, -0.35), (s * 0.70, -0.05), (s * 0.85, 0.40), (s * 0.72, 0.85)], c, 0.20)
        line(d, [(s * 0.42, -0.26), (s * 0.34, 0.25)], c, 0.17)
        line(d, [(s * 0.76, 0.05), (s * 0.52, 0.55)], c, 0.17)
    ball(d, 0, -0.80, 0.22, c)
    ball(d, 0.93, 0.02, 0.11, light, 0.17)


def ivy(d, c, dark):
    """A leaf of the elves."""
    q = [(0.62 * math.sin(math.pi * t) ** 0.8 * (1 - 0.35 * t), -0.62 + 1.55 * t) for t in [k / 20 for k in range(21)]]
    poly(d, q + [(-x, y) for x, y in reversed(q)], c)
    line(d, [(0, -0.95), (0, 0.55)], dark, 0.08)
    for y in (-0.25, 0.08):
        for s in (-1, 1):
            line(d, [(0, y), (s * 0.30, y + 0.24)], dark, 0.06)


def comet(d, c):
    for i, k in enumerate(("#f59fbb", "#f9dd8c", "#8fdcb6", "#93c4f3")):
        line(d, [(0.36 - 0.13 * i, 0.10 + 0.13 * i), (-0.52 - 0.10 * i, -0.78 + 0.10 * i)], k, 0.17)
    poly(d, [(0.30 + x * 0.72, 0.30 + y * 0.72) for x, y in ray(5, 0.98, 0.45)], c)

def halo_heart(d, ring, c):
    """A heart with little wings."""
    for s in (-1, 1):
        for i, (x, y, r) in enumerate(((0.50, 0.22, 0.26), (0.70, 0.36, 0.22), (0.84, 0.54, 0.16))):
            ball(d, s * x, y - 0.1, r + 0.05, "#b8c6e6")
        for x, y, r in ((0.50, 0.22, 0.26), (0.70, 0.36, 0.22), (0.84, 0.54, 0.16)):
            ball(d, s * x, y - 0.1, r, c)
    poly(d, [(0.030 * 16 * math.sin(t) ** 3, 0.034 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) - 0.08) for t in [math.radians(k) for k in range(0, 360, 10)]], ring)


def fish_shield(d, dark, light, gold):
    ball(d, 0, 0, 0.84, dark, 0.98)
    ball(d, 0, 0, 0.68, light, 0.82)
    ball(d, -0.10, 0, 0.40, gold, 0.25)
    poly(d, [(0.2, 0), (0.58, 0.28), (0.50, 0), (0.58, -0.28)], gold)
    ball(d, -0.32, 0.05, 0.06, "#5a3a10")


def pepper(d, c, green):
    """A chili pepper."""
    line = [(-0.52 + 1.25 * t, 0.42 - 1.15 * t ** 1.7, 0.27 * (1 - t) ** 0.7 + 0.03) for t in [k / 14 for k in range(15)]]
    for x, y, r in line:
        ball(d, x, y, r, c)
    ball(d, -0.56, 0.52, 0.22, green)
    poly(d, [(-0.62, 0.6), (-0.50, 0.6), (-0.60, 0.95), (-0.76, 0.92)], green)
    ball(d, -0.36, 0.38, 0.07, "#ffffffc0")


def bat(d, c, eye):
    for s in (-1, 1):
        poly(d, [(0, 0.05), (s * 0.35, 0.55), (s * 0.98, 0.62), (s * 0.86, -0.15), (s * 0.62, 0.08), (s * 0.45, -0.32), (s * 0.24, -0.08), (0, -0.45)], c)
        poly(d, [(s * 0.04, 0.3), (s * 0.24, 0.78), (s * 0.34, 0.2)], c)
    ball(d, 0, 0.1, 0.36, c)
    for s in (-1, 1):
        ball(d, s * 0.14, 0.16, 0.09, "#ffffff")
        ball(d, s * 0.14, 0.15, 0.045, "#2a2238")
    poly(d, [(-0.14, -0.02), (-0.04, -0.02), (-0.09, -0.15)], "#ffffff")
    poly(d, [(0.14, -0.02), (0.04, -0.02), (0.09, -0.15)], "#ffffff")


def longship(d, wood, red, light):
    poly(d, [(-0.95, -0.15), (-0.55, -0.72), (0.5, -0.72), (0.9, -0.1), (0.9, 0.35), (0.72, 0.35), (0.7, -0.15)], wood)
    ball(d, 0.8, 0.38, 0.17, wood)
    line(d, [(0, -0.2), (0, 0.9)], "#6b4226", 0.09)
    poly(d, [(-0.6, 0.8), (0.5, 0.8), (0.62, 0.08), (-0.72, 0.08)], light)
    for x in (-0.42, 0.02, 0.38):
        poly(d, [(x - 0.07, 0.8), (x + 0.09, 0.8), (x + 0.12, 0.08), (x - 0.1, 0.08)], red)
    for x in (-0.45, 0.0, 0.45):
        ball(d, x, -0.33, 0.17, light)
        ball(d, x, -0.33, 0.07, red)


def little_bee(d, c, dark, wing):
    ball(d, -0.2, 0.5, 0.3, wing, 0.42)
    ball(d, 0.25, 0.5, 0.28, wing, 0.4)
    ball(d, 0, -0.12, 0.82, c, 0.56)
    for x, h in ((-0.32, 0.5), (0.06, 0.55)):
        poly(d, [(x - 0.1, -0.12 + h), (x + 0.1, -0.12 + h), (x + 0.1, -0.12 - h), (x - 0.1, -0.12 - h)], dark)
    ball(d, 0.52, 0.02, 0.09, dark)
    line(d, [(0.5, 0.35), (0.62, 0.68)], dark, 0.07)
    ball(d, 0.64, 0.72, 0.09, dark)


def sock(d, c, stripe, heel):
    poly(d, [(-0.12, 0.72), (0.52, 0.72), (0.50, -0.30), (0.10, -0.80), (-0.60, -0.80), (-0.85, -0.55), (-0.70, -0.25), (-0.12, -0.05)], c)
    ball(d, -0.60, -0.52, 0.30, heel)
    ball(d, 0.30, -0.42, 0.24, heel)
    for y in (0.42, 0.12):
        poly(d, [(-0.12, y), (0.52, y), (0.51, y - 0.15), (-0.12, y - 0.15)], stripe)
    line(d, [(-0.12, 0.80), (0.52, 0.80)], heel, 0.20)


def banana(d, c, dark):
    q = [(0.02 + 0.80 * math.cos(math.radians(a)), 0.42 + 0.95 * math.sin(math.radians(a))) for a in range(185, 356, 10)]
    n = len(q) - 1
    poly(d, q + [(x * (0.62 + 0.38 * (2 * i / n - 1) ** 2), y * 0.45 + 0.24) for i, (x, y) in reversed(list(enumerate(q)))], c)
    line(d, [(0.80, 0.34), (0.86, 0.60)], dark, 0.15)
    ball(d, -0.78, 0.34, 0.09, dark)


def kitty_fish(d, c, stripe, pink):
    poly(d, [(-0.35, 0), (-0.98, 0.52), (-0.82, 0), (-0.98, -0.52)], stripe)
    ball(d, 0.12, -0.08, 0.66, c, 0.60)
    for x in (-0.22, 0.44):
        poly(d, [(x - 0.22, 0.30), (x, 0.92), (x + 0.24, 0.30)], c)
        poly(d, [(x - 0.09, 0.42), (x, 0.70), (x + 0.10, 0.42)], pink)
    for x in (-0.10, 0.38):
        ball(d, x, 0.05, 0.09, "#4a2c1a")
    ball(d, 0.14, -0.16, 0.08, pink)
    for s in (-1, 1):
        line(d, [(0.14 + s * 0.24, -0.20), (0.14 + s * 0.58, -0.14)], "#ffffff", 0.05)


def ribbon(d, c, dark):
    for s in (-1, 1):
        poly(d, [(0, 0.12), (s * 0.55, 0.68), (s * 0.95, 0.52), (s * 0.95, -0.18), (s * 0.60, -0.34), (0, 0.02)], c)
        poly(d, [(s * 0.12, 0.05), (s * 0.70, 0.30), (s * 0.60, -0.10)], dark)
        poly(d, [(0, 0), (s * 0.55, -0.88), (s * 0.18, -0.72)], c)
    ball(d, 0, 0.08, 0.20, dark)


def spell(d, dark, c, light):
    ball(d, 0, 0, 0.92, dark)
    ball(d, 0.34, 0.14, 0.76, "#00000000")
    poly(d, [(0.34 + 0.46 * x, 0.02 + 0.46 * y) for x, y in ray(4, 1.0, 0.34)], c)
    ball(d, 0.34, 0.02, 0.12, light)
    ball(d, 0.72, 0.58, 0.10, c)
    ball(d, 0.62, -0.62, 0.08, c)


def dumpling(d, c, dark):
    q = [(0.94 * math.cos(math.radians(a)), -0.42 + 1.02 * math.sin(math.radians(a))) for a in range(0, 181, 10)]
    poly(d, q + [(-0.6, -0.62), (0.6, -0.62)], dark)
    poly(d, [(x * 0.80, y * 0.80 - 0.10) for x, y in q] + [(-0.5, -0.56), (0.5, -0.56)], c)
    for a in range(20, 170, 26):
        x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
        line(d, [(0.62 * x, -0.42 + 0.66 * y), (0.84 * x, -0.42 + 0.90 * y)], dark, 0.07)


def dumbbell(d, c, metal, light):
    line(d, [(-0.5, 0), (0.5, 0)], metal, 0.20)
    for s in (-1, 1):
        for x, h in ((0.46, 0.62), (0.74, 0.42)):
            poly(d, [(s * (x - 0.13), h), (s * (x + 0.13), h), (s * (x + 0.13), -h), (s * (x - 0.13), -h)], c)
        line(d, [(s * 0.46, 0.45), (s * 0.46, 0.15)], light, 0.07)


def tennis(d, c, light):
    ball(d, 0, 0, 0.86, c)
    for s in (-1, 1):
        d.arc([*p([(s * 1.05 - 0.75, 0.75)])[0], *p([(s * 1.05 + 0.75, -0.75)])[0]], 118 if s > 0 else -62, 242 if s > 0 else 62, fill=light, width=16)


def bone(d, c, light):
    turn = lambda x, y: (x * 0.8 - y * 0.6, x * 0.6 + y * 0.8)
    line(d, [turn(-0.5, 0), turn(0.5, 0)], c, 0.34)
    for s in (-1, 1):
        for up in (-1, 1):
            ball(d, *turn(s * 0.62, up * 0.20), 0.27, c)
    line(d, [turn(-0.35, 0.05), turn(0.30, 0.05)], light, 0.08)


TRACKS = {
    "kaniek": (heart, "#ef4456"), "emperor": (gem, "#3d64c8", "#86a6f2"), "rockhopper": (bolt, "#ffb81f"), "chick": (feather, "#a9a3a0"),
    "blue": (bubbles, "#6db9f5"), "gentoo": (foot, "#f28a2e"), "chubby": (cookie, "#d99a55", "#6b3f2a"), "adelie": (fish, "#4d93c9"),
    "chef": (cookie, "#f3bd5c", "#e24a4a"), "sleepy": (moon, "#8f86d8"), "goofy": (swirl, "#e86fa8"), "propeller": (propeller, "#2fa3a4", "#f2c23a"),
    "beanie": (flake, "#2b8fb0"), "hawaii": (flower, "#f2589a", "#ffd84d"), "firefighter": (drop, "#3c9be8"), "diver": (shell, "#f7a08c", "#d8705f"),
    "dino": (lambda d, c: foot(d, c, True), "#5fa53f"), "watermelon": (melon,), "bottle": (drop, "#2fb8a0"),
    "pirate": (anchor, "#3b4a66"), "astronaut": (star, "#f5b52a"), "ninja": (lambda d, c: star(d, c, 4, 0.3), "#59647a"),
    "wizard": (lambda d, c: star(d, c, 4, 0.36), "#9a5be0"), "hero": (shield, "#dc3d46", "#ffd84d"), "alchemist": (flask, "#bfe3ee", "#58c45c"),
    "husky": (paw, "#5d7fa3"), "rich": (coin, "#ffcf4a", "#d9922a"),
    "ice": (flake, "#55cdf0"), "rainbow": (rainbow,), "gold": (star, "#e0a020"), "lava": (flame, "#ee5a24", "#ffd03b"), "robot": (gear, "#8795a8"),
    "olek": (balloon, "#f0554f"), "king": (crown, "#f0b429", "#d63a55"), "dragon": (flame, "#3f9f5c", "#c9f06a"), "ola": (butterfly, "#b57be8", "#ffe08a"),
    "daniel": (antlers, "#9a6438", "#5fa53f"), "krzychu": (ivy, "#4f9a4a", "#2f6b42"), "unicorn": (comet, "#ffc93c"),
    "angel": (halo_heart, "#f3b53a", "#ffffff"), "devil": (pepper, "#e33428", "#4f9a3f"), "knight": (fish_shield, "#7d8aa0", "#c3ccda", "#f2bd3c"),
    "vampire": (bat, "#4b3f78", "#e34a55"), "viking": (longship, "#9a5f34", "#e6584a", "#fff3dc"), "bee": (little_bee, "#ffc93b", "#3a312e", "#cfeaff"),
    "fijap": (sock, "#ffd34d", "#e8524a", "#3f8fd0"), "banana": (banana, "#f7c928", "#7a5230"), "catfish": (kitty_fish, "#f58a2c", "#d8651c", "#ff9db4"),
    "domka": (ribbon, "#f5709f", "#cf4679"), "gocha": (spell, "#4a3578", "#a65cf0", "#f3e4ff"), "kacha": (dumpling, "#f6dfae", "#cf9f5c"),
    "waldek": (dumbbell, "#3b4663", "#9fabbf", "#8f9dbd"), "tofina": (tennis, "#9ecb32", "#f7fbe6"), "pug": (bone, "#c79a68", "#f6e4cc"),
}

if __name__ == "__main__":
    with open(os.path.join(ROOT, "scripts/core/catalog.gd")) as f:
        order = re.findall(r'"(\w+)": (?:COMMON|RARE|EPIC|LEGENDARY|COSMIC)', f.read().split("const STARTERS")[0])
    rows = math.ceil(len(order) / COLUMNS)
    sheet = Image.new("RGBA", (CELL * COLUMNS, CELL * rows))
    for i, species in enumerate(order):
        cell = Image.new("RGBA", (BIG, BIG), (255, 255, 255, 0))
        draw, *colors = TRACKS[species]
        draw(ImageDraw.Draw(cell), *colors)
        sheet.paste(cell.resize((CELL, CELL), Image.LANCZOS), (i % COLUMNS * CELL, i // COLUMNS * CELL))
    sheet.save(os.path.join(ROOT, "assets/ui/tracks.png"))
    print(len(order), "tracks")
