"""Things to play with on the building site (docs/references/site_fun.jpg): assets/models/site/f_{barrel,rocket,box,button,ramp,jump,trampoline,cushion,ball,domino}.glb.
Everything stands on the ground with its middle in the origin (the ball: its middle is the origin); ramps go up towards -Y, the way the machine drives.
Their sizes belong to SiteToys.KINDS (scripts/world/site/site_toys.gd).
Usage: tools/blender/build.sh "site_fun.py [id ...]" """
import math
import os
import sys

import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_clay import TAU, Clay, build, disc, made, mix, rect, smooth  # noqa: E402

RED, RED_DARK, RED_LIGHT = "#de3b36", "#a92431", "#f4695a"
GOLD, GOLD_DARK, GOLD_LIGHT = "#f8bb33", "#cf8b1a", "#ffe07a"
WOOD, WOOD_DARK, WOOD_LIGHT = "#bb7f45", "#83502b", "#d9a466"
STEEL, STEEL_DARK, STEEL_LIGHT = "#97a1af", "#5b6576", "#d3dae4"
BLUE, BLUE_DARK, BLUE_LIGHT = "#3f93d8", "#2466a5", "#7cc0f0"
ORANGE, ORANGE_LIGHT = "#f58a2e", "#ffab55"
CREAM, CREAM_DARK = "#fbf0d8", "#dcc79c"
WHITE = "#fffaf0"
ROPE, ROPE_DARK = "#e2bf8a", "#b98d55"


def day(p, n, c):
    return mix(mix(c, "#4a2f5a", 0.18 * max(0.0, -n.z)), "#fff6e0", 0.12 * max(0.0, n.z))


def star(c, at, z, r, colors=(GOLD_LIGHT, GOLD), tip=0.0, kind="shine"):
    """A star lying on a surface: at = its middle, z = where it looks."""
    z = Vector(z).normalized()
    x = Vector((0, 0, 1)).cross(z).normalized()
    y = z.cross(x)
    ring = [Vector(at) + (x * math.cos(a) + y * math.sin(a)) * r * (1 if i % 2 == 0 else 0.46) for i, a in enumerate(math.pi / 2 + tip + TAU * k / 10 for k in range(10))]
    for i in range(10):
        c.face([Vector(at) + z * 0.05 * r * 4, ring[i], ring[(i + 1) % 10]], [colors[0], colors[1], colors[1]], [z] * 3, kind=kind)


def fuse(c, at, high, bend, size=0.045):
    x, y, z = at
    c.tube([(x, y, z), (x - 0.02 * bend, y, z + high * 0.5), (x + 0.10 * bend, y, z + high * 0.85), (x + 0.26 * bend, y, z + high)], size, [ROPE, ROPE_DARK] * 2, 6, steps=3)
    for a in (-0.7, 0.0, 0.7):
        c.stick((x + 0.25 * bend, y, z + high), (x + 0.36 * bend, y + 0.10 * a, z + high + 0.04 + 0.05 * abs(a)), size * 0.45, "#f3dcae", 4, 0.006)


def f_barrel():
    """Radius 0.66 m, 1.4 m high without its fuse."""
    c = Clay(day)
    n, h = 20, 1.4

    def r(z):
        t = z / h * 2 - 1
        return 0.67 - 0.13 * t * t
    rows = [0.04, 0.22, 0.36, 0.70, 1.04, 1.18, 1.36]
    stave = lambda i, k: mix(RED, RED_DARK, 0.30) if k % 4 == 0 else RED if k % 4 < 3 else RED_LIGHT  # noqa: E731
    c.lathe([(r(0) - 0.03, 0.0)] + [(r(z), z) for z in rows] + [(r(h) - 0.03, h), (r(h) - 0.10, h), (r(h) - 0.12, h - 0.07)], [RED_DARK] + [stave] * 6 + [RED_LIGHT, RED_LIGHT, RED_DARK], n, caps=False, kind="shine")
    c.lathe([(r(h) - 0.12, h - 0.07), (0.0, h - 0.07)], WOOD_LIGHT, n, caps=False)
    for x in (-0.2, 0.0, 0.2):
        c.box((x, 0, h - 0.065), (0.02, 0.8, 0.012), WOOD, 0.0)
    for z in (0.29, 1.11):
        a, b = z - 0.075, z + 0.075
        c.lathe([(r(a), a), (r(a) + 0.045, a + 0.02), (r(b) + 0.045, b - 0.02), (r(b), b)], [GOLD_DARK, GOLD, GOLD_LIGHT], n, caps=False, kind="shine")
    for k in range(6):
        a = TAU * k / 6 - math.pi / 2
        way = Vector((math.cos(a), math.sin(a), 0))
        star(c, way * (r(0.70) + 0.01) + Vector((0, 0, 0.70)), way, 0.235)
    fuse(c, (0, 0, h - 0.07), 0.52, 1.0, 0.055)
    made("Barrel", [c.part()])


def f_rocket():
    """Its stand 1.6 x 2.2 m; the rocket is a node of its own, 2.9 m long, its origin in its middle, it looks to -Y and 33 degrees up when it stands."""
    c = Clay(day)
    for s in (-1, 1):
        c.box((s * 0.55, 0.15, 0.09), (0.18, 2.3, 0.18), WOOD, 0.03, WOOD_LIGHT)
        c.box((s * 0.55, -0.42, 0.72), (0.15, 0.17, 1.30), WOOD, 0.03, WOOD_LIGHT, turn=(0.22, 0, 0))
        c.box((s * 0.55, 0.05, 0.60), (0.13, 0.15, 1.18), WOOD_DARK, 0.03, WOOD, turn=(-0.52, 0, 0))
        c.stick((s * 0.60, -0.56, 1.27), (s * 0.72, -0.56, 1.27), 0.09, STEEL, 10)
    for y in (-0.86, 1.18):
        c.box((0, y, 0.10), (1.35, 0.20, 0.17), WOOD_DARK, 0.03, WOOD)
    body = made("Stand", [c.part()])
    k = Clay(day)
    k.at((0, -0.30, 1.62), (math.pi / 2, 0, 0))  # its nose to -Y
    n, r = 16, 0.42

    def wound(i, q):
        return [BLUE, GOLD_LIGHT][int(((q + i * 2) % 8) >= 4)]
    rows = [-0.95, -0.65, -0.35, -0.05, 0.25, 0.55]
    k.lathe([(r * 0.8, -1.05)] + [(r, z) for z in rows], [BLUE_DARK] + [wound] * 5, n, caps=False, kind="shine")
    k.lathe([(r, 0.55), (r + 0.09, 0.53), (r + 0.10, 0.62), (0.28, 1.12), (0.07, 1.52), (0.0, 1.56)], [RED_DARK, RED_LIGHT, RED, RED, RED_LIGHT], n, caps=False, sharp=60, kind="shine")
    k.lathe([(0.0, -1.02), (0.30, -1.02), (0.34, -1.22), (0.25, -1.22), (0.18, -1.08), (0.0, -1.08)][::-1], STEEL_DARK, 12, caps=False, sharp=20)
    for q in range(4):
        a = TAU * q / 4 + math.pi / 4
        d, e = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        fin = [(r - 0.05, -0.30), (r + 0.34, -0.80), (r + 0.40, -1.38), (r + 0.22, -1.30), (r - 0.05, -1.0)]
        for s in (-1, 1):
            k.face([d * x + e * s * 0.045 + Vector((0, 0, z)) for x, z in fin], RED if s > 0 else RED_LIGHT, out=e * s, kind="shine")
        for i in range(5):
            p, o = fin[i], fin[(i + 1) % 5]
            side = d * (p[1] - o[1]) + Vector((0, 0, o[0] - p[0]))
            k.face([d * p[0] - e * 0.045 + Vector((0, 0, p[1])), d * o[0] - e * 0.045 + Vector((0, 0, o[1])), d * o[0] + e * 0.045 + Vector((0, 0, o[1])), d * p[0] + e * 0.045 + Vector((0, 0, p[1]))], RED_DARK, out=side, kind="shine")
    made("Rocket", [k.part()], (0, -0.30, 1.62), body)


def f_box():
    """1.8 x 1.4 m, 0.95 m high, full of little fireworks."""
    c = Clay(day)
    w, d, h = 0.86, 0.66, 0.92
    for s in (-1, 1):
        for i in range(3):
            z = 0.17 + i * 0.29
            c.box((0, s * d, z), (2 * w, 0.09, 0.26), WOOD if i % 2 == 0 else WOOD_LIGHT, 0.025, WOOD_LIGHT)
            c.box((s * w, 0, z), (0.09, 2 * d, 0.26), WOOD if i % 2 else WOOD_LIGHT, 0.025, WOOD_LIGHT)
        for t in (-1, 1):
            c.box((s * w, t * d, h / 2), (0.19, 0.19, h + 0.05), WOOD_DARK, 0.03, WOOD)
            for z in (0.17, 0.75):
                c.ball((s * w, t * (d + 0.10), z), (0.035, 0.02, 0.035), STEEL_LIGHT, 6, 3)
    c.box((0, 0, 0.52), (2 * w - 0.1, 2 * d - 0.1, 0.05), WOOD_DARK, 0.0)
    paints = [(RED, GOLD_LIGHT), (BLUE, GOLD_LIGHT), (RED, WHITE), (GOLD, RED), (BLUE, WHITE), (RED, GOLD_LIGHT), (GOLD, BLUE)]
    for i, (x, y, tx, ty, high, head) in enumerate([(-0.56, -0.30, -0.24, 0.16, 0.78, 1), (-0.24, 0.24, -0.14, -0.14, 0.95, 1), (0.02, -0.28, 0.02, 0.20, 0.62, 0), (0.12, 0.26, 0.05, -0.20, 0.74, 0),
                                                    (0.38, 0.16, 0.16, -0.08, 0.98, 1), (0.60, -0.26, 0.30, 0.16, 0.60, 0), (0.34, -0.32, 0.12, 0.22, 0.74, 1)]):
        c.at((x, y, 0.5), (-ty, tx, 0))
        one, two = paints[i]
        c.lathe([(0.12, z) for z in np.linspace(0, high, 6)], lambda a, k, one=one, two=two: [one, two][int((k + a * 2) % 8 >= 4)], 8, caps=False, kind="shine")
        if head:
            c.lathe([(0.12, high), (0.17, high - 0.01), (0.0, high + 0.30)], [one, one if one != GOLD else RED], 8, caps=False, kind="shine")
        else:
            c.lathe([(0.12, high), (0.0, high)], CREAM, 8, caps=False)
            c.tube([(0, 0, high), (0.02, 0, high + 0.10), (0.08, 0, high + 0.17)], 0.018, ROPE, 5)
    c.at()
    made("Box", [c.part()])


def f_button():
    """2.6 x 2.6 m and flat, so that every machine can drive onto it; the golden button is a node of its own."""
    c = Clay(day)
    w, h = 1.3, 0.30
    for s in range(4):
        c.at(turn=(0, 0, s * math.pi / 2)).bands(rect(-w, 0.0, w, h), 0.8, 0.26, (RED, WHITE), -w)
    c.at()
    c.box((0, 0, h + 0.04), (2 * w + 0.12, 2 * w + 0.12, 0.14), RED, 0.05, RED_LIGHT, kind="shine")
    for x in (-1, 1):
        for y in (-1, 1):
            c.ball((x * 1.12, y * 1.12, h + 0.11), (0.09, 0.09, 0.05), GOLD_LIGHT, 8, 4, "shine")
    c.lathe([(1.02, h + 0.10), (1.02, h + 0.17), (0.94, h + 0.20), (0.86, h + 0.17), (0.86, h + 0.10)], [GOLD_DARK, GOLD, GOLD_LIGHT, GOLD_DARK], 24, caps=False, kind="shine")
    body = made("Base", [c.part()])
    b = Clay(day).at((0, 0, h + 0.10))
    b.lathe([(0.80, 0.0), (0.84, 0.10), (0.80, 0.22), (0.62, 0.32), (0.34, 0.375), (0.0, 0.39)], [GOLD_DARK, GOLD, GOLD, GOLD_LIGHT, GOLD_LIGHT], 24, caps=False, sharp=70, kind="shine")
    star(b, (0, 0, 0.385), (0, 0, 1), 0.36, (WHITE, "#fff0b8"))
    made("Button", [b.part()], (0, 0, h + 0.10), body)


def slope(long, high, y):
    """How high a ramp is at y (from +long/2, its lower end, to -long/2). The same curve: SiteToys.top()."""
    return high * max(0.0, 0.5 - y / long) ** 1.6


def ramp(c, wide, long, high, thick, paint, kind="soft", steps=9):
    """The curved board; paint(x 0..1, t 0..1, band) = colours across."""
    ys = [long / 2 - long * i / steps for i in range(steps + 1)]
    xs = paint(None, None)
    for i in range(steps):
        a, b = ys[i], ys[i + 1]
        za, zb = slope(long, high, a) + 0.05, slope(long, high, b) + 0.05

        def up(y):
            e = 0.01
            g = (slope(long, high, y - e) - slope(long, high, y + e)) / (2 * e)
            return Vector((0, g, 1)).normalized()
        for j in range(len(xs) - 1):
            x0, x1 = (xs[j] - 0.5) * wide, (xs[j + 1] - 0.5) * wide
            col = paint(j, i)
            c.face([(x0, a, za), (x1, a, za), (x1, b, zb), (x0, b, zb)], col, [up(a), up(a), up(b), up(b)], kind=kind)
        for s in (-1, 1):
            c.face([(s * wide / 2, a, max(0.0, za - thick)), (s * wide / 2, b, max(0.0, zb - thick)), (s * wide / 2, b, zb), (s * wide / 2, a, za)], paint(-1, i), out=(s, 0, 0), kind=kind)
        c.face([(-wide / 2, a, max(0.01, za - thick)), (wide / 2, a, max(0.01, za - thick)), (wide / 2, b, max(0.01, zb - thick)), (-wide / 2, b, max(0.01, zb - thick))], WOOD_DARK, out=(0, 0, -1))
    y, z = ys[-1], high + 0.05
    c.face([(-wide / 2, y, z - thick), (wide / 2, y, z - thick), (wide / 2, y, z), (-wide / 2, y, z)], paint(-1, steps), out=(0, -1, 0), kind=kind)
    c.face([(-wide / 2, ys[0], 0.0), (wide / 2, ys[0], 0.0), (wide / 2, ys[0], 0.05), (-wide / 2, ys[0], 0.05)], paint(-1, 0), out=(0, 1, 0), kind=kind)


def legs(c, wide, long, high, y, lean):
    top = slope(long, high, y) - 0.12
    for s in (-1, 1):
        c.box((s * (wide / 2 - 0.22), y + lean * 0.5, top / 2), (0.24, 0.22, top), WOOD, 0.035, WOOD_LIGHT, turn=(lean / max(top, 0.1), 0, 0))
    c.box((0, y + lean * 0.4, top * 0.40), (wide - 0.4, 0.14, 0.20), WOOD_DARK, 0.03, WOOD)


def f_ramp():
    """4.2 m wide, 5 m long, 1.5 m high, of three broad planks."""
    c = Clay(day)
    planks = [0.0, 0.325, 0.34, 0.66, 0.675, 1.0]

    def paint(j, i):
        if j is None:
            return planks
        if j == -1:
            return WOOD
        return WOOD_DARK if j in (1, 3) else mix(WOOD_LIGHT, WOOD, 0.35 * ((i * 7 + j * 3) % 3) / 2)
    ramp(c, 4.2, 5.0, 1.5, 0.20, paint)
    for t in (0.06, 0.94):
        y = 2.5 - 5.0 * t
        for x in (-1.85, -0.95, -0.45, 0.45, 0.95, 1.85):
            c.ball((x, y, slope(5.0, 1.5, y) + 0.06), (0.06, 0.06, 0.03), STEEL_DARK, 7, 3)
    legs(c, 4.2, 5.0, 1.5, -2.2, 0.15)
    legs(c, 4.2, 5.0, 1.5, -0.9, 0.0)
    made("Ramp", [c.part()])


def f_jump():
    """4.2 m wide, 5.6 m long, 2.8 m high, orange with white stripes and two flags (SwayFlag0, SwayFlag1)."""
    c = Clay(day)
    xs = [0.0, 0.14, 0.86, 1.0]

    def paint(j, i):
        if j is None:
            return xs
        if j == -1:
            return "#d96b1c"
        if j == 1:
            return mix(ORANGE, ORANGE_LIGHT, 0.5 * i / 9)
        return WHITE if i % 2 else "#ee6f22"
    ramp(c, 4.2, 5.6, 2.8, 0.22, paint, "shine", 10)
    c.box((0, -2.80, 2.80), (4.3, 0.26, 0.24), WOOD, 0.05, WOOD_LIGHT)
    legs(c, 4.2, 5.6, 2.8, -2.55, 0.12)
    legs(c, 4.2, 5.6, 2.8, -1.3, 0.0)
    for s in (-1, 1):
        c.box((s * 1.88, -1.95, 0.62), (0.13, 1.35, 0.16), WOOD_DARK, 0.03, WOOD)
        c.stick((s * 2.02, -2.80, 2.8), (s * 2.02, -2.80, 4.35), 0.05, STEEL_LIGHT, 7)
        c.ball((s * 2.02, -2.80, 4.40), 0.10, GOLD, 8, 5, "shine")
    body = made("Jump", [c.part()])
    for k, s in enumerate((-1, 1)):
        f = Clay(day).at((s * 2.02 + 0.05, -2.80, 4.28))
        pts = [(0.0, 0.0), (0.42, -0.06), (0.86, -0.22), (0.42, -0.40), (0.0, -0.46)]
        for side in (-1, 1):
            f.face([(x, side * 0.012 + 0.05 * math.sin(x * 5), z) for x, z in pts], [GOLD, GOLD_LIGHT, GOLD, GOLD, GOLD_DARK], out=(0, side, 0))
        made("SwayFlag%d" % k, [f.part()], (s * 2.02 + 0.05, -2.80, 4.28), body)


def f_trampoline():
    """Radius 2.4 m, 0.55 m high; what one jumps on is the node Net."""
    c = Clay(day)
    r, h, n = 2.4, 0.55, 28
    c.lathe([(r - 0.55, h - 0.10), (r - 0.12, h - 0.16), (r, h - 0.06), (r - 0.05, h + 0.06), (r - 0.30, h + 0.10), (r - 0.55, h + 0.02)],
            [BLUE_DARK, BLUE_DARK, BLUE] + [lambda i, k: BLUE_LIGHT if k % 7 else BLUE_DARK] * 2, n, caps=False, sharp=70, kind="shine")
    for k in range(7):
        a = TAU * (k + 0.5) / 7
        x, y = math.cos(a) * (r - 0.25), math.sin(a) * (r - 0.25)
        c.stick((x, y, 0.06), (x, y, h - 0.08), 0.075, STEEL_LIGHT, 8)
        c.ball((x, y, 0.06), (0.15, 0.15, 0.10), BLUE_DARK, 8, 4)
    body = made("Rim", [c.part()])
    t = Clay(day).at((0, 0, h))
    t.lathe([(r - 0.50, 0.0), (1.3, -0.03), (0.6, -0.05), (0.0, -0.055)], ["#33507c", "#3d5e8e", "#4a6da0"], n, caps=False, sharp=70)
    star(t, (0, 0, -0.03), (0, 0, 1), 0.85, (GOLD_LIGHT, GOLD))
    made("Net", [t.part()], (0, 0, h), body)


def f_cushion():
    """6 x 6 m, 1.15 m high, soft, with rings to land on."""
    c = Clay(day)
    n, half, high = 14, 3.0, 1.15

    def round_(u, v):
        """The place of a point of the net and its normal."""
        def at(u, v):
            x, y = u * half, v * half
            edge = (1 - abs(u) ** 5) * (1 - abs(v) ** 5)
            puff = 1 - 0.16 * math.exp(-((u + v) * 5) ** 2) * (abs(u) > 0.6) - 0.16 * math.exp(-((u - v) * 5) ** 2) * (abs(u) > 0.6)
            wave = 1 + 0.035 * math.cos(u * math.pi * 3) * math.cos(v * math.pi * 3)
            bulge = 1 + 0.05 * (1 - v * v) if abs(u) > 0.99 else 1 + 0.05 * (1 - u * u) if abs(v) > 0.99 else 1
            return Vector((x * bulge, y * bulge, 0.55 + (high - 0.55) * max(0.0, edge) ** 0.45 * puff * wave))
        e = 0.02
        p = at(u, v)
        a = at(min(u + e, 1), v) - at(max(u - e, -1), v)
        b = at(u, min(v + e, 1)) - at(u, max(v - e, -1))
        return p, a.cross(b).normalized()
    grid = [[round_(-1 + 2 * i / n, -1 + 2 * k / n) for k in range(n + 1)] for i in range(n + 1)]
    for i in range(n):
        for k in range(n):
            q = [grid[i][k], grid[i + 1][k], grid[i + 1][k + 1], grid[i][k + 1]]
            c.face([p for p, _ in q], CREAM, [m for _, m in q])
    ring = [grid[i][0][0] for i in range(n)] + [grid[n][k][0] for k in range(n)] + [grid[i][n][0] for i in range(n, 0, -1)] + [grid[0][k][0] for k in range(n, 0, -1)]
    m = len(ring)
    for i in range(m):
        a, b = ring[i], ring[(i + 1) % m]
        fa, fb = Vector((a.x, a.y, 0)).normalized(), Vector((b.x, b.y, 0)).normalized()
        la, lb = Vector((a.x * 0.96, a.y * 0.96, 0)), Vector((b.x * 0.96, b.y * 0.96, 0))
        c.face([la, lb, b, a], [CREAM_DARK, CREAM_DARK, CREAM, CREAM], [fa, fb, (fb + Vector((0, 0, 0.6))), (fa + Vector((0, 0, 0.6)))])

    def lying(x, y):
        return round_(x / half, y / half)[0].z + 0.02
    for r0, r1, color in ((0.0, 0.42, GOLD_LIGHT), (0.42, 0.95, RED), (0.95, 1.45, GOLD), (1.45, 2.0, BLUE)):
        for k in range(28):
            a, b = TAU * k / 28, TAU * (k + 1) / 28
            pts = [(r0 * math.cos(a), r0 * math.sin(a)), (r1 * math.cos(a), r1 * math.sin(a)), (r1 * math.cos(b), r1 * math.sin(b)), (r0 * math.cos(b), r0 * math.sin(b))]
            if r0 == 0:
                pts = pts[:3]
            c.face([(x, y, lying(x, y)) for x, y in pts], color, [(0, 0, 1)] * len(pts))
    made("Cushion", [c.part()])


def f_ball():
    """The giant bowling ball, radius 1.3 m, its middle in the origin."""
    r = 1.3
    c = Clay(lambda p, n, col: mix(mix(col, "#2a2360", 0.30 * smooth(0.1, -1.0, n.z)), "#ffffff", 0.16 * smooth(0.4, 1.0, n.z * 0.8 - n.y * 0.4)))
    c.at(turn=(0.5, 0.6, 0))
    stripes = [BLUE_LIGHT, GOLD_LIGHT, RED_LIGHT, "#4aa8e6", "#ef4f55", GOLD, "#4aa8e6", "#ef4f55", GOLD, BLUE, "#ef4f55", GOLD_LIGHT, BLUE_LIGHT, BLUE_LIGHT]
    c.ball((0, 0, 0), r, stripes, 24, 14, "shine")
    c.at()
    for x, y, z in ((0.10, -0.62, 0.78), (0.52, -0.60, 0.62), (0.40, -0.90, 0.28)):
        d = Vector((x, y, z)).normalized()
        a = d.cross(Vector((0.2, 0.3, 1))).normalized()
        b = d.cross(a)
        for i in range(12):
            p, q = [(d * r + (a * math.cos(t) + b * math.sin(t)) * 0.17).normalized() * (r + 0.008) for t in (TAU * i / 12, TAU * (i + 1) / 12)]
            c.face([d * (r + 0.004), p, q], ["#151a3c", "#2b3468", "#2b3468"], [d] * 3)
    made("Ball", [c.part()])


def f_domino():
    """1.6 m wide, 0.5 m thick, 3 m high; three golden dots above, five blue ones below."""
    c = Clay(day)
    w, d, h = 1.6, 0.5, 3.0
    c.box((0, 0, h / 2), (w, d, h), CREAM, 0.11, "#fffaf0", under=CREAM_DARK, kind="shine")
    for s in (-1, 1):
        c.at(turn=(0, 0, 0 if s < 0 else math.pi))
        y = -d / 2 - 0.006
        c.box((0, y + 0.005, h / 2), (1.1, 0.03, 0.06), CREAM_DARK, 0.0)
        for i, (x, z) in enumerate([(-0.42, 1.95), (0.0, 2.25), (0.42, 2.55), (-0.42, 0.45), (0.42, 0.45), (0.0, 0.76), (-0.42, 1.07), (0.42, 1.07)]):
            one, two = (GOLD, GOLD_DARK) if i < 3 else (BLUE, BLUE_DARK)
            ring = disc(x, z, 0.165, 12)
            c.plate(ring, (), y, two)
            c.plate(disc(x + 0.012, z - 0.016, 0.135, 12), (), y - 0.004, one)
    c.at()
    made("Domino", [c.part()])


def f_pump():
    """The blue hand pump, 2.6 m high, its hose lies round it and ends in a golden nozzle at (0, -1.9, 0.3) (forwards). Handle goes up and down."""
    c = Clay(day)
    c.lathe([(0.78, 0.0), (0.78, 0.12), (0.62, 0.20), (0.40, 0.24), (0.36, 1.30), (0.44, 1.36), (0.44, 1.52), (0.40, 1.56), (0.40, 1.95), (0.50, 2.0), (0.50, 2.14), (0.20, 2.24), (0.0, 2.26)],
            [BLUE_DARK, BLUE_LIGHT, BLUE, BLUE, BLUE_LIGHT, BLUE_LIGHT, BLUE, BLUE, BLUE_LIGHT, BLUE_LIGHT, BLUE, BLUE], 16, caps=False, kind="shine")
    for k in range(6):
        a = TAU * k / 6
        c.ball((0.66 * math.cos(a), 0.66 * math.sin(a), 0.17), (0.06, 0.06, 0.05), GOLD, 6, 3, "shine")
    c.tube([(0.3, 0, 1.72), (0.72, 0, 1.76), (0.98, 0, 1.62), (1.02, 0, 1.30)], 0.20, BLUE, 10, steps=2, kind="shine")
    c.at((1.02, 0, 0))
    c.lathe([(0.27, 1.16), (0.27, 1.34)], BLUE_LIGHT, 12, kind="shine")
    c.at()
    pts = [(1.02, 0, 1.2), (1.05, 0, 0.62), (1.22, 0.10, 0.22), (1.42, 0.62, 0.17), (1.10, 1.22, 0.17), (0.30, 1.46, 0.17), (-0.62, 1.30, 0.17), (-1.22, 0.66, 0.17), (-1.30, -0.20, 0.17), (-0.95, -0.95, 0.17), (-0.35, -1.30, 0.20), (0, -1.45, 0.26), (0, -1.62, 0.30)]
    c.tube(pts, 0.155, [GOLD, GOLD, GOLD, GOLD, GOLD_LIGHT, GOLD, BLUE_LIGHT, BLUE, BLUE_LIGHT, BLUE, BLUE_LIGHT, BLUE, BLUE], 9, steps=3)
    c.tube([(0, -1.58, 0.30), (0, -1.72, 0.32)], 0.23, GOLD, 10, kind="shine")
    c.tube([(0, -1.70, 0.32), (0, -2.0, 0.36)], 0.17, GOLD_LIGHT, 10, kind="shine")
    c.stick((0, 0, 2.2), (0, 0, 2.62), 0.06, "#c9d2da", 8, kind="shine")
    c.box((-0.30, 0, 2.22), (0.16, 0.30, 0.55), BLUE_DARK, 0.03)
    body = made("Pump", [c.part()])
    h = Clay(day)
    h.tube([(0.10, 0, 2.62), (-0.10, 0, 2.70), (-0.42, 0, 2.62), (-0.95, 0, 2.12), (-1.30, 0, 1.52), (-1.52, 0, 1.36)], [0.12, 0.13, 0.13, 0.11, 0.11, 0.13], BLUE, 9, steps=2, kind="shine")
    h.ball((-1.54, 0, 1.35), 0.17, BLUE_LIGHT, 9, 6, "shine")
    h.ball((0.08, 0, 2.62), 0.16, BLUE_LIGHT, 9, 6, "shine")
    made("Handle", [h.part()], (-0.30, 0, 2.45), body)


def f_fire():
    """A campfire, radius 1.0 m; its flames are nodes of their own (Flame0..2) and go out."""
    c = Clay(day)
    for k in range(10):
        a = TAU * k / 10
        r = 0.20 + 0.03 * (k % 3)
        c.ball((0.92 * math.cos(a), 0.92 * math.sin(a), 0.10), (r + 0.04, r, r), ["#a9b0b8", "#8f98a2", "#bfc5cb"][k % 3], 8, 5)
    c.lathe([(0.85, 0.05), (0.0, 0.09)], "#4a4048", 14, caps=False)
    for k in range(5):
        a = TAU * k / 5 + 0.3
        x, y = math.cos(a), math.sin(a)
        c.tube([(0.72 * x, 0.72 * y, 0.12), (0.05 * x, 0.05 * y, 0.85)], 0.12, WOOD_DARK if k % 2 else WOOD, 7)
        c.ball((0.72 * x, 0.72 * y, 0.12), (0.115, 0.115, 0.115), WOOD_LIGHT, 7, 4)
    body = made("Logs", [c.part()])
    for i, (x, y, size, turn) in enumerate(((0, 0, 1.0, 0.0), (0.30, -0.22, 0.66, 1.1), (-0.32, -0.12, 0.58, 2.3))):
        f = Clay()
        f.at((x, y, 0), (0, 0, turn), size)
        for wide, color, high in ((1.0, "#ff7a2a", 1.0), (0.70, "#ffb52e", 0.80), (0.42, "#ffee9a", 0.56)):
            f.lathe([(0.02, 0.12), (0.34 * wide, 0.30), (0.42 * wide, 0.62), (0.30 * wide, 0.62 + 0.55 * high), (0.12 * wide, 0.62 + 1.05 * high), (0.0, 0.62 + 1.50 * high)], color, 9, caps=False, kind="glow") if wide == 1.0 else \
                f.ball((0, -0.30 + 0.05 * wide, 0.55 + 0.15 * high), (0.30 * wide, 0.16, 0.52 * high), color, 8, 6, "glow")
        f.at()
        made("Flame%d" % i, [f.part()], (x, y, 0.1), body)


def f_duck():
    """The giant rubber duck, 2.5 m high, its water line at z = 0.55; its beak to -Y."""
    c = Clay(lambda p, n, col: mix(mix(col, "#c77a10", 0.34 * smooth(0.0, -1.0, n.z)), "#ffffff", 0.18 * smooth(0.5, 1.0, n.z * 0.85 - n.y * 0.3)))
    yellow = "#ffd23f"
    c.ball((0, 0.12, 0.72), (1.02, 1.22, 0.74), yellow, 20, 12, "shine")
    c.tube([(0, 0.95, 0.95), (0, 1.32, 1.22), (0, 1.55, 1.58)], [0.46, 0.30, 0.05], yellow, 10, steps=2, kind="shine")
    c.ball((0, -0.42, 1.74), (0.70, 0.70, 0.68), yellow, 18, 12, "shine")
    for s in (-1, 1):
        c.ball((s * 0.98, 0.20, 0.86), (0.20, 0.62, 0.38), "#ffc21f", 12, 7, "shine")
        c.ball((s * 0.34, -0.98, 1.92), (0.13, 0.08, 0.17), "#ffffff", 9, 6, "shine")
        c.ball((s * 0.335, -1.045, 1.90), (0.075, 0.04, 0.11), "#1b2436", 8, 5, "shine")
    c.ball((0, -1.16, 1.66), (0.34, 0.30, 0.10), "#f58a2e", 12, 6, "shine")
    c.ball((0, -1.10, 1.56), (0.27, 0.24, 0.08), "#e0701c", 12, 6, "shine")
    c.tube([(0, -0.40, 2.38), (0.02, -0.34, 2.56), (0.10, -0.42, 2.66)], [0.10, 0.07, 0.02], yellow, 7, steps=2, kind="shine")
    made("Duck", [c.part()])


THINGS = {f.__name__: f for f in (f_barrel, f_rocket, f_box, f_button, f_ramp, f_jump, f_trampoline, f_cushion, f_ball, f_domino, f_pump, f_fire, f_duck)}

if __name__ == "__main__":
    build(THINGS)
