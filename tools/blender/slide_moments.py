"""Parts of the great moments of the belly slide (assets/models/slide_moments.glb; docs/references/slide_moments.jpg and slide_moments_2.jpg):
Stump (a foot of ice with snow, holds a loop on its left), Flag, HoopA and HoopB (hoops of the tunnel with gems, the origin in their middle),
Tower (one metre high, the game stretches it), CloudA and CloudB, Rainbow, BlackHole, Rift (radius 1), and what shoots into the sky: Gun*
(the penguin comes in from -Y on the ground and flies out of the muzzle at y = 3.75, z = 9; see moments/cannon.gd).
Blender axes: Z up, the penguin comes from -Y. Usage: tools/blender/build.sh slide_moments.py"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from site_clay import SNOW, TAU, Clay, made, reset  # noqa: E402

R = 3.95


def stump():
    c = Clay()
    rows = [(0.0, 1.55, "#5fb4dd"), (0.9, 1.18, "#7ccaea"), (2.0, 0.86, "#9adcf2"), (3.1, 0.58, "#bdeaf8"), (3.9, 0.34, "#d8f4fc")]
    ring = []
    for i, (z, r, color) in enumerate(rows):
        row = []
        for k in range(7):
            a = TAU * k / 7 + i * 0.22
            far = r * (1 + 0.16 * math.sin(k * 2.7 + i * 1.3))
            row.append((far * math.cos(a) - 0.22 * z, far * math.sin(a) * 1.25, z + 0.12 * math.sin(k * 1.9 + i)))
        ring.append((row, color))
    for (a, ca), (b, _) in zip(ring, ring[1:]):
        for k in range(7):
            j = (k + 1) % 7
            shade = shapes_mix(ca, "#ffffff", 0.10 + 0.16 * (k % 3))
            c.face([a[k], a[j], b[j], b[k]], shade, out=(math.cos(TAU * (k + 0.5) / 7), math.sin(TAU * (k + 0.5) / 7), 0.2))
    c.face(ring[-1][0], "#e8f9ff", out=(0, 0, 1))
    c.snow((-0.86, 0, 3.78), (1.0, 1.0, 0.50), seed=1.0)
    for x, y, r in ((1.45, -0.7, 0.75), (0.5, -1.75, 0.70), (1.1, 1.3, 0.8), (-0.9, 1.55, 0.6), (-1.1, -1.4, 0.62)):
        c.ball((x, y, 0.12), (r * 1.3, r * 1.2, r * 0.62), SNOW, around=12, rings=6)
    made("Stump", [c.part()])


def shapes_mix(a, b, t):
    pa, pb = ([int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in (a, b))
    return "#" + "".join("%02x" % round(p + (q - p) * t) for p, q in zip(pa, pb))


def flag():
    c = Clay()
    c.stick((0, 0, -0.5), (0, 0, 2.05), 0.05, "#a5713f", around=6)
    c.ball((0, 0, 2.10), (0.10, 0.10, 0.10), "#ffcf45", around=8, rings=5)
    rows = 6
    for face in (-1, 1):
        for i in range(rows):
            q = []
            for k in (i, i + 1):
                t = k / rows
                y = 0.10 * math.sin(t * 5.0) * t
                half = 0.34 * (1 - t) + 0.02
                q.append(((0.05 + t * 0.95, y + face * 0.012, 1.66 - half), (0.05 + t * 0.95, y + face * 0.012, 1.66 + half)))
            c.face([q[0][0], q[1][0], q[1][1], q[0][1]], "#f0524a" if i % 2 else "#ff6d5e", out=(0, face, 0))
    c.ball((0, 0, 0.02), (0.34, 0.34, 0.16), SNOW, around=10, rings=5)
    made("Flag", [c.part()])


def hoop(name, colors, shift):
    c = Clay()
    low = math.radians(-62)
    many = 26
    line = [(R * math.cos(low + (math.pi - 2 * low) * k / many), 0, R * math.sin(low + (math.pi - 2 * low) * k / many)) for k in range(many + 1)]
    c.tube(line, 0.20, "#bfeefc", around=7, wide=1.0)
    c.tube([(x * 0.925, -0.13, z * 0.925) for x, _, z in line], 0.055, "#ffffff", around=5, kind="glow")
    n = 7
    for k in range(n):
        a = math.pi * (k + 0.5 + shift) / n - 0.0
        color = colors[k % len(colors)]
        gem(c, (R - 0.28) * math.cos(a), (R - 0.28) * math.sin(a), a, color)
    made(name, [c.part()])


def gem(c, x, z, a, color):
    """A cut stone that looks to the penguin and shines by itself."""
    size = 0.36
    out = [(size * math.cos(TAU * k / 6) * 0.86, size * math.sin(TAU * k / 6)) for k in range(6)]
    turn = a - math.pi / 2
    def at(p, y):
        return (x + p[0] * math.cos(turn) - p[1] * math.sin(turn), y, z + p[0] * math.sin(turn) + p[1] * math.cos(turn))
    inner = [(p[0] * 0.52, p[1] * 0.52) for p in out]
    for k in range(6):
        j = (k + 1) % 6
        c.face([at(out[k], -0.05), at(out[j], -0.05), at(inner[j], -0.30), at(inner[k], -0.30)], shapes_mix(color, "#ffffff", (0.0, 0.18, 0.42, 0.55, 0.30, 0.10)[k]), out=(0, -1, 0), kind="glow")
        c.face([at(out[k], -0.05), at(out[j], -0.05), at((0, 0), 0.22)], color, out=(0, 1, 0), kind="glow")
    c.face([at(p, -0.30) for p in inner], shapes_mix(color, "#ffffff", 0.66), out=(0, -1, 0), kind="glow")


def tower():
    """Nearly white: every climate gives it a colour of its own."""
    c = Clay()
    rows = [(0.0, 1.30), (0.08, 1.12), (0.30, 0.92), (0.55, 0.80), (0.80, 0.80), (0.95, 0.98), (1.0, 1.15)]
    for (z0, r0), (z1, r1) in zip(rows, rows[1:]):
        for k in range(8):
            a, b = TAU * k / 8, TAU * (k + 1) / 8
            shade = shapes_mix("#c6d6e4", "#ffffff", 0.15 + 0.20 * (k % 3) + 0.25 * z0)
            c.face([(r0 * math.cos(a), r0 * math.sin(a), z0), (r0 * math.cos(b), r0 * math.sin(b), z0), (r1 * math.cos(b), r1 * math.sin(b), z1), (r1 * math.cos(a), r1 * math.sin(a), z1)],
                   shade, out=(math.cos((a + b) / 2), math.sin((a + b) / 2), 0))
    c.face([(1.15 * math.cos(TAU * k / 8), 1.15 * math.sin(TAU * k / 8), 1.0) for k in range(8)], "#ffffff", out=(0, 0, 1))
    made("Tower", [c.part()])


def cloud(name, lumps):
    c = Clay()
    for x, y, z, r in lumps:
        c.ball((x, y, z), (r, r * 0.92, r * 0.74), lambda i, k: ("#cfe0f2", "#dfeaf7", "#eef5fc", "#fbfdff", "#ffffff", "#ffffff")[min(i, 5)], around=11, rings=6, kind="glow")
    made(name, [c.part()])


def rainbow():
    c = Clay()
    colors = ["#ff5a5a", "#ff9d3c", "#ffe14d", "#5fd86a", "#4bb8ff", "#a77bff"]
    many = 30
    for face in (-1, 1):
        for n, color in enumerate(colors):
            r0, r1 = 13.0 - n * 0.62, 13.0 - (n + 1) * 0.62
            for k in range(many):
                a, b = math.pi * k / many, math.pi * (k + 1) / many
                c.face([(r * math.cos(t), 0.12 * face, r * math.sin(t)) for r, t in ((r0, a), (r0, b), (r1, b), (r1, a))], color, out=(0, face, 0), kind="glow")
    for side in (-1, 1):
        for x, y, z, r in ((0, 0, 0, 2.3), (-1.9, -0.4, -0.3, 1.6), (1.9, 0.2, -0.3, 1.7), (0.7, -1.3, -0.5, 1.4), (0.3, 0.3, 1.2, 1.4)):
            c.ball((side * 11.2 + x, y, z), (r, r * 0.9, r * 0.74), SNOW, around=12, rings=6)
    made("Rainbow", [c.part()])


def black_hole():
    """Lies flat: arms of light that wind into a black middle."""
    c = Clay()
    rings, around = 12, 48
    def color(i, k):
        t = i / rings
        if t < 0.22:
            return "#07030f"
        arm = 0.5 + 0.5 * math.sin(3 * TAU * k / around + t * 13.0)
        glow = shapes_mix("#ff9a3d", "#8b4dff", smooth_(0.25, 0.8, t))
        base = shapes_mix("#fff3c4", "#1c1040", smooth_(0.22, 0.45, t))
        return shapes_mix(base, glow, arm * (1 - smooth_(0.75, 1.0, t)))
    for i in range(rings):
        r0, r1 = i / rings, (i + 1) / rings
        for k in range(around):
            a, b = TAU * k / around, TAU * (k + 1) / around
            dip = lambda r: -0.22 * (1 - r) ** 2
            points = [(r * math.cos(t), r * math.sin(t), dip(r)) for r, t in ((r0, a), (r1, a), (r1, b), (r0, b))]
            cs = [color(i, k), color(i + 1, k), color(i + 1, k + 1), color(i, k + 1)]
            if i == 0:
                points, cs = points[1:], cs[1:]
            c.face(points, cs, out=(0, 0, 1), kind="glow")
    made("BlackHole", [c.part()])


def smooth_(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def rift():
    """A deep place in a floor, seen from high above; grey, the climate gives it a colour."""
    c = Clay()
    around = 40
    edge = [1.0 + 0.10 * math.sin(5 * TAU * k / around) + 0.06 * math.sin(11 * TAU * k / around + 1) for k in range(around)]
    rows = [(1.0, "#ffffff"), (0.93, "#ffffff"), (0.90, "#8a8a8a"), (0.72, "#5c5c5c"), (0.70, "#3f3f3f"), (0.48, "#2b2b2b"), (0.46, "#191919"), (0.0, "#0c0c0c")]
    for (r0, a_), (r1, b_) in zip(rows, rows[1:]):
        for k in range(around):
            j = (k + 1) % around
            p = lambda r, n: (r * edge[n] * math.cos(TAU * n / around), r * edge[n] * math.sin(TAU * n / around), 0)
            points, cs = [p(r0, k), p(r0, j), p(r1, j), p(r1, k)], [a_, a_, b_, b_]
            if r1 == 0.0:
                points, cs = points[:3], cs[:3]
            c.face(points, cs, out=(0, 0, 1), kind="glow")
    made("Rift", [c.part()])


LEAN = math.radians(30)


def star(c, x, y, z, size, color, side):
    """On the side of the barrel."""
    out = []
    for k in range(10):
        r = size if k % 2 == 0 else size * 0.46
        a = TAU * k / 10 + 0.3
        out.append((r * math.cos(a), r * math.sin(a)))
    for k in range(10):
        j = (k + 1) % 10
        c.face([(x + side * 0.10, y, z), (x, y + out[k][0], z + out[k][1]), (x, y + out[j][0], z + out[j][1])], color if k % 2 else shapes_mix(color, "#ffffff", 0.35), out=(side, 0, 0))


def gun(name, body, bands, trim, stars, base, snow=True, more=None):
    c = Clay()
    old = c.m
    c.at((0, -1.15, 0.5), (-LEAN, 0, 0))
    strip = [bands[0], bands[0], bands[1], body, body, body, bands[1], bands[0], bands[0], trim, trim]
    c.lathe([(0.0, -0.9), (1.35, -0.6), (2.05, 0.3), (2.25, 1.4), (2.22, 1.9), (2.02, 4.2), (1.92, 6.6), (1.90, 7.1), (1.88, 8.3), (2.25, 8.4), (2.30, 9.1), (1.72, 9.15)], strip, around=20, caps=False)
    c.lathe([(1.72, 9.15), (1.60, 7.4), (0.0, 7.3)], ["#2b2338", "#15101f"], around=20, caps=False)
    c.ball((0, 0, -1.2), 0.62, trim, around=12, rings=7)
    for side in (-1, 1):
        for k, (y, z, r) in enumerate(((0.2, 3.0, 0.52), (-0.5, 4.5, 0.40), (0.4, 5.6, 0.46))):
            star(c, side * (math.sqrt(max(0.1, 2.07 ** 2 - y * y)) - 0.02), y, z, r, stars[k % len(stars)], side)
    c.m = old
    for side in (-1, 1):  # the cheeks that hold it
        pts = [(-2.6, -0.4), (2.6, -0.4), (2.2, 1.2), (1.1, 3.3), (0.2, 3.7), (-0.8, 3.2), (-2.2, 1.0)]
        xs = (side * 2.25, side * 2.85)
        for x, out in ((xs[0], -side), (xs[1], side)):
            c.face([(x, y, z) for y, z in pts], base, out=(out, 0, 0))
        for (ya, za), (yb, zb) in zip(pts, pts[1:] + pts[:1]):
            c.face([(xs[0], ya, za), (xs[0], yb, zb), (xs[1], yb, zb), (xs[1], ya, za)], shapes_mix(base, "#ffffff", 0.3), out=(0, ya + yb, 3.0))
        c.ball((side * 2.9, 0.2, 2.6), (0.24, 0.62, 0.62), trim, around=12, rings=6)
    # the way in: a dark round door with a frame
    ring = [(1.75 * math.cos(math.pi * k / 14), -2.75, 0.15 + 2.0 * math.sin(math.pi * k / 14)) for k in range(15)]
    c.tube(ring, 0.30, trim, around=8)
    c.face([(x, y + 0.1, z) for x, y, z in ring], "#1b1428", out=(0, -1, 0))
    # the hood from the door to the barrel
    for k in range(14):
        a, b = ring[k], ring[k + 1]
        c.face([a, b, (b[0] * 1.15, -0.6, b[2] * 1.05), (a[0] * 1.15, -0.6, a[2] * 1.05)], shapes_mix(body, "#ffffff", 0.15), out=(a[0] + b[0], 0, a[2] + b[2]))
    if snow:
        for x, y, r in ((2.7, -2.3, 0.9), (-2.8, -2.0, 1.0), (3.0, 2.1, 1.1), (-3.0, 2.2, 0.9)):
            c.ball((x, y, 0.0), (r * 1.3, r * 1.2, r * 0.6), SNOW, around=12, rings=6)
        c.snow((0, 0.05, 4.2), (1.25, 0.9, 0.4), seed=2.0)
    if more:
        more(c)
    made(name, [c.part()])


def pumpkins(c):
    for x, y, r in ((3.3, -2.4, 0.95), (-3.4, -2.2, 1.15), (3.4, 2.4, 1.2), (-3.4, 2.3, 0.9)):
        c.ball((x, y, r * 0.65), (r, r, r * 0.82), lambda i, k: "#f58a24" if k % 2 else "#ff9f36", around=14, rings=7)
        c.stick((x, y, r * 1.3), (x + 0.1, y, r * 1.75), 0.14, "#5d8a3a")
        for side in (-1, 1):
            c.face([(x + side * r * 0.42 - 0.16, y - r * 0.98, r * 0.7), (x + side * r * 0.42 + 0.16, y - r * 0.98, r * 0.7), (x + side * r * 0.42, y - r * 0.92, r * 1.02)], "#fff08a", out=(0, -1, 0), kind="glow")
        c.face([(x + 0.5 * r * math.cos(t), y - r * 1.0, r * (0.52 + 0.24 * math.sin(t))) for t in (math.pi, math.pi * 1.25, math.pi * 1.5, math.pi * 1.75, TAU)], "#fff08a", out=(0, -1, 0), kind="glow")


def pearls(c):
    for x, y, r, color in ((3.2, -2.2, 0.7, "#ffd9ec"), (-3.3, -2.0, 0.85, "#d8f6ff"), (3.3, 2.2, 0.9, "#ffe9b8"), (-3.3, 2.3, 0.65, "#ffd9ec")):
        c.ball((x, y, r * 0.8), r, color, around=14, rings=8)
        for k in range(5):
            a = TAU * k / 5 + x
            c.tube([(x + math.cos(a) * r, y + math.sin(a) * r, 0), (x + math.cos(a) * r * 1.5, y + math.sin(a) * r * 1.5, r * 0.9), (x + math.cos(a) * r * 1.4, y + math.sin(a) * r * 1.4, r * 1.7)], [0.16, 0.13, 0.05], "#ff7fa8" if k % 2 else "#ff9d6b", around=6)


def lollies(c):
    for x, y, h, color in ((3.4, -2.2, 3.2, "#ff6fa8"), (-3.5, -2.0, 3.9, "#57c8ff"), (3.5, 2.4, 4.4, "#8be06a"), (-3.5, 2.4, 3.0, "#ffc83a")):
        c.stick((x, y, -0.3), (x, y, h), 0.09, "#ffffff")
        c.ball((x, y, h), (0.75, 0.24, 0.75), lambda i, k: color if (k + i) % 2 else "#ffffff", around=12, rings=6)


def fins(c):
    old = c.m
    c.at((0, -1.15, 0.5), (-LEAN, 0, 0))
    for k in range(4):
        a = TAU * k / 4 + TAU / 8
        d = (math.cos(a), math.sin(a))
        for s in (-1, 1):
            n = (-d[1] * s * 0.1, d[0] * s * 0.1)
            c.face([(d[0] * r + n[0], d[1] * r + n[1], z) for r, z in ((2.0, 0.6), (3.3, -0.4), (3.4, 1.0), (2.1, 3.2))], "#ff5a4d", out=(n[0], n[1], 0))
        c.tube([(d[0] * r, d[1] * r, z) for r, z in ((3.3, -0.4), (3.4, 1.0), (2.1, 3.2))], 0.12, "#ffffff", around=6)
    c.m = old


def volcano():
    """A little volcano that leans forwards: a cave in front, the crater where the muzzle of the others is."""
    c = Clay()
    rows = [(0.0, 6.6, 1.6), (1.6, 5.3, 1.9), (3.4, 4.2, 2.3), (5.4, 3.2, 2.8), (7.4, 2.5, 3.3), (8.9, 2.25, 3.75)]
    around = 18
    def p(i, k):
        z, r, y = rows[i]
        a = TAU * k / around
        far = r * (1 + 0.09 * math.sin(3 * a + i * 1.3) + 0.05 * math.sin(7 * a + i))
        return (far * math.cos(a), y + far * math.sin(a), z + (0.25 * math.sin(k * 2.1) if i == 5 else 0) - (0.5 if i == 0 else 0))
    tones = ["#7a5a48", "#6d4d40", "#634338", "#583a33", "#4c302d"]
    for i in range(5):
        for k in range(around):
            j = (k + 1) % around
            a = TAU * (k + 0.5) / around
            lava = i >= 1 and k in (3, 9, 14) or i >= 3 and k in (6, 12, 1)
            c.face([p(i, k), p(i, j), p(i + 1, j), p(i + 1, k)], ("#ff8a2a" if i % 2 else "#ffb43c") if lava else shapes_mix(tones[i], "#ffffff", 0.07 * (k % 3)), out=(math.cos(a), math.sin(a), 0.4), kind="glow" if lava else "soft")
    for k in range(around):
        j = (k + 1) % around
        a, b = p(5, k), p(5, j)
        c.face([a, b, (b[0] * 0.7, 3.75 + (b[1] - 3.75) * 0.7, 8.2), (a[0] * 0.7, 3.75 + (a[1] - 3.75) * 0.7, 8.2)], "#ff9a30", out=(-a[0], 3.75 - a[1], 0.6), kind="glow")
        c.face([(b[0] * 0.7, 3.75 + (b[1] - 3.75) * 0.7, 8.2), (a[0] * 0.7, 3.75 + (a[1] - 3.75) * 0.7, 8.2), (0, 3.75, 8.0)], "#ffe06a", out=(0, 0, 1), kind="glow")
    ring = [(1.9 * math.cos(math.pi * k / 12), -4.6, 0.1 + 2.5 * math.sin(math.pi * k / 12)) for k in range(13)]
    c.tube(ring, [0.55 + 0.12 * math.sin(k * 2.2) for k in range(13)], "#8a6a55", around=7)
    c.face([(x, y + 0.2, z) for x, y, z in ring], "#2a1512", out=(0, -1, 0))
    for k in range(12):
        a, b = ring[k], ring[k + 1]
        c.face([a, b, (b[0] * 1.2, -1.0, b[2] * 1.3), (a[0] * 1.2, -1.0, a[2] * 1.3)], "#6d4d40", out=(a[0] + b[0], 0, a[2] + b[2]))
    made("GunDino", [c.part()])


reset()
tower()
cloud("CloudA", [(0, 0, 0, 1.25), (-1.25, 0.2, -0.15, 0.90), (1.25, -0.1, -0.12, 0.95), (0.45, -0.65, -0.2, 0.8), (-0.4, 0.4, 0.35, 0.85)])
cloud("CloudB", [(0, 0, 0, 1.6), (-1.7, 0.3, -0.25, 1.15), (1.6, 0.1, -0.2, 1.25), (0.6, 0.2, 0.7, 1.1), (-0.7, -0.6, -0.1, 1.1), (2.6, 0.0, -0.45, 0.75), (-2.7, 0.0, -0.5, 0.7)])
rainbow()
black_hole()
rift()
gun("Gun", "#5db9ea", ("#3f8fd0", "#ffd24a"), "#f0524a", ["#ffd24a", "#ff6fa0", "#7ee06a"], "#4f9fdc")
gun("GunPirate", "#4b4f63", ("#363a4c", "#ffcf4a"), "#ffcf4a", ["#ffcf4a", "#ffffff"], "#9a6238", snow=False)
gun("GunCandy", "#ff9ec8", ("#ffffff", "#ff5f9e"), "#ff5f9e", ["#ffffff", "#8be0ff", "#ffe36a"], "#a8683e", snow=False, more=lollies)
gun("GunToys", "#4fb3ff", ("#ff5a4d", "#ffd23c"), "#ffd23c", ["#ffffff", "#ffd23c", "#8be36b"], "#e8483c", snow=False)
gun("GunGhosts", "#6a4aa8", ("#4a3180", "#ff9a30"), "#ff9a30", ["#fff08a", "#9fe8ff"], "#5a5470", snow=False, more=pumpkins)
gun("GunSpace", "#f2f5fb", ("#cfd8ea", "#ff5a4d"), "#38c8ff", ["#ffd23c", "#38c8ff"], "#7a86b0", snow=False, more=fins)
gun("GunReef", "#36c5c0", ("#1f9aa8", "#ffb8d4"), "#ff8fb8", ["#fff3b0", "#ffb8d4"], "#c98a5a", snow=False, more=pearls)
volcano()
stump()
flag()
hoop("HoopA", ["#ff5fa8", "#ffc83a", "#5ee06a", "#38c8ff", "#b06bff"], 0.0)
hoop("HoopB", ["#38c8ff", "#b06bff", "#ff7a4a", "#5ee06a", "#ffc83a"], 0.0)
shapes.export("slide_moments")
