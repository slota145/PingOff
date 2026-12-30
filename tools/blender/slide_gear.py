"""Funny things to slide on (assets/models/slide_gear.glb, docs/references/slide_gear.jpg), moved by scripts/world/slide/slide_gear.gd.
Blender axes: Z up, the way of travel is +Y, the ice is z = 0. Made for a penguin with a body of the radius 0.43 (Kaniek).
Usage: tools/blender/build.sh slide_gear.py"""
import math
import os
import sys

from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from site_clay import TAU, Clay, made, mix, reset  # noqa: E402


def loft(c, rings, colors, closed=True, out=None):
    """A soft skin over rings of points (all with as many points). colors = one for each ring, or a list for each point of it. out(point) = where it looks."""
    rows, n = len(rings), len(rings[0])
    v = [[Vector(p) for p in ring] for ring in rings]

    def normal(i, k):
        along = v[min(i + 1, rows - 1)][k] - v[max(i - 1, 0)][k]
        if closed:
            around = v[i][(k + 1) % n] - v[i][(k - 1) % n]
        else:
            around = v[i][min(k + 1, n - 1)] - v[i][max(k - 1, 0)]
        m = around.cross(along)
        if m.length < 1e-9:
            m = Vector((0, 0, 1))
        m.normalize()
        return -m if out and m.dot(Vector(out(v[i][k]))) < 0 else m

    def color(i, k):
        return colors[i][k] if isinstance(colors[i], list) else colors[i]
    for i in range(rows - 1):
        for k in range(n if closed else n - 1):
            at = [(i, k), (i, (k + 1) % n), (i + 1, (k + 1) % n), (i + 1, k)]
            at = [a for j, a in enumerate(at) if all((v[a[0]][a[1]] - v[b[0]][b[1]]).length > 1e-6 for b in at[:j])]
            if len(at) > 2:
                c.face([v[a][b] for a, b in at], [color(a, b) for a, b in at], [normal(a, b) for a, b in at])


def oval(a, b, z, n=26, front=1.0, y=0.0, power=2.0):
    ring = []
    for k in range(n):
        t = TAU * k / n
        x, w = math.cos(t), math.sin(t)
        x = math.copysign(abs(x) ** (2 / power), x)
        w = math.copysign(abs(w) ** (2 / power), w)
        ring.append((a * x * (front if w > 0 else 1.0), y + b * w, z(y + b * w) if callable(z) else z))
    return ring


def ring(c):
    yellow, low, orange = "#ffd02e", "#f2ab17", "#f5822a"
    rows = []
    for i in range(11):
        t = TAU * i / 10
        r = 0.66 + 0.25 * math.cos(t)
        rows.append([(r * math.cos(TAU * k / 26), r * math.sin(TAU * k / 26), 0.26 + 0.24 * math.sin(t)) for k in range(26)])
    loft(c, rows, [mix(low, yellow, 0.5 + 0.5 * math.sin(TAU * i / 10)) for i in range(11)], out=lambda p: p - Vector((p.x, p.y, 0)).normalized() * 0.66 - Vector((0, 0, 0.26)))
    c.tube([(0, 0.70, 0.36), (0, 0.76, 0.62), (0, 0.78, 0.80)], [0.24, 0.20, 0.20], yellow, 14)
    c.ball((0, 0.80, 0.98), (0.30, 0.30, 0.29), yellow, 16, 10)
    c.ball((0, 1.10, 0.94), (0.17, 0.17, 0.05), orange, 12, 6, rot=(0.25, 0, 0))
    c.ball((0, 1.08, 0.87), (0.13, 0.14, 0.04), mix(orange, "#b04010", 0.3), 12, 6, rot=(-0.2, 0, 0))
    for x in (-1, 1):
        c.ball((x * 0.17, 1.01, 1.07), (0.045, 0.04, 0.065), "#20222c", 8, 6)
        c.ball((x * 0.18, 1.045, 1.095), 0.018, "#ffffff", 6, 4)
        c.ball((x * 0.92, -0.05, 0.36), (0.07, 0.26, 0.15), yellow, 10, 6, rot=(0.35, 0, 0))
    c.ball((0, -0.90, 0.50), (0.14, 0.20, 0.15), yellow, 10, 7, rot=(-0.7, 0, 0))


def tray(c):
    s, d, w = "#c3ccd6", "#8b97a6", "#eef3f8"
    c.lathe([(0.0, 0.03), (0.70, 0.03), (0.86, 0.10), (0.95, 0.16), (0.95, 0.19), (0.88, 0.17), (0.76, 0.075), (0.70, 0.06), (0.0, 0.06)], [d, d, s, w, w, w, s, mix(s, w, 0.4), mix(s, w, 0.7)], 36)
    for x in (-1, 1):
        c.tube([(x * 0.90, -0.22, 0.16), (x * 1.08, -0.20, 0.20), (x * 1.13, 0, 0.21), (x * 1.08, 0.20, 0.20), (x * 0.90, 0.22, 0.16)], 0.035, d, 8)
        c.tube([(x * 1.125, -0.11, 0.21), (x * 1.125, 0.11, 0.21)], 0.055, s, 10)


def tub(c):
    white, shade, gold = "#ffffff", "#cfdeec", "#f0b32c"

    def rim(y):  # higher at the back
        return 0.66 + 0.24 * min(max((-y + 0.2) / 1.1, 0), 1) ** 1.5
    shell = [oval(0.40, 0.70, 0.14, power=2.4), oval(0.56, 0.90, 0.24, power=2.4), oval(0.64, 1.00, lambda y: rim(y) * 0.72, power=2.4), oval(0.70, 1.06, lambda y: rim(y) - 0.02, power=2.4)]
    loft(c, [[(0, 0, 0.14)] * 26] + shell, [shade, shade, mix(shade, white, 0.5), white, white], out=lambda p: (p.x, p.y, -0.2))
    edge = oval(0.70, 1.06, rim, power=2.4)
    c.tube(edge, 0.065, white, 8, closed=True, up=(0, 0, 1))
    loft(c, [oval(0.65, 1.01, lambda y: rim(y) - 0.02, power=2.4), oval(0.60, 0.94, 0.45, power=2.4), [(0, 0, 0.45)] * 26], [shade, "#bfe6f7", "#bfe6f7"], out=lambda p: (-p.x, -p.y, 0.4))
    for x in (-1, 1):
        for y in (-1, 1):
            c.tube([(x * 0.40, y * 0.66, 0.24), (x * 0.52, y * 0.76, 0.16), (x * 0.52, y * 0.80, 0.05)], [0.09, 0.07, 0.06], gold, 8)
            c.ball((x * 0.53, y * 0.86, 0.05), (0.09, 0.12, 0.05), gold, 8, 5)
    c.tube([(0, 1.02, 0.66), (0, 1.02, 0.88), (0, 0.86, 0.94), (0, 0.78, 0.86)], 0.045, gold, 8)
    for x in (-1, 1):
        c.ball((x * 0.16, 1.03, 0.76), 0.06, gold, 8, 5)


def foam(c):
    import random
    r = random.Random(3)
    for k in range(34):
        a = TAU * k / 34 + r.uniform(-0.1, 0.1)
        if math.sin(a) > 0.0 or k % 2 == 0:
            size = r.uniform(0.09, 0.17)
            c.ball((0.47 * math.cos(a) * r.uniform(0.92, 1.12), 0.80 * math.sin(a) * r.uniform(0.85, 1.05), 0.60 + r.uniform(0, 0.10) + (0.14 if math.sin(a) < -0.4 else 0)), size, ["#ffffff", "#eef8ff", "#dff1fc"][k % 3], 8, 6)


def surf(c):
    teal, orange, yellow = "#2fb9b0", "#f58a4b", "#ffcf4d"
    rows, colors, low, lows = [], [], [], []
    m = 28
    for i in range(m + 1):
        t = i / m
        y = -1.25 + 2.5 * t
        half = 0.47 * math.sqrt(max(0.0, 1 - abs(2 * t - 1) ** 2.6)) * (1.0 - 0.12 * t)
        lift = 0.16 + 0.30 * max(0, t - 0.62) ** 1.7 * 2.6 + 0.10 * max(0, 0.15 - t)
        row, col = [], []
        for k in range(13):
            x = (k / 6 - 1) * half
            row.append((x, y, lift + 0.035 * (1 - (k / 6 - 1) ** 2) + 0.02))
            v = (y + abs(x) * 0.9) % 1.25
            stripe = orange if v < 0.24 else yellow if v < 0.42 else teal
            col.append(yellow if abs(k - 6) < 1 else stripe)
        rows.append(row)
        colors.append(col)
        low.append([(p[0], p[1], p[2] - 0.075) for p in row])
        lows.append(["#1f8f8c"] * 13)
    loft(c, rows, colors, closed=False, out=lambda p: (0, 0, 1))
    loft(c, low, lows, closed=False, out=lambda p: (0, 0, -1))
    for side in (0, 12):
        x = -1 if side == 0 else 1
        loft(c, [[a[side], b[side]] for a, b in zip(rows, low)], ["#f7fbff"] * (m + 1), closed=False, out=lambda p, x=x: (x, 0, 0))
    c.ball((0, -0.95, 0.06), (0.03, 0.14, 0.12), orange, 8, 6, rot=(0.4, 0, 0))


def carpet(c):
    """Flat: the waves are made by the shader."""
    purple, gold, teal, pink = "#8d3fb5", "#ffc845", "#27b6a5", "#f2617a"
    nx, ny = 14, 24
    rows, colors = [], []
    for i in range(ny + 1):
        y = (i / ny - 0.5) * 2.1
        row, col = [], []
        for k in range(nx + 1):
            x = (k / nx - 0.5) * 1.5
            row.append((x, y, 0.0))
            ex, ey = 0.75 - abs(x), 1.05 - abs(y)
            edge = min(ex, ey)
            mid = abs(x) / 0.36 + abs(y) / 0.52
            if edge < 0.03:
                color = gold
            elif edge < 0.13:
                color = purple
            elif edge < 0.20:
                color = gold
            elif edge < 0.31:
                color = [teal, pink][(i + k) % 2]
            elif mid < 0.35:
                color = pink
            elif mid < 0.8:
                color = teal
            elif mid < 1.1:
                color = gold
            else:
                color = purple
            col.append(color)
        rows.append(row)
        colors.append(col)
    for i in range(ny):  # sharp colours: every little square has its own
        for k in range(nx):
            q = [rows[i][k], rows[i][k + 1], rows[i + 1][k + 1], rows[i + 1][k]]
            c.face(q, colors[i if i < ny / 2 else i + 1][k if k < nx / 2 else k + 1], out=(0, 0, 1))
            c.face([(p[0], p[1], p[2] - 0.03) for p in q], "#5f2a80", out=(0, 0, -1))
    for x in (-1, 1):
        for i in range(ny):
            c.face([rows[i][0 if x < 0 else nx], rows[i + 1][0 if x < 0 else nx], tuple(Vector(rows[i + 1][0 if x < 0 else nx]) - Vector((0, 0, 0.03))), tuple(Vector(rows[i][0 if x < 0 else nx]) - Vector((0, 0, 0.03)))], gold, out=(x, 0, 0))
    for y in (-1, 1):
        for k in range(nx):
            a, b = rows[0 if y < 0 else ny][k], rows[0 if y < 0 else ny][k + 1]
            c.face([a, b, (b[0], b[1], -0.03), (a[0], a[1], -0.03)], gold, out=(0, y, 0))
    for x in (-1, 1):
        for y in (-1, 1):
            c.ball((x * 0.77, y * 1.08, -0.01), 0.055, gold, 8, 5)
            c.tube([(x * 0.79, y * 1.11, -0.01), (x * 0.86, y * 1.22, -0.03)], [0.04, 0.075], "#e5a322", 8)


def bob(c):
    red, dark, white, black = "#e2332f", "#a81f22", "#ffffff", "#2d3440"
    rows, colors = [], []
    # (y, half width, bottom, top): the nose, then open sides
    parts = [(1.36, 0.05, 0.34, 0.40), (1.28, 0.24, 0.24, 0.48), (1.05, 0.42, 0.18, 0.60), (0.75, 0.52, 0.16, 0.72), (0.45, 0.56, 0.16, 0.80)]
    for y, w, lo, hi in parts:
        row, col = [], []
        for k in range(20):
            t = TAU * k / 20
            x, z = math.cos(t), math.sin(t)
            x = math.copysign(abs(x) ** 0.7, x) * w
            row.append((x, y, (lo + hi) / 2 + math.copysign(abs(z) ** 0.8, z) * (hi - lo) / 2))
            col.append(white if abs(x) < 0.13 and z > 0 else dark if z < -0.6 else red)
        rows.append(row)
        colors.append(col)
    loft(c, rows, colors, out=lambda p: (p.x, 0.2, p.z - 0.45))
    for x in (-1, 1):
        side = [(0.46, 0.16), (0.46, 0.76), (0.10, 0.62), (-0.40, 0.62), (-0.72, 0.74), (-0.86, 1.08), (-1.00, 1.10), (-1.05, 0.90), (-1.05, 0.16)]
        for a in range(2):
            sx = x * (0.56 - a * 0.09)
            c.face([(sx, y, z) for y, z in side[:4]] + [(sx, y, z) for y, z in side[-1:]], red, out=(x if a == 0 else -x, 0, 0))
            c.face([(sx, y, z) for y, z in side[3:]], red, out=(x if a == 0 else -x, 0, 0))
        for i in range(len(side)):
            (y0, z0), (y1, z1) = side[i], side[(i + 1) % len(side)]
            c.face([(x * 0.47, y0, z0), (x * 0.56, y0, z0), (x * 0.56, y1, z1), (x * 0.47, y1, z1)], "#f2605a", out=(0, (y0 + y1) / 2 + 0.3, (z0 + z1) / 2 - 0.45))
        c.box((x * 0.565, -0.30, 0.40), (0.02, 1.30, 0.10), white, 0.008)
        c.box((x * 0.62, -0.80, 0.34), (0.16, 0.42, 0.10), red, 0.04)
        c.tube([(x * 0.52, 0.22, 0.66), (x * 0.52, 0.18, 0.80), (x * 0.52, -0.08, 0.76), (x * 0.52, -0.12, 0.62)], 0.03, black, 8)
        for y in (0.72, -0.72):
            c.tube([(x * 0.46, y + 0.42, 0.13), (x * 0.46, y + 0.32, 0.05), (x * 0.46, y - 0.34, 0.05)], 0.045, black, 8)
            c.box((x * 0.46, y, 0.13), (0.07, 0.12, 0.16), black, 0.01)
    c.box((0, -0.30, 0.20), (0.98, 1.50, 0.08), dark, 0.02)
    c.box((0, -1.00, 0.52), (0.98, 0.08, 0.72), red, 0.02)
    c.box((0, -1.045, 0.52), (0.30, 0.02, 0.50), white, 0.008)
    c.lathe([(0.0, 0.0), (0.0, 0.0)], red, 6)
    glass = []
    for i, (y, w, z) in enumerate(((0.80, 0.44, 0.69), (0.62, 0.46, 0.92), (0.42, 0.42, 1.02))):
        glass.append([(math.cos(math.pi * k / 10) * w, y + 0.16 * math.sin(math.pi * k / 10), z if i else 0.66) for k in range(11)])
    loft(c, glass, ["#9fdcf5", "#c9f0ff", "#ffffff"], closed=False, out=lambda p: (p.x, 1, 0.3))
    loft(c, [[(a, b - 0.02, d) for a, b, d in g] for g in glass], ["#8cc9e6", "#b9e4f6", "#ffffff"], closed=False, out=lambda p: (-p.x, -1, -0.3))


def melon(c):
    red, pale, green, dark = "#f2505a", "#f4f8d8", "#3f9a3c", "#1f6a2c"
    # the slice in the plane Y-Z: a part of a disc round (0, 0.98) with the radius 0.98, from the back to the front, with a bite for the seat
    mid, big, wide = 0.96, 0.98, 0.40
    n = 30
    arc = [math.pi * (1.10 + 0.80 * k / n) for k in range(n + 1)]
    p = [(big * 1.28 * math.cos(a), mid + big * math.sin(a)) for a in arc]

    def shrink(r):
        return [(big * 1.28 * math.cos(a) * r, mid + big * math.sin(a) * r) for a in arc]
    white, flesh = shrink(0.93), shrink(0.88)

    def floor(y):  # the top of the flesh: high ends, low seat
        return 0.40 + 0.34 * min(1.0, max(0.0, (abs(y) - 0.46) / 0.22))
    # rind: round over the width
    across = 7
    rows, colors = [], []
    for i, (y, z) in enumerate(p):
        row, col = [], []
        for k in range(across + 1):
            x = (k / across * 2 - 1) * wide
            drop = 0.05 * (x / wide) ** 2
            row.append((x, y * (1 - drop), z + drop * (mid - z)))
            col.append(dark if (i + (k % 2)) % 4 == 0 else green)
        rows.append(row)
        colors.append(col)
    loft(c, rows, colors, closed=False, out=lambda q: (0, q.y, q.z - mid))
    for x in (-1, 1):
        for i in range(n):
            for one, two, color in ((p, white, green), (white, flesh, pale)):
                c.face([(x * wide, *one[i]), (x * wide, *one[i + 1]), (x * wide, *two[i + 1]), (x * wide, *two[i])], color, out=(x, 0, 0))
            a, b = flesh[i], flesh[i + 1]
            ta, tb = max(floor(a[0]), a[1]), max(floor(b[0]), b[1])
            c.face([(x * wide, a[0], a[1]), (x * wide, b[0], b[1]), (x * wide, b[0], tb), (x * wide, a[0], ta)], red, out=(x, 0, 0))
        for y, z in ((-0.80, 0.55), (-0.60, 0.35), (-0.36, 0.24), (-0.12, 0.20), (0.12, 0.26), (0.36, 0.22), (0.60, 0.36), (0.80, 0.56), (0.0, 0.34), (-0.7, 0.68), (0.72, 0.66)):
            c.ball((x * wide, y, z), (0.02, 0.035, 0.055), "#2a1a1a", 6, 5)
    for i in range(n):
        a, b = flesh[i], flesh[i + 1]
        ta, tb = max(floor(a[0]), a[1]), max(floor(b[0]), b[1])
        c.face([(-wide, a[0], ta), (wide, a[0], ta), (wide, b[0], tb), (-wide, b[0], tb)], mix(red, "#ffffff", 0.18), out=(0, 0, 1))
    for i, j in ((0, 1), (n, n - 1)):
        s = -1 if i == 0 else 1
        top = max(floor(p[i][0]), flesh[i][1])
        c.face([(-wide, *p[i]), (wide, *p[i]), (wide, *flesh[i]), (-wide, *flesh[i])], pale, out=(0, 0, 1))
        c.face([(-wide, *flesh[i]), (wide, *flesh[i]), (wide, flesh[i][0], top), (-wide, flesh[i][0], top)], red, out=(0, s, 0))


def cloud(c):
    for k in range(13):
        a = TAU * k / 13
        r = 0.36 + 0.06 * math.sin(k * 2.4)
        c.ball((0.66 * math.cos(a), 0.86 * math.sin(a), 0.32), (r, r, r * 0.85), mix("#ffffff", "#dcecfa", 0.35 * (k % 3) / 2), 12, 8)
    c.ball((0, 0, 0.24), (0.70, 0.90, 0.22), "#eaf5ff", 14, 7)
    bands = ["#f4505a", "#ff9a3d", "#ffd84a", "#58c65b", "#3f9be6", "#8f5fd6"]
    for i, color in enumerate(bands):
        r0, r1 = 1.00 - i * 0.075, 1.00 - (i + 1) * 0.075
        m = 20
        for k in range(m):
            a, b = math.pi * k / m, math.pi * (k + 1) / m
            for y, way in ((1.00, -1), (1.13, 1)):
                c.face([(r * math.cos(t), y, 0.35 + r * math.sin(t)) for r, t in ((r0, a), (r0, b), (r1, b), (r1, a))], color, out=(0, way, 0))
            for r, way in ((r0, 1),) if i == 0 else ((r1, -1),) if i == 5 else ():
                c.face([(r * math.cos(t), y, 0.35 + r * math.sin(t)) for y, t in ((1.00, a), (1.00, b), (1.13, b), (1.13, a))], color, out=(way * math.cos(a), 0, way * math.sin(a)))


def sledge(c):
    gold, light, dark, red = "#dd9a1c", "#f7c448", "#a8660e", "#c9252f"
    for x in (-1, 1):
        side = [(0.62, 0.24), (0.72, 0.44), (0.66, 0.60), (0.46, 0.60), (0.24, 0.48), (-0.10, 0.44), (-0.42, 0.56), (-0.60, 0.86), (-0.74, 1.12), (-0.92, 1.14), (-0.98, 1.00), (-0.90, 0.70), (-0.86, 0.24)]
        cut = [(side[0:6] + side[12:]), side[5:]]
        for a in range(2):
            sx = x * (0.58 - a * 0.08)
            for part in cut:
                c.face([(sx, y, z) for y, z in part], gold, out=(x if a == 0 else -x, 0, 0))
        c.tube([(x * 0.54, y, z) for y, z in side[1:12]], 0.05, light, 8, steps=3, up=(1, 0, 0))
        for at, r in (((-0.60, 0.72), 0.11), ((0.44, 0.44), 0.09), ((-0.20, 0.34), 0.07)):  # curls on the side
            c.tube([(x * 0.59, at[0] + r * (1 - k / 14) * math.cos(k * 0.75), at[1] + r * (1 - k / 14) * math.sin(k * 0.75)) for k in range(12)], 0.018, light, 5, up=(1, 0, 0))
        c.tube([(x * 0.46, -1.05, 0.10), (x * 0.46, -0.90, 0.05), (x * 0.46, 0.85, 0.05), (x * 0.46, 1.10, 0.14), (x * 0.46, 1.22, 0.34), (x * 0.46, 1.12, 0.52), (x * 0.46, 0.99, 0.48), (x * 0.46, 1.01, 0.38)], 0.05, light, 8, steps=4, up=(1, 0, 0))
        for y in (-0.6, 0.45):
            c.tube([(x * 0.46, y, 0.05), (x * 0.46, y, 0.26)], 0.045, gold, 8)
    c.box((0, -0.12, 0.26), (1.02, 1.50, 0.07), dark, 0.02)
    c.tube([(-0.56, 0.68, 0.52), (0.56, 0.68, 0.52)], 0.12, light, 12)
    c.box((0, 0.66, 0.36), (1.04, 0.10, 0.26), gold, 0.03)
    c.box((0, -0.14, 0.36), (0.94, 0.90, 0.16), red, 0.07)
    c.box((0, -0.70, 0.70), (0.92, 0.18, 0.66), red, 0.08, turn=(0.22, 0, 0))
    back = [(-0.52, 0.30), (-0.52, 1.02), (-0.36, 1.10), (-0.20, 1.22), (0.0, 1.28), (0.20, 1.22), (0.36, 1.10), (0.52, 1.02), (0.52, 0.30)]
    for y, way in ((-0.86, 1), (-0.94, -1)):
        c.face([(x, y, z) for x, z in back], gold, out=(0, way, 0))
    c.tube([(x, -0.90, z) for x, z in back], 0.05, light, 8)
    c.tube([(0.16 * math.sin(k * 0.5) * (1 if k < 13 else 1), -0.95, 0.75 + 0.16 * math.sin(k * 0.25) * math.cos(k * 0.5)) for k in range(13)], 0.022, light, 5)
    c.ball((0, -0.95, 0.98), (0.07, 0.03, 0.07), red, 8, 6)


def seed(c):
    c.ball((0, 0, 0), (0.07, 0.13, 0.05), "#2a1a1a", 8, 6)


reset()
for name, draw in (("Ring", ring), ("Tray", tray), ("Tub", tub), ("Foam", foam), ("Surf", surf), ("Carpet", carpet), ("Bob", bob), ("Melon", melon), ("Cloud", cloud), ("Sledge", sledge), ("Seed", seed)):
    c = Clay()
    draw(c)
    made("G_" + name, [c.part()])
shapes.export("slide_gear")
