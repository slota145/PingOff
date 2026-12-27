"""The place where the inventions are tried out (docs/references/factory_range.jpg): assets/models/factory/{range_field,snowman,target,balloon,tin,tin_b,tin_c,table,
block,cake,cream_blob}.glb. The player stands at z = 0 and shoots towards -z.
Usage: tools/blender/build.sh "factory_range.py [name ...]" """
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from factory_halls import (BRICK, BRICK_LIGHT, CREAM, CREAM_DARK, STONE, STONE_DARK, STONE_LIGHT, arch_line, band, bar, brick_box, chimney, panel, poly, round_window)  # noqa: E402,F401
from factory_inventions import (A, GOLD, IRON, IRON_DARK, IRON_LIGHT, OAK, OAK_DARK, OAK_LIGHT, RED, SNOW, SNOW_DARK, TAU, YELLOW, Heap, coil, lathe, lin, lump, mix, orb, post, prism, put,  # noqa: E402,F401
                                rbox, rope, rot, run, save, smooth, snow_strip, solid, turned)
from sea_land import far, wave  # noqa: E402

WOODEN, WOODEN_LIGHT = "#a9693a", "#cb8d50"


# --- the field ---

HOUSE = (-14.8, -33.0)


def height(x, z):
    """Flat where the targets stand, soft dunes round it, hills far behind."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    side = smooth(12.0, 22.0, np.abs(x))
    back = smooth(-27.0, -46.0, z)
    y = side * (0.8 + 0.45 * wave(x, z, 8.0, 1.0)) + back * (3.5 + 1.9 * wave(x, z * 0.4, 13.0, 4.0))
    y = y + 0.10 * wave(x, z, 6.0, 2.0) * smooth(12.0, 14.0, np.abs(x)) + 0.12 * smooth(1.5, 5.0, z) * (0.6 + wave(x, z, 6.0, 3.0))
    # a flat place for the house
    d = np.hypot((x - HOUSE[0]) / 1.35, z - HOUSE[1] - 1.0)
    k = 1 - smooth(4.5, 9.0, d)
    return y * (1 - k) + 0.35 * k


def fir(tall, seed=1, around=9):
    """A fir tree with thick snow on its branches."""
    h = Heap()
    green, dark = "#3f9378", "#22665c"
    post((0, -0.4, 0), (0, tall * 0.2, 0), tall * 0.05, "#8a5a3a", 5, h=h)
    for k, (r, y, t) in enumerate(((0.29, 0.13, 0.40), (0.225, 0.36, 0.36), (0.155, 0.59, 0.41))):
        def wob(a, i, k=k):
            return 1 + (0.13 if i in (0, 1) else 0.05) * math.cos(a * 4 + k * 1.5 + seed)
        turned([(r * 0.85 * tall, (y - 0.015) * tall, dark), (r * tall, y * tall, green), (r * 0.86 * tall, (y + 0.065) * tall, mix(green, "#ffffff", 0.12)), (r * 0.90 * tall, (y + 0.070) * tall, "#dcebf8"), (r * 0.55 * tall, (y + 0.20) * tall, SNOW), (0.0, (y + t) * tall, SNOW)],
               SNOW, around=around, h=h, wobble=wob, shade=0.35)
    return h


def roof(h, x, half, z0, z1, eaves, apex, seed=1, tiles="#c0603f", cover=1.0, over=0.45, thick=0.32):
    """Two slopes with the ridge along z: tiles, and snow over a part (cover) of them."""
    slope = (apex - eaves) / half
    n = max(4, round((z1 - z0) / 0.8))
    rnd = random.Random(seed)
    for s in (-1, 1):
        tip = (x + s * (half + over), eaves - slope * over)
        v = [(x, apex, z0), (x, apex, z1), (*tip, z1), (*tip, z0)]
        nn = A((s * slope, 1, 0)) / math.hypot(slope, 1)
        put(h, v, [(0, 1, 2, 3)], [lin(tiles)] * 2 + [mix(tiles, "#5a2a20", 0.25)] * 2, normals=[nn] * 4, shade=0.2)
        put(h, A(v) - (0, 0.16, 0), [(0, 1, 2, 3)], [lin("#6b4028")] * 4, normals=[-nn] * 4, shade=0.2)
        for z in (z0, z1):
            bar_ = Heap()
            bar(bar_, tip, (x, apex + 0.02), 0.26, -0.10, 0.10, WOODEN, 0.04)
            h.set(bar_, (0, 0, z))
        rows = []
        cols = 5
        for i in range(n + 1):
            z = z0 - 0.16 + (z1 - z0 + 0.32) * i / n
            c = cover * (1 + (0.10 if cover >= 1 else 0.28) * math.sin(i * 1.9 + seed) + rnd.uniform(-0.05, 0.05))
            end = math.sin(math.pi * min(max(i / n, 0.0), 1)) ** 0.25 if 0 < i < n else 0.55
            row = []
            for k in range(cols + 1):
                t = k / cols * c
                q = thick * end * (0.0 if k == cols else 1.0 if k < cols - 1 else 0.92)
                u = (half + over) * t
                row.append((x + s * (u + (0.10 if k == cols - 1 else 0)), apex - slope * u + q - (0.10 if k == cols and cover >= 1 else 0) + 0.02, z))
            rows.append(row)
        v = [p for row in rows for p in row]
        c = [mix(SNOW, SNOW_DARK, 0.75 if k == cols else 0.25 if k == cols - 1 else 0) for _ in rows for k in range(cols + 1)]
        f = [(i * (cols + 1) + k, i * (cols + 1) + k + 1, (i + 1) * (cols + 1) + k + 1, (i + 1) * (cols + 1) + k) for i in range(n) for k in range(cols)]
        if s < 0:
            pass
        else:
            f = [q[::-1] for q in f]
        put(h, v, f, A(c), shade=0.25)
        for i in (0, n):  # its front and back edge
            low = [(px, py - thick * 0.9 if 0 < k < cols else py - 0.05, pz) for k, (px, py, pz) in enumerate(rows[i])]
            low[0] = (rows[i][0][0], rows[i][0][1] - thick * 0.6, rows[i][0][2])
            m = cols + 1
            put(h, list(rows[i]) + low, [(k, k + 1, m + k + 1, m + k) for k in range(cols)], [lin(SNOW)] * m + [lin(SNOW_DARK)] * m, normals=[(0, 0.2, 1 if i else -1)] * (2 * m), shade=0.2)


def walls(h, x0, x1, z0, z1, y1, base=0.6):
    """Plastered walls on a stone foot."""
    x, z = (x0 + x1) / 2, (z0 + z1) / 2
    v = [(a, y, b) for y in (0, y1) for a, b in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
    for i in range(4):
        j = (i + 1) % 4
        a, b = A(v[i]), A(v[j])
        d = b - a
        n = A((-d[2], 0, d[0])) / np.linalg.norm(d)
        n = n if n @ ((a + b) / 2 - (x, 0, z)) > 0 else -n
        put(h, [v[i], v[j], v[4 + j], v[4 + i]], [(0, 1, 2, 3)], [lin(CREAM_DARK)] * 2 + [lin(CREAM)] * 2, normals=[n] * 4, shade=0.25)
    rbox((x1 - x0 + 0.2, base + 0.4, z1 - z0 + 0.2), (x, base / 2 - 0.2, z), STONE, 0.06, h=h, top=STONE_LIGHT)
    for a in (x0, x1):
        for b in (z0, z1):
            rbox((0.32, y1, 0.32), (a, y1 / 2, b), WOODEN, 0.05, h=h)
    rbox((x1 - x0 + 0.2, 0.26, 0.2), (x, y1 - 0.13, z1 + 0.05), WOODEN, 0.05, h=h, top=WOODEN_LIGHT)


def house():
    """The colourful factory: a high middle with a round door, two lower wings, chimneys. Front +z, 12 m wide."""
    h = Heap()
    smoke = []
    # the middle
    walls(h, -2.3, 2.3, -4.0, 2.0, 3.9)
    f = Heap()
    poly(f, [(-2.4, 3.8), (2.4, 3.8), (0, 6.5)], 0, CREAM, (0, 4.6))
    bar(f, (-2.45, 3.86), (2.45, 3.86), 0.30, -0.1, 0.14, WOODEN, 0.05, WOODEN_LIGHT)
    for s in (-1, 1):
        bar(f, (s * 0.72, 3.95), (s * 1.35, 4.85), 0.18, -0.05, 0.09, WOODEN_LIGHT, 0.03)
        round_window(f, s * 1.45, 2.75, 0.36, 0.02, WOODEN, WOODEN_LIGHT)
        bar(f, (s * 2.1, 3.0), (s * 1.6, 3.7), 0.16, -0.05, 0.09, WOODEN_LIGHT, 0.03)
    round_window(f, 0, 4.95, 0.46, 0.04, WOODEN, WOODEN_LIGHT)
    bar(f, (0, 5.5), (0, 6.3), 0.2, -0.05, 0.1, WOODEN, 0.03)
    line = arch_line(0, 1.5, 2.35, 8)
    v = [(0, 1.0, 0.03)] + [(*p, 0.03) for p in line]
    put(f, v, [(0, i + 1, i + 2) for i in range(len(line) - 1)] + [(0, len(line), 1)], [lin(OAK_LIGHT)] + [lin(OAK)] * len(line), normals=[(0, 0, 1)] * len(v), shade=0)
    for u in (-0.45, -0.15, 0.15, 0.45):
        panel(f, u - 0.02, u + 0.02, 0.0, 2.05, 0.045, OAK_DARK, OAK_DARK)
    orb(0.07, GOLD, (0.52, 1.05, 0.1), 6, 4, f)
    band(f, line, 0.28, -0.05, 0.22, "#d0604a", "#e88468")
    rnd = random.Random(3)
    for u, y in ((-1.35, 3.35), (1.5, 1.75), (-1.55, 1.6), (0.95, 3.3), (-1.25, 1.9), (0.4, 3.0)):
        panel(f, u - 0.2, u + 0.2, y, y + 0.17, 0.012, "#e8b48a", "#edc098")
    h.set(f, (0, 0, 2.02))
    roof(h, 0, 2.4, -4.2, 2.45, 3.8, 6.5, 1)
    # wings: their ridge along x
    for s, long, eaves, apex in ((-1, 4.2, 2.5, 4.3), (1, 3.7, 2.4, 4.0)):
        x0, x1 = (-2.3 - long, -2.3) if s < 0 else (2.3, 2.3 + long)
        walls(h, x0, x1, -3.2, 1.0, eaves)
        w = Heap()
        roof(w, 0, 2.1, x0 - 0.15 if s < 0 else x0 + 0.2, x1 - 0.2 if s < 0 else x1 + 0.15, eaves, apex, 5 + s, cover=0.66)
        # the ridge of w runs along z: turned so that z becomes x
        h.set(w, (0, 0, -1.1), math.pi / 2)
        e = Heap()
        poly(e, [(-2.1, eaves), (2.1, eaves), (0, apex)], 0, CREAM, (0, eaves + 0.5))
        bar(e, (-2.2, eaves), (2.2, eaves), 0.24, -0.1, 0.1, WOODEN, 0.04)
        bar(e, (0, eaves), (0, apex - 0.2), 0.2, -0.1, 0.1, WOODEN, 0.04)
        h.set(e, (x0 - 0.02 if s < 0 else x1 + 0.02, 0, -1.1), s * math.pi / 2)
        g = Heap()
        if s < 0:
            u0, u1, y0, y1 = -5.9, -3.3, 1.0, 1.95
            panel(g, u0, u1, y0, y1, 0.02, "#7cc9ee", "#d8f4ff")
            for u in np.linspace(u0, u1, 6):
                panel(g, u - 0.03, u + 0.03, y0, y1, 0.03, WOODEN_LIGHT, WOODEN_LIGHT)
            panel(g, u0, u1, 1.44, 1.50, 0.03, WOODEN_LIGHT, WOODEN_LIGHT)
            for a, b in (((u0 - 0.1, y0), (u1 + 0.1, y0)), ((u0 - 0.1, y1), (u1 + 0.1, y1)), ((u0, y0), (u0, y1)), ((u1, y0), (u1, y1))):
                bar(g, a, b, 0.16, -0.05, 0.1, WOODEN, 0.03)
        else:
            for u in (3.35, 4.9):
                round_window(g, u, 1.5, 0.42, 0.02, WOODEN, WOODEN_LIGHT)
        h.set(g, (0, 0, 1.0))
    # a small window in the snow of the roof
    d = Heap()
    walls(d, -0.55, 0.55, -1.2, 0.0, 1.0, 0.1)
    panel(d, -0.32, 0.32, 0.3, 0.85, 0.05, "#7cc9ee", "#d8f4ff")
    for a, b in (((0, 0.3), (0, 0.85)), ((-0.36, 0.3), (0.36, 0.3)), ((-0.34, 0.3), (-0.34, 0.88)), ((0.34, 0.3), (0.34, 0.88))):
        bar(d, a, b, 0.08, 0.0, 0.09, WOODEN_LIGHT, 0.02)
    poly(d, [(-0.6, 1.0), (0.6, 1.0), (0, 1.55)], 0.02, CREAM)
    roof(d, 0, 0.6, -1.4, 0.25, 0.95, 1.55, 8, over=0.22, thick=0.2)
    h.set(d, (-3.6, 3.15, 0.35))
    # chimneys
    brick_box(h, (1.1, 4.6, 1.0), (-2.9, 3.4, -2.4), 5, "frl", "#d9664a", 0.24, long=0.45, high=0.32)
    smoke.append((-2.9, 8.3, -2.4))
    for x, z, r, y, t in ((3.0, -2.0, 0.34, 3.0, 3.2), (4.9, -1.3, 0.24, 3.4, 1.5)):
        turned([(r * 1.5, y, STONE_DARK), (r * 1.4, y + 0.2), (r, y + 0.3), (r * 0.86, y + t * 0.55), (r * 0.86, y + t * 0.55, "#d0604a"), (r * 0.84, y + t * 0.65, "#d0604a"), (r * 0.84, y + t * 0.65), (r * 0.78, y + t), (r * 1.15, y + t + 0.05, IRON_LIGHT), (r * 1.15, y + t + 0.28, IRON_LIGHT), (r * 0.7, y + t + 0.3, "#2b2e38"), (0, y + t + 0.1, "#2b2e38")],
               IRON, (x, 0, z), around=9, h=h)
        smoke.append((x, y + t + 0.4, z))
    return h, smoke


def range_field():
    g = Heap()
    # the snow
    xs = np.linspace(-22, 22, 27)
    zs = np.concatenate([np.linspace(6, -27, 18), np.linspace(-29, -46, 11)])
    v = [(x + (0.35 * math.sin(i * 2.1 + k * 1.3) if 0 < i < len(xs) - 1 else 0), 0, z + (0.3 * math.sin(k * 1.7 + i) if 0 < k < len(zs) - 1 else 0)) for k, z in enumerate(zs) for i, x in enumerate(xs)]
    v = A(v)
    v[:, 1] = height(v[:, 0], v[:, 2])
    k = 0.5 + 0.5 * wave(v[:, 0], v[:, 2] * 1.6, 6.5, 5.0)
    c = mix("#e6eff9", "#b4cce9", np.clip(k * 1.5 - 0.65, 0, 1) * 0.8)
    c = c + (lin("#cfe2f6") - c) * (0.55 * smooth(-28, -46, v[:, 2]))[:, None]
    m = len(xs)
    put(g, v, [(r * m + i, r * m + i + 1, (r + 1) * m + i + 1, (r + 1) * m + i) for r in range(len(zs) - 1) for i in range(m - 1)], c, up=True, shade=0.35)
    # blue sweeps like in the picture
    rnd = random.Random(8)
    for _ in range(16):
        x, z = rnd.uniform(-11, 11), rnd.uniform(-25, 1)
        long = rnd.uniform(1.2, 2.6)
        pts, wide = [], []
        for t in np.linspace(0, 1, 7):
            pts.append((x + long * (t - 0.5), 0.02, z + 0.35 * math.sin(t * 3.0)))
            wide.append(0.16 * math.sin(math.pi * t))
        put(g, [(p[0], p[1], p[2] + s * w) for p, w in zip(pts, wide) for s in (-1, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(6)], [lin("#c4d8ee"), lin("#aac4e4")] * 7, up=True, normals=[(0, 1, 0)] * 14, shade=0)
    # small heaps of snow
    for i in range(20):
        s = 1 if i % 2 else -1
        x, z = (s * rnd.uniform(9.5, 12.5), rnd.uniform(-26, 2)) if i < 14 else (rnd.uniform(-9, 9), rnd.uniform(-31, -27.5))
        r = rnd.uniform(0.25, 0.7)
        g.set(lump((r, r * 0.8, r * 0.5), "#f8fbff", "#c3d8ef", i, 7, 2, 0.15, kind="paint", low=-0.1), (x, float(height(x, z)) - 0.02, z), i)
    # fences on both sides
    b = Heap()
    for s in (-1, 1):
        spots = []
        for i in range(12):
            z = 3.2 - 2.7 * i
            x = s * (13.0 + 0.5 * math.sin(i * 0.5) + max(0, i - 8) * 0.5)
            spots.append(A((x, float(height(x, z)), z)))
        for i, p in enumerate(spots):
            rbox((0.32, 1.35, 0.32), p + (0, 0.5, 0), WOODEN, 0.05, 0.1 * math.sin(i * 3), h=b, top=WOODEN_LIGHT)
            b.set(lump((0.26, 0.26, 0.17), SNOW, SNOW_DARK, i, 7, 2, 0.05, low=-0.35), p + (0, 1.19, 0))
            if i:
                q = spots[i - 1]
                for y in (0.45, 0.88):
                    e = np.cross(p - q, (0, 1, 0))
                    e = e / np.linalg.norm(e) * 0.05
                    pp, qq = p + (0, y, 0), q + (0, y, 0)
                    t = A((0, 0.10, 0))
                    solid(b, [qq - e - t, qq + e - t, qq + e + t, qq - e + t, pp - e - t, pp + e - t, pp + e + t, pp - e + t], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 1, 2)], [lin(WOODEN), mix(WOODEN, WOODEN_LIGHT, 0.5), lin(WOODEN_LIGHT), mix(WOODEN, WOODEN_LIGHT, 0.5), lin(WOODEN)], flat=True, shade=0.4)
                if i % 3 != 1:
                    snow_strip([q + (p - q) * t + (0, 0.98, 0) for t in (0.15, 0.4, 0.65, 0.88)], 0.2, 0.10, b, (1, 0, 0), 0.05, i)
    # trees
    for i, (x, z, t) in enumerate(((-18.8, -4, 4.6), (-20.2, -11, 5.4), (-17.6, -17, 4.2), (-20.6, -21, 5.2), (-20.8, -38, 5.6), (-7.0, -37.5, 5.0), (-5.0, -40.5, 4.0), (0.5, -43.5, 3.6), (17.6, -3, 4.8), (19.8, -9.5, 5.6), (17.2, -16, 4.4), (20.0, -22, 5.2), (16.8, -28, 5.0), (19.6, -33.5, 5.8), (13.5, -38, 4.6), (7.5, -42, 4.2))):
        b.set(fir(t, i, 9 if z > -30 else 7), (x, float(height(x, z)), z), i * 1.1)
    # the factory and its path
    one, smoke = house()
    turn = 0.32
    r = rot(turn)
    at = A((HOUSE[0], 0.32, HOUSE[1]))
    b.set(one, tuple(at), turn)
    door = r @ (0, 0, 2.4) + at
    line = [door, r @ (0.2, 0, 5.0) + at, A((-10.6, 0, -25.6)), A((-9.4, 0, -23.5)), A((-10.4, 0, -21.5))]
    p = []
    for i in range(len(line) - 1):
        p += [line[i] + (line[i + 1] - line[i]) * t for t in (0, 0.33, 0.67)]
    p = A(p + [line[-1]])
    for _ in range(2):
        p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
    d = np.gradient(p, axis=0)
    e = np.stack([-d[:, 2], 0 * d[:, 0], d[:, 0]], 1)
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    v = []
    for i in range(len(p)):
        w = (0.95 + 0.12 * math.sin(i * 1.7)) * (1 if i < len(p) - 2 else 0.6 if i == len(p) - 2 else 0.1)
        for s in (-1, 0, 1):
            q = p[i] + e[i] * s * w
            q[1] = float(height(q[0], q[2])) + 0.05
            v.append(q)
    put(g, v, [(3 * i + k, 3 * i + k + 1, 3 * i + k + 4, 3 * i + k + 3) for i in range(len(p) - 1) for k in (0, 1)], [lin("#cbd7e5"), lin("#a9b8ca"), lin("#cbd7e5")] * len(p), up=True, normals=[(0, 1, 0)] * len(v), shade=0)
    parts = [("Body", g, (0, 0, 0), None), ("Body_things", b, (0, 0, 0), None)]
    for i, q in enumerate(smoke):
        parts.append(("Smoke_" + "abc"[i], None, tuple(r @ A(q) + at), None))
    save("range_field", parts)


# --- what stands there to be hit ---

def snowman():
    snow, dark = "#fbfdff", "#bcd2ea"
    h = Heap()
    orb(0.53, snow, (0, 0.46, 0), 16, 9, h, dark, (1, 0.94, 1), 0.35)
    for i in range(6):
        q = TAU * i / 6 + 0.4
        h.set(lump((0.17, 0.14, 0.09), "#f6faff", "#c3d8ef", i, 7, 2, 0.12), (0.37 * math.sin(q), -0.01, 0.37 * math.cos(q)), q)
    for y, z in ((0.72, 0.46), (0.48, 0.525)):
        orb(0.05, "#2e3442", (0, y, z), 7, 4, h)
    for s in (-1, 1):  # arms of twigs
        rope([(s * 0.40, 0.66, 0.05), (s * 0.60, 0.78, 0.08), (s * 0.78, 0.93, 0.08)], 0.028, "#7a4a2c", 5, h)
        rope([(s * 0.66, 0.83, 0.08), (s * 0.80, 0.83, 0.10)], 0.018, "#7a4a2c", 4, h)
        rope([(s * 0.68, 0.84, 0.08), (s * 0.69, 0.98, 0.08)], 0.018, "#7a4a2c", 4, h)
    head = Heap()
    orb(0.33, snow, (0, 0.27, 0), 14, 8, head, dark, shade=0.35)
    for s in (-1, 1):
        orb(0.045, "#2e3442", (s * 0.115, 0.36, 0.30), 7, 4, head)
        orb(0.014, "#ffffff", (s * 0.115 + 0.012, 0.378, 0.34), 4, 2, head)
    for i in range(5):
        a = -0.62 + 1.24 * i / 4
        x, y = 0.17 * math.sin(a), 0.27 - 0.155 * math.cos(a) + 0.02
        orb(0.020, "#2e3442", (x, y, math.sqrt(max(0.33 ** 2 - x * x - (y - 0.27) ** 2, 0)) + 0.002), 5, 3, head)
    turned([(0.055, -0.03, "#d9661c"), (0.06, 0.0), (0.045, 0.10), (0.03, 0.19, "#ff9a3c"), (0.012, 0.27), (0, 0.28)], "#f58220", (0, 0.27, 0.31), (0.12, -0.02, 1), 9, head)
    pot = Heap()
    grey = "#a3acba"
    turned([(0.27, 0.0, IRON_DARK), (0.30, 0.0, IRON_LIGHT), (0.305, 0.03, IRON_LIGHT), (0.27, 0.05, IRON_DARK), (0.255, 0.27, grey), (0.24, 0.30, "#c6cedb"), (0.22, 0.31, "#c6cedb"), (0, 0.315, "#d3dbe6")], grey, around=14, h=pot)
    turned([(0.0, 0.01), (0.27, 0.0)], "#3b414e", around=14, h=pot)
    for s in (-1, 1):
        rope([(s * 0.265, 0.13, -0.07), (s * 0.35, 0.115, -0.05), (s * 0.35, 0.115, 0.05), (s * 0.265, 0.13, 0.07)], 0.018, IRON_DARK, 5, pot)
    save("snowman", [("Body", h, (0, 0, 0), None), ("Head", head, (0, 0.93, 0), None), ("Pot", pot, (0, 0.435, -0.02), "Head")])


def target():
    h = Heap()
    turned([(0.38, 0.0, OAK_DARK), (0.40, 0.03), (0.39, 0.15), (0.36, 0.18, OAK_LIGHT), (0, 0.18, OAK_LIGHT)], OAK, around=14, h=h)
    for i in range(5):
        q = TAU * i / 5
        h.set(lump((0.16, 0.12, 0.08), "#f8fbff", "#c3d8ef", i, 6, 2, 0.1), (0.36 * math.sin(q), -0.01, 0.36 * math.cos(q)), q)
    coil((0, 0.17, 0), (0, 0.62, 0), 0.16, 0.030, 4, IRON, 6, 11, h)
    b = Heap()
    r = 0.75
    c = (0, r - 0.03, 0)
    rings = [(r, "#d49a5c"), (0.60, "#4f9fd0"), (0.45, "#ffd23c"), (0.30, "#4f9fd0") if False else (0.24, "#e8483f")]
    pr = [(0, -0.08, OAK_DARK), (r * 0.96, -0.08, OAK_DARK), (r, -0.05, OAK), (r, 0.05, OAK), (r * 0.97, 0.085, OAK_LIGHT)]
    for i, (q, col) in enumerate(rings):
        if i:
            pr.append((q, 0.085, col))
        inner = rings[i + 1][0] if i < len(rings) - 1 else 0
        pr.append((inner, 0.085, mix(col, "#ffffff", 0.08)))
    turned(pr, OAK, c, (0, 0, 1), 20, b, 0.3)
    for q in (0.02, TAU / 3 + 0.1, TAU * 2 / 3 - 0.1, math.pi):  # joints of the boards
        d = A((math.sin(q), math.cos(q), 0))
        e = A((d[1], -d[0], 0)) * 0.006
        put(b, [A(c) + (0, 0, 0.088) + d * a + e * s for a in (0.24, 0.72) for s in (-1, 1)], [(0, 1, 3, 2)], [lin("#7a5a48")] * 4, normals=[(0, 0, 1)] * 4, shade=0)
    save("target", [("Body", h, (0, 0, 0), None), ("Board", b, (0, 0.62, 0), None)])


def balloon():
    """Origin at the end of the string; almost white, so that the game can colour it."""
    h = Heap()
    light, mid = "#f4f4f6", "#e2e3e8"
    turned([(0.0, 0.43, mid), (0.045, 0.40, "#c9cbd4"), (0.03, 0.445, mid), (0.09, 0.50, mid), (0.17, 0.60, mid), (0.205, 0.71, light), (0.185, 0.81, light), (0.11, 0.88, light), (0, 0.905, light)], light, around=14, h=h, shade=0.3)
    put(h, [(-0.095, 0.77, 0.165), (-0.075, 0.83, 0.13), (-0.125, 0.80, 0.115), (-0.14, 0.74, 0.13)], [(0, 1, 2, 3)], [lin("#ffffff")] * 4, normals=[(-0.4, 0.4, 0.8)] * 4, shade=0)
    rope([(0, 0.42, 0), (0.02, 0.30, 0), (-0.02, 0.15, 0.01), (0.0, 0.0, 0)], 0.007, "#a9adba", 3, h)
    save("balloon", [("Body", h, (0, 0, 0), None)])


def tin(color):
    h = Heap()
    r = 0.18
    dark = mix(color, "#30202a", 0.18)
    turned([(0, 0.0, IRON_DARK), (r * 0.94, 0.0, IRON_DARK), (r, 0.015, IRON_LIGHT), (r, 0.035, IRON), (r * 0.96, 0.045, IRON), (r * 0.96, 0.045, dark), (r * 0.97, 0.07, color), (r * 0.97, 0.39, color), (r * 0.96, 0.415, dark), (r * 0.96, 0.415, IRON), (r, 0.425, IRON), (r, 0.45, IRON_LIGHT), (r * 0.94, 0.46, "#eef2f7"), (r * 0.86, 0.46, IRON), (r * 0.84, 0.44, IRON), (0, 0.44, "#c4ccd8")],
           color, around=12, h=h, shade=0.35)
    for q in (0.0, math.pi):  # a cream label in front and behind
        ps = []
        for a, y in ((-0.62, 0.12), (0.62, 0.12), (0.62, 0.34), (-0.62, 0.34)):
            ps.append((a, y))
        v, nn = [], []
        for a in (-0.62, -0.2, 0.2, 0.62):
            for y in (0.12, 0.34):
                yy = y + (0.015 if abs(a) > 0.5 else -0.0) * (1 if y < 0.2 else -1)
                v.append((r * 1.005 * math.sin(q + a), yy, r * 1.005 * math.cos(q + a)))
                nn.append((math.sin(q + a), 0, math.cos(q + a)))
        put(h, v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(3)], [lin("#f1dcae"), lin("#fff3d0")] * 4, normals=nn, shade=0.1)
    return h


def table():
    h = Heap()
    for k in range(5):
        rbox((2.6 / 5 - 0.012, 0.12, 1.0), (-1.3 + 0.52 * (k + 0.5), 0.64, 0), mix(OAK, OAK_LIGHT, 0.25 + 0.4 * (k % 2)), 0.025, h=h)
    rbox((2.4, 0.12, 0.10), (0, 0.53, 0.38), OAK, 0.02, h=h)
    rbox((2.4, 0.12, 0.10), (0, 0.53, -0.38), OAK, 0.02, h=h)
    for x in (-1.08, 1.08):
        for z in (-0.35, 0.35):
            rbox((0.18, 0.60, 0.18), (x, 0.29, z), OAK_DARK, 0.03, h=h)
            h.set(lump((0.17, 0.15, 0.07), "#f8fbff", "#c3d8ef", 2, 7, 2, 0.1), (x, -0.005, z))
    save("table", [("Body", h, (0, 0, 0), None)])


def block():
    """Origin at the middle of the bottom."""
    h = Heap()
    rbox((0.8, 0.6, 0.6), (0, 0.3, 0), "#e6ebf2", 0.07, h=h, top="#ffffff", shade=0.35)
    for r in (np.eye(3), rot(math.pi / 2)):  # light corners like in glass
        z = 0.304 if r[0, 0] > 0.5 else 0.404
        x = 0.31 if r[0, 0] > 0.5 else 0.21
        put(h, [r @ p for p in A([(-x, 0.50, z), (-x, 0.34, z), (-x + 0.06, 0.34, z), (-x + 0.06, 0.44, z), (-x + 0.2, 0.44, z), (-x + 0.2, 0.50, z)])], [(0, 1, 2, 3), (0, 3, 4, 5)], [lin("#ffffff")] * 6, normals=[r @ (0, 0, 1)] * 6, shade=0)
    save("block", [("Body", h, (0, 0, 0), None)])


def tier(h, r, y, tall, seed, n=30):
    """A storey of a cream cake with drips."""
    sponge, cream = "#f6d489", "#fff3dc"
    turned([(r * 0.98, y, "#dca860"), (r, y + 0.02, sponge), (r, y + tall * 0.30, sponge), (r, y + tall * 0.30, "#f07a9a"), (r * 1.01, y + tall * 0.42, "#f58fab"), (r, y + tall * 0.42, sponge), (r, y + tall * 0.9, sponge)], sponge, around=n // 2, h=h, shade=0.35)
    v, c = [], []
    drip = [0.10 + 0.17 * (0.5 + 0.5 * math.cos(TAU * i / n * (n / 5) + seed)) + 0.05 * math.sin(i * 2.7 + seed) for i in range(n)]
    for k, (q, dy, col) in enumerate(((1.03, None, "#f0dcbc"), (1.08, 0.75, cream), (1.05, 0.12, cream), (0.95, -0.05, "#fffaf0"), (0.6, -0.055, "#fffaf0"))):
        for i in range(n):
            a = TAU * i / n
            yy = y + tall - (drip[i] * tall * 1.25 if dy is None else drip[i] * tall * dy if dy > 0.5 else dy)
            v.append((r * q * math.sin(a), yy, r * q * math.cos(a)))
            c.append(lin(col))
    v.append((0, y + tall + 0.055, 0))
    c.append(lin("#fffaf0"))
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(4) for i in range(n)] + [(4 * n + i, 4 * n + (i + 1) % n, 5 * n) for i in range(n)]
    put(h, v, f, A(c), shade=0.4)


def puff(h, r, at):
    turned([(r, 0, "#f0dcbc"), (r * 1.02, r * 0.35), (r * 0.72, r * 0.55, "#f3e2c6"), (r * 0.74, r * 0.80), (r * 0.42, r * 1.0, "#f3e2c6"), (r * 0.36, r * 1.25), (0, r * 1.75, "#ffffff")], "#fff6e6", at, around=7, h=h, shade=0.35)


def cake():
    h, top = Heap(), Heap()
    for k in range(3):
        q = TAU * k / 3 + 0.5
        turned([(0.22, -0.05, OAK_DARK), (0.19, 0.15, "#8a5a38"), (0.21, 0.24, OAK)], OAK, (0.62 * math.sin(q), 0, 0.62 * math.cos(q)), around=8, h=h)
    turned([(0.5, 0.20, "#8fa9c4"), (1.15, 0.24, "#a9c4de"), (1.24, 0.30, "#dcebf8"), (1.20, 0.335, "#f0f7fd"), (1.05, 0.31, "#cfe0f0"), (0, 0.31, "#cfe0f0")], "#cfe0f0", around=26, h=h, shade=0.35)
    tier(h, 0.95, 0.31, 0.72, 1.0)
    for k in range(9):
        q = TAU * k / 9 + 0.2
        puff(h, 0.13, (0.80 * math.sin(q), 1.06, 0.80 * math.cos(q)))
    tier(top, 0.60, 0.0, 0.62, 2.0, 24)
    turned([(0.46, 0.65, "#f0dcbc"), (0.44, 0.74), (0.36, 0.77, "#f3e2c6"), (0.32, 0.86), (0.22, 0.88, "#f3e2c6"), (0.18, 0.94), (0, 0.95, "#ffffff")], "#fff6e6", around=16, h=top, shade=0.35, wobble=lambda a, k: 1 + 0.05 * math.cos(a * 5 + k))
    orb(0.15, "#d81f3a", (0, 1.03, 0), 11, 7, top, "#7d0f24")
    orb(0.035, "#ffc9d0", (0.055, 1.12, 0.09), 5, 3, top)
    rope([(0, 1.16, 0), (0.03, 1.28, 0), (0.12, 1.37, 0)], 0.018, "#6b3a22", 5, top)
    save("cake", [("Body", h, (0, 0, 0), None), ("Top", top, (0, 1.07, 0), None)])


def cream_blob():
    """A splash of cream, its face to +z, its back flat at z = 0."""
    h = Heap()
    n = 18
    v, c = [], []
    for k, z, col in ((1.0, 0.0, "#ead9c0"), (0.90, 0.04, "#fff4e0"), (0.48, 0.08, "#fffaf0")):
        for i in range(n):
            a = TAU * i / n
            r = 0.255 + 0.042 * math.cos(a * 5 + 0.6) + 0.022 * math.sin(a * 2 + 1.0)
            r = r * k + (1 - k) * 0.05
            v.append((r * math.sin(a), r * math.cos(a), z))
            c.append(lin(col))
    v.append((0.02, 0.03, 0.095))
    c.append(lin("#ffffff"))
    put(h, v, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(2) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)], A(c), shade=0.3)
    save("cream_blob", [("Body", h, (0, 0, 0), None)])


ALL = {"range_field": range_field, "snowman": snowman, "target": target, "balloon": balloon, "tin": lambda: save("tin", [("Body", tin("#dd4a42"), (0, 0, 0), None)]),
       "tin_b": lambda: save("tin_b", [("Body", tin("#3f86c0"), (0, 0, 0), None)]), "tin_c": lambda: save("tin_c", [("Body", tin("#f2b62e"), (0, 0, 0), None)]), "table": table, "block": block, "cake": cake, "cream_blob": cream_blob}

if __name__ == "__main__":
    run(ALL)
