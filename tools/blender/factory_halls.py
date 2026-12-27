"""The four growing halls of the factory of inventions (docs/references/factory_halls.jpg, factory_hall.jpg): assets/models/factory/hall_0..3.glb.
The floor goes from (0, 0) to (W, H), walls only behind (z < 0) and on the left (x < 0), the yard with its parking places and the inlet for the boat on the right.
Usage: tools/blender/build.sh "factory_halls.py [hall_0 ...]" """
import math
import os
import random
import sys

import numpy as np
from mathutils.geometry import delaunay_2d_cdt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from factory_inventions import (A, BLUE, GOLD, GOLD_DARK, GOLD_LIGHT, GREEN, IRON, IRON_DARK, IRON_LIGHT, OAK, OAK_DARK, OAK_LIGHT, SNOW, SNOW_DARK, TAU, TEAL, TEAL_DARK, YELLOW, Heap,  # noqa: E402,F401
                                disc, lathe, lin, lump, mix, orb, post, prism, put, rbox, rope, rot, run, save, smooth, snow_strip, solid, turned)
from sea_land import far, loop, outward, wave, within  # noqa: E402

SIZES = ((12, 8), (16, 10), (20, 12), (24, 14))
CREAM, CREAM_DARK = "#fff0cd", "#f6dcab"
STONE, STONE_DARK, STONE_LIGHT = "#a3abb8", "#767f90", "#c6cdd7"
BRICK, BRICK_DARK, BRICK_LIGHT, MORTAR = "#c8583f", "#a3402f", "#e07a58", "#8f4a3c"
GLASS, GLASS_LIGHT = "#7cc9ee", "#d8f4ff"


# --- the ground ---

def floor(w, d):
    """Tiles of 1 m with soft shadows along the walls."""
    h = Heap()
    e = 0.018
    v, f, c = [], [], []
    for i in range(w):
        for k in range(d):
            m = len(v)
            tone = 1 + 0.018 * math.sin(i * 2.3 + k * 4.1)
            base = lin("#f8ebd3" if (i + k) % 2 else "#c3dae6") * tone
            for x, z in ((i + e, k + e), (i + e, k + 1 - e), (i + 1 - e, k + 1 - e), (i + 1 - e, k + e)):
                near = min(x * 1.1, z)
                v.append((x, 0, z))
                c.append(base * (0.80 + 0.20 * float(smooth(-0.3, 1.3, near))))
            f.append((m, m + 1, m + 2, m + 3))
    put(h, v, f, A(c), normals=[(0, 1, 0)] * len(v), shade=0)
    v = [(-0.05, -0.012, -0.05), (-0.05, -0.012, d + 0.05), (w + 0.05, -0.012, d + 0.05), (w + 0.05, -0.012, -0.05)]
    return put(h, v, [(0, 1, 2, 3)], [lin("#b3c2cc")] * 4, normals=[(0, 1, 0)] * 4, shade=0)


def ground(w, d, night=False):
    """The snowy island with its cliffs, the paved yard, the inlet and the pier."""
    h = Heap()
    rnd = random.Random(w)
    m = d / 2
    snow, dark = "#e8f1fa", "#b8d0ea"
    # the edge of the island; the inlet is the step at its lower right corner
    line = [(-3.4, d + 2.2), (-0.5, d + 3.2), (w * 0.33, d + 2.7), (w * 0.7, d + 3.3), (w + 0.1, max(d, m + 6) + 1.5), (w + 1.1, m + 6.5), (w + 1.25, m + 4.6), (w + 1.3, m + 2.9), (w + 2.0, m + 2.3), (w + 4.5, m + 2.2),
            (w + 7.0, m + 2.4), (w + 8.6, m + 1.4), (w + 8.3, m - 2.5), (w + 8.9, m - 5.5), (w + 7.2, m - 8.2), (w + 2.5, -4.2), (w * 0.62, -3.6), (w * 0.3, -4.5), (-2.6, -3.9), (-4.6, -1.5), (-3.9, d * 0.35), (-4.7, d * 0.75)]
    k = 1.0 if w < 24 else 1.25  # the biggest island has to save triangles
    ring = loop(line, 0.85 * k)
    yard = [(w, m - 6), (w + 7, m - 6), (w + 7, m + 2), (w + 1, m + 2), (w + 1, m + 6), (w, m + 6)]
    hole = [(-0.32, -0.32), (w, -0.32), (w, m - 6), *yard[1:5], (w, m + 6)] + ([(w, d + 0.32)] if d + 0.32 < m + 6 else [])
    hole = [(-0.32, -0.32), (w, -0.32)] + ([(w, m - 6)] if m - 6 > -0.32 else [])
    if m - 6 < -0.32:
        hole = [(-0.32, -0.32), (w, -0.32), (w, m - 6)]
    hole += [(w + 7, m - 6), (w + 7, m + 2), (w + 1, m + 2), (w + 1, m + 6), (w, m + 6)]
    hole += [(w, d + 0.32), (-0.32, d + 0.32)]

    def rect(x, z, x0, z0, x1, z1):
        return np.hypot(np.maximum(np.maximum(x0 - x, x - x1), 0), np.maximum(np.maximum(z0 - z, z - z1), 0))

    def top(q):
        x, z = q[:, 0], q[:, 1]
        a = rect(x, z, w, m - 6, w + 7, m + 2)
        b = rect(x, z, w, m - 6, w + 1, m + 6)
        yard_ = np.minimum(a, b)
        hall = rect(x, z, -0.3, -0.3, w + 0.3, d + 0.3)
        front = smooth(-1.0, 1.0, z - d * 0.8)
        y = 0.10 + 0.13 * wave(x, z, 4.6, 1.0) - 0.33 * front + 0.30 * np.exp(-((hall - 0.4) / 0.9) ** 2) * (1 - front)
        y = y * smooth(0, 1.6, yard_) + 0.045 * (1 - smooth(0, 1.6, yard_))
        edge = far(q, ring)
        return y - 0.16 * (1 - smooth(0, 1.2, edge))

    pts, edges = [], []

    def add(ps, close=True):
        n = len(pts)
        pts.extend(map(tuple, ps))
        edges.extend((n + i, n + (i + 1) % len(ps)) for i in range(len(ps)))
    add(ring)
    fine = []
    for i, a in enumerate(hole):
        b = hole[(i + 1) % len(hole)]
        k = max(1, round(math.dist(a, b) / 1.0))
        fine += [(a[0] + (b[0] - a[0]) * t / k, a[1] + (b[1] - a[1]) * t / k) for t in range(k)]
    add(fine)
    lo, hi = ring.min(0), ring.max(0)
    spots = A([(lo[0] + (i + 0.5 * (j % 2) + rnd.uniform(-0.2, 0.2)) * 1.25 * k, lo[1] + (j + rnd.uniform(-0.2, 0.2)) * 1.1 * k) for i in range(int((hi[0] - lo[0]) / 1.25 / k) + 2) for j in range(int((hi[1] - lo[1]) / 1.1 / k) + 2)])
    spots = spots[within(spots, ring) & ~within(spots, fine)]
    spots = spots[(far(spots, ring) > 0.6) & (far(spots, fine) > 0.5)]
    pts += list(map(tuple, spots))
    flat, _, faces, *_ = delaunay_2d_cdt([(float(x), float(z)) for x, z in pts], edges, [], 0, 1e-3)
    flat = A([tuple(q) for q in flat])
    faces = A([f for f in faces])
    mid = flat[faces].mean(1)
    faces = faces[within(mid, ring) & ~within(mid, fine)]
    y = top(flat)
    y[far(flat, fine) < 0.01] = -0.015
    k = 0.5 + 0.5 * wave(flat[:, 0], flat[:, 1], 3.4, 2.0)
    col = mix(snow, dark, np.clip(k * 1.3 - 0.55, 0, 1) * 0.75)
    hall = rect(flat[:, 0], flat[:, 1], -0.3, -0.3, w + 0.3, d + 0.3)
    col = col * (1 - 0.20 * np.exp(-hall / 0.55))[:, None] * A((0.94, 0.98, 1.0)) ** np.exp(-hall / 0.55)[:, None]
    put(h, np.stack([flat[:, 0], y, flat[:, 1]], 1), [tuple(f) for f in faces], col, up=True, shade=0.25)
    # soft edge and ice cliffs
    n = outward(ring)
    c = len(ring)
    e = top(ring)
    rows = [(0.0, e, snow, 1), (0.24, e - 0.12, snow, 1), (0.30, e - 0.34 - A([0.16 * math.sin(i * 1.7) * (i % 2) for i in range(c)]), "#c3daf2", 0)]
    v = [(x + a * o, yy, z + b * o) for o, ys, _, _ in rows for (x, z), (a, b), yy in zip(ring, n, ys)]
    f = [(r * c + i, r * c + (i + 1) % c, (r + 1) * c + (i + 1) % c, (r + 1) * c + i) for r in range(2) for i in range(c)]
    nn = [A((a * s, 1 - s * 0.7, b * s)) / np.linalg.norm((a * s, 1 - s * 0.7, b * s)) for s in (0.1, 0.8, 1.2) for a, b in n]
    put(h, v, f, A([lin(col_) for _, _, col_, _ in rows for _ in range(c)]), normals=nn, shade=0.3)
    jag = A([(0.22 if (i // 2) % 2 else 0.0) + rnd.uniform(-0.04, 0.08) for i in range(c)])
    levels = [(0.16 + jag * 0.4, e - 0.28), (0.24 + jag, np.full(c, -0.85) + A([rnd.uniform(-0.1, 0.1) for _ in range(c)])), (0.42 + jag * 1.2, np.full(c, -1.6))]
    v = [(x + a * o, yy, z + b * o) for os_, ys in levels for (x, z), (a, b), o, yy in zip(ring, n, os_, ys)]
    f, cs = [], []
    for r in range(2):
        for i in range(c):
            f.append((r * c + i, r * c + (i + 1) % c, (r + 1) * c + (i + 1) % c, (r + 1) * c + i))
            t = 0.5 + 0.5 * math.sin((i // 2) * 2.4 + r)
            cs.append(mix(mix("#a9dcf3", "#6fb9e2", t), "#3f97cc", 0.55 * r))
    put(h, v, f, A(cs), flat=True, shade=0.25)
    # the yard: slabs, white marks, snow over its edges
    v = [(x, -0.012, z) for x, z in yard]
    put(h, [(x, -0.012, z) for x, z in ((w, m - 6), (w + 7, m - 6), (w + 7, m + 2), (w, m + 2))], [(0, 1, 2, 3)], [lin("#a5b6c9")] * 4, up=True, shade=0)
    put(h, [(x, -0.012, z) for x, z in ((w, m + 2), (w + 1, m + 2), (w + 1, m + 6), (w, m + 6))], [(0, 1, 2, 3)], [lin("#a5b6c9")] * 4, up=True, shade=0)
    for i in range(7):
        for k_ in range(12):
            if i >= 1 and k_ >= 8:
                continue
            x, z, q = w + i, m - 6 + k_, 0.025
            t = rnd.random()
            put(h, [(x + q, 0, z + q), (x + q, 0, z + 1 - q), (x + 1 - q, 0, z + 1 - q), (x + 1 - q, 0, z + q)], [(0, 1, 2, 3)], [mix("#c9d6e4", "#dbe6f1", t)] * 4, normals=[(0, 1, 0)] * 4, shade=0)

    def mark(x0, z0, x1, z1):
        put(h, [(x0, 0.012, z0), (x0, 0.012, z1), (x1, 0.012, z1), (x1, 0.012, z0)], [(0, 1, 2, 3)], [lin("#ffffff")] * 4, normals=[(0, 1, 0)] * 4, shade=0)
    for z in (m - 5.35, m - 1.75, m + 1.6):
        mark(w + 1.55, z - 0.05, w + 6.3, z + 0.05)
        for s in ((1,) if z < m - 5 else (-1,) if z > m + 1 else (-1, 1)):
            mark(w + 1.55, min(z, z + s * 0.6), w + 1.65, max(z, z + s * 0.6))
    rnd2 = random.Random(5)
    rim = [(w + 7.25, m - 5.4 + 1.7 * k) for k in range(5)] + [(w + 1.9 + 1.7 * k, m - 6.25) for k in range(4)] + [(w + 3.4 + 1.7 * k, m + 2.2) for k in range(3)] + [(w + 0.4, m + 6.1), (w + 1.9, m + 2.35), (w + 1.0, m + 6.2)]
    for i, (x, z) in enumerate(rim):
        r = rnd2.uniform(0.7, 1.25) * (0.55 if i > 11 else 1)
        x, z = x + rnd2.uniform(-0.15, 0.25) * (i < 5), z + rnd2.uniform(-0.15, 0.15)
        h.set(lump((r, r * rnd2.uniform(0.45, 0.7), rnd2.uniform(0.05, 0.09)), "#e8f1fa", "#d3e3f4", i + 3, 10, 2, 0.17, kind="paint", low=-0.05), (x, -0.005, z), (LEFT if i < 5 else 0) + rnd2.uniform(-0.3, 0.3))
    # the pier on the left of the inlet
    for k in range(9):
        z = m + 2.95 + 0.42 * k
        rbox((0.86, 0.09, 0.38), (w + 1.40 + 0.02 * math.sin(k * 5), -0.02, z), mix(OAK, OAK_LIGHT, 0.3 + 0.6 * ((k * 7) % 5) / 4), 0.025, 0.02 * math.sin(k * 3), h=h)
    put(h, [(w + 1.05, -0.07, m + 2.8), (w + 1.05, -0.07, m + 6.4), (w + 1.75, -0.07, m + 6.4), (w + 1.75, -0.07, m + 2.8)], [(0, 1, 2, 3)], [lin("#5d3a24")] * 4, up=True, shade=0)
    for k, z in enumerate((m + 2.75, m + 4.5, m + 6.4)):
        for x in ((w + 1.85,) if k < 2 else (w + 0.95, w + 1.85)):
            post((x, -1.7, z), (x, 0.32, z), 0.11, "#a5693a", 7, "#e2b47c", h=h)
            h.set(lump((0.15, 0.15, 0.12), SNOW, SNOW_DARK, k, 7, 2, 0.05), (x, 0.31, z))
    # stones of snow and ice
    stones = [(-1.9, d * 0.62, 0.42), (-2.7, d * 0.3, 0.3), (-1.4, d + 1.3, 0.34), (-0.9, d + 1.75, 0.16), (w * 0.28, d + 1.7, 0.30), (w * 0.32, d + 1.4, 0.13), (w * 0.62, d + 2.0, 0.24), (w * 0.86, d + 1.6, 0.36), (w * 0.89, d + 2.1, 0.15),
              (w + 7.9, m - 3.4, 0.36), (w + 7.8, m + 0.3, 0.2)]
    for i, (x, z, r) in enumerate(stones):
        h.set(lump((r, r * 0.85, r * 0.72), "#f6fbff", "#a9c9e4", i + 1, 7, 3, 0.18, True, "paint", -0.2), (x, float(top(A([[x, z]]))[0]) - 0.03, z), i)
    return h


# --- parts of the walls: u along the wall, y up, z = 0 the edge of the floor, everything at z < 0 ---

def panel(h, u0, u1, y0, y1, z, low, high, cols=1):
    """A flat piece of plaster, darker below."""
    v, c = [], []
    for i in range(cols + 1):
        u = u0 + (u1 - u0) * i / cols
        for y, q in ((y0, low), (y1, high)):
            v.append((u, y, z))
            c.append(lin(q))
    put(h, v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(cols)], A(c), normals=[(0, 0, 1)] * len(v), shade=0)


def poly(h, pts, z, color, middle=None):
    m = middle or tuple(A(pts, float).mean(0))
    v = [(*m, z)] + [(*p, z) for p in pts]
    c = lin(color) if isinstance(color, str) else color
    put(h, v, [(0, 1 + i, 1 + (i + 1) % len(pts)) for i in range(len(pts))], [c] * len(v), normals=[(0, 0, 1)] * len(v), shade=0)


def bar(h, a, b, wide, z0, z1, color, bevel=0.03, top=None):
    """A beam from (u, y) to (u, y)."""
    a, b = A(a, float), A(b, float)
    d = b - a
    long = float(np.hypot(*d))
    rbox((long, wide, z1 - z0), (*((a + b) / 2), (z0 + z1) / 2), color, bevel, roll=math.atan2(d[1], d[0]), h=h, top=top)


def arch_line(u, wide, tall, n=8, y0=0.0):
    r = wide / 2
    return [(u - r, y0)] + [(u - r * math.cos(math.pi * i / n), tall - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(u + r, y0)]


def band(h, line, wide, z0, z1, color, light=None, inner=True):
    """A frame along an open line (u, y), wide metres to its left side (outside of an arch from left to right)."""
    p = A(line, float)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    q = p + n * wide
    m = len(p)
    e = 0.03
    rows = [(p, z0, -n, 0, color), (p, z1 - e, -n, 0, color), (p + n * e, z1, n * 0, 1, light or color), (q - n * e, z1, n * 0, 1, light or color), (q, z1 - e, n, 0, color), (q, z0, n, 0, color)]
    v, nn, c, f = [], [], [], []
    for k, (r, z, s, front, col) in enumerate(rows):
        for i in range(m):
            v.append((*r[i], z))
            nn.append((*s[i], front) if front else (*s[i], 0.15))
            c.append(lin(col))
    for k in range(len(rows) - 1):
        f += [(k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i) for i in range(m - 1)]
    nn = A(nn) / np.linalg.norm(nn, axis=1, keepdims=True)
    return put(h, v, f, A(c), normals=nn, shade=0.4)


def round_window(h, u, y, r, z, frame, light=None, cross=True):
    n = 12
    ring = [(u + r * math.cos(TAU * i / n), y + r * math.sin(TAU * i / n)) for i in range(n)]
    v = [(u, y, z)] + [(*p, z) for p in ring]
    c = [lin(GLASS)] + [mix(GLASS, GLASS_LIGHT, 0.5 + 0.5 * math.sin(TAU * i / n + 0.8)) for i in range(n)]
    put(h, v, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], A(c), normals=[(0, 0, 1)] * (n + 1), shade=0)
    turned([(r * 1.32, -0.02), (r * 1.32, 0.05), (r * 1.26, 0.10, light), (r * 1.10, 0.11, light), (r * 1.0, 0.07), (r * 0.97, 0)], frame, (u, y, z), (0, 0, 1), n, h, 0.4)
    if cross:
        for a, b in (((r * 1.96, 0.055, 0.04), (u, y, z + 0.03)), ((0.055, r * 1.96, 0.04), (u, y, z + 0.03))):
            put(h, [(b[0] - a[0] / 2, b[1] - a[1] / 2, b[2]), (b[0] + a[0] / 2, b[1] - a[1] / 2, b[2]), (b[0] + a[0] / 2, b[1] + a[1] / 2, b[2]), (b[0] - a[0] / 2, b[1] + a[1] / 2, b[2])], [(0, 1, 2, 3)], [lin(light or frame)] * 4, normals=[(0, 0, 1)] * 4, shade=0)


def bricks(h, u0, u1, y0, y1, z, seed=1, long=0.5, high=0.24, colors=(BRICK, BRICK_DARK, BRICK_LIGHT), mortar=MORTAR, skip=None):
    """A flat wall of bricks. skip(u, y) = nothing here."""
    rnd = random.Random(seed)
    put(h, [(u0, y0, z - 0.012), (u1, y0, z - 0.012), (u1, y1, z - 0.012), (u0, y1, z - 0.012)], [(0, 1, 2, 3)], [lin(mortar)] * 4, normals=[(0, 0, 1)] * 4, shade=0)
    rows = max(1, round((y1 - y0) / high))
    q = (y1 - y0) / rows
    v, c, f = [], [], []
    e = 0.02
    for r in range(rows):
        n = max(1, round((u1 - u0) / long))
        w = (u1 - u0) / n
        cuts = [u0] + [u0 + w * (i + (0.5 if r % 2 else 1.0)) for i in range(n - (0 if r % 2 else 1))] + [u1]
        for a, b in zip(cuts, cuts[1:]):
            if b - a < 0.06 or (skip and skip((a + b) / 2, y0 + q * (r + 0.5))):
                continue
            t = rnd.random()
            col = mix(colors[0], colors[1], max(0, 0.45 - t) * 1.6) if t < 0.5 else mix(colors[0], colors[2], (t - 0.5) * 1.1)
            k = len(v)
            v += [(a + e, y0 + q * r + e, z), (b - e, y0 + q * r + e, z), (b - e, y0 + q * (r + 1) - e, z), (a + e, y0 + q * (r + 1) - e, z)]
            c += [col * 0.94, col * 0.94, col * 1.05, col * 1.05]
            f.append((k, k + 1, k + 2, k + 3))
    return put(h, v, f, A(c), normals=[(0, 0, 1)] * len(v), shade=0)


def brick_box(h, size, at, seed=1, sides="frl", cap=None, snow=0.0, **more):
    """A pillar of bricks; at = the middle of its foot. sides: which ones have bricks (f, r, l, b)."""
    w, y, d = size
    for s in sides:
        a = {"f": 0, "r": math.pi / 2, "b": math.pi, "l": -math.pi / 2}[s]
        one = Heap()
        half = (w if s in "fb" else d) / 2
        bricks(one, -half, half, 0, y, (d if s in "fb" else w) / 2, seed + ord(s), **more)
        h.set(one, at, a)
    top = at[1] + y
    if cap:
        rbox((w + 0.16, 0.2, d + 0.16), (at[0], top + 0.1, at[2]), cap, 0.04, h=h)
        top += 0.2
    if snow:
        h.set(lump((w * 0.60, d * 0.60, snow), SNOW, SNOW_DARK, seed, 10, 3, 0.05, low=-0.25), (at[0], top, at[2]))


def chimney(h, x, z, r, tall, seed=1, y=0.0, top=(STONE_DARK, STONE_LIGHT), around=12, slim=0.8, snow=True, brick=0.30):
    """A round chimney of bricks; returns the place of its smoke."""
    rnd = random.Random(seed)
    rows = round(tall / brick)
    v, c, f = [], [], []
    for k in range(rows):
        for i in range(around):
            a0, a1 = (TAU * (i + 0.5 * (k % 2) + s) / around for s in (0.03, 0.97))
            t0, t1 = (k + 0.04) / rows, (k + 0.96) / rows
            t = rnd.random()
            col = mix(BRICK, BRICK_DARK, max(0, 0.5 - t) * 1.5) if t < 0.5 else mix(BRICK, BRICK_LIGHT, (t - 0.5) * 1.1)
            m = len(v)
            for a, t_ in ((a0, t0), (a1, t0), (a1, t1), (a0, t1)):
                q = r * (1 - (1 - slim) * t_)
                v.append((x + q * math.sin(a), y + tall * t_, z + q * math.cos(a)))
                c.append(col)
            f.append((m, m + 1, m + 2, m + 3))
    mid = A((x, 0, z))
    n = [(p - mid) * (1, 0, 1) for p in A(v)]
    put(h, v, f, A(c), normals=[p / np.linalg.norm(p) for p in n], shade=0.4)
    q = r * slim
    turned([(r * 0.965, 0), (q * 0.965, tall)], MORTAR, (x, y, z), around=around, h=h)
    turned([(q * 1.0, tall - 0.05), (q * 1.28, tall), (q * 1.28, tall), (q * 1.30, tall + 0.34), (q * 1.22, tall + 0.40), (q * 1.22, tall + 0.40, top[1]), (q * 0.82, tall + 0.40, top[1]), (q * 0.82, tall + 0.40, "#3b3f4c"), (q * 0.7, tall + 0.12, "#2b2e38"), (0, tall + 0.12, "#2b2e38")],
           top[0], (x, y, z), around=around, h=h)
    if snow:
        snow_strip([(x + q * 1.05 * math.sin(a), y + tall + 0.38, z + q * 1.05 * math.cos(a)) for a in np.linspace(2.2, 4.6, 6)], 0.26, 0.12, h, side=(0.7, 0, 0.7), drip=0.05, seed=seed)
    return (x, y + tall + 0.45, z)


def lamp(h, glow, u, y, z, light="#ffd766", size=1.0, arm=True, color="#4b4f5c"):
    """A lantern on a wall, flat enough to stay outside of the floor."""
    s = size
    if arm:
        rbox((0.12 * s, 0.26 * s, 0.05), (u, y + 0.40 * s, z - 0.13 * s), color, 0.015, h=h)
        rope([(u, y + 0.44 * s, z - 0.12 * s), (u, y + 0.52 * s, z - 0.05 * s), (u, y + 0.44 * s, z + 0.0)], 0.025 * s, color, 4, h)
    turned([(0.03, 0.36 * s), (0.05 * s, 0.30 * s), (0.17 * s, 0.18 * s), (0.17 * s, 0.13 * s), (0, 0.13 * s)], color, (u, y, z), around=6, h=h)
    turned([(0, -0.20 * s), (0.10 * s, -0.20 * s), (0.12 * s, -0.14 * s), (0, -0.14 * s)], color, (u, y, z), around=6, h=h)
    glow.set(lathe([(0.095 * s, -0.15 * s), (0.135 * s, 0.14 * s)], [mix(light, "#ff9d2e", 0.15), mix(light, "#ffffff", 0.45)], 6, kind="glow"), (u, y, z))
    for i in range(6):
        a = TAU * i / 6
        rope([(u + 0.10 * s * math.cos(a), y - 0.15 * s, z + 0.10 * s * math.sin(a)), (u + 0.145 * s * math.cos(a), y + 0.14 * s, z + 0.145 * s * math.sin(a))], 0.012 * s, color, 3, h)


def bunting(h, a, b, down, count, colors=("#e8504a", "#58b86a", YELLOW, BLUE, "#ff9a3c"), size=0.34, side=1):
    """Little flags on a string from a to b."""
    a, b = A(a, float), A(b, float)
    line = [a + (b - a) * t - A((0, down * 4 * t * (1 - t), 0)) for t in np.linspace(0, 1, count * 2 + 1)]
    rope(line[::2], 0.018, "#fff3d8", 3, h)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.cross(d, (0, 1, 0)) * side
    for k in range(count):
        p = line[2 * k + 1]
        c = lin(colors[k % len(colors)])
        w = np.linalg.norm(b - a) / count * 0.40
        t = d * w + A((0, (line[2 * k + 2] - line[2 * k])[1] * 0.4, 0))
        put(h, [p - t, p + t, p - (0, size, 0) + n * 0.03], [(0, 1, 2)], [c, c, c * 0.86], normals=[n] * 3, shade=0)


def pennant(h, x, y, z, tall, color, long=0.9, high=0.5, pole=GOLD, side=1, r=0.045):
    """A pole with a waving flag; y = its foot."""
    post((x, y, z), (x, y + tall, z), r, pole, 6, h=h)
    orb(r * 2.1, GOLD_LIGHT, (x, y + tall + r, z), 7, 4, h, GOLD_DARK)
    n = 5
    v, c = [], []
    for i in range(n + 1):
        t = i / n
        yy = y + tall - 0.12 + 0.09 * math.sin(t * 6)
        for q in (0, 1):
            v.append((x + side * long * t, yy - high * (0.5 * t + q * (1 - t * (0.75 if i == n else 0.62))), z + 0.07 * math.sin(t * 7) * t))
            c.append(lin(color) * (0.88 + 0.16 * math.sin(t * 6)))
    v[-1], v[-2] = (x + side * long * 0.8, v[-2][1] - high * 0.12, z), v[-2]
    put(h, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], A(c), normals=[(0, 0.2, 0.98)] * len(v), shade=0)


def curb(h, w, d, color, light, base, height=0.30, gap=None, post_color=None, knob=None):
    """The low edge in front and on the right; the right side is open for goods round the middle. gap = the steps in front (u0, u1)."""
    m = d / 2
    pc = post_color or color

    def piece(a, b, x=None):
        c, long = (a + b) / 2, b - a
        if x is None:
            rbox((long, 0.24, 0.30), (c, -0.16, d + 0.17), base, 0.03, h=h)
            rbox((long, height - 0.05, 0.22), (c, (height - 0.05) / 2, d + 0.16), color, 0.04, h=h, top=light)
        else:
            rbox((0.22, height - 0.05, long), (w + 0.16, (height - 0.05) / 2, c), color, 0.04, h=h, top=light)

    def stake(x, z):
        rbox((0.32, height + 0.22, 0.32), (x, (height + 0.05) / 2 - 0.08, z), pc, 0.05, h=h, top=light)
        if knob:
            orb(0.13, GOLD_LIGHT, (x, height + 0.0, z), 8, 5, h, GOLD_DARK)
    g0, g1 = gap
    piece(-0.3, g0)
    piece(g1, w + 0.3)
    piece(0.0, m - 2.05, w)
    piece(m + 2.05, d + 0.1, w)
    for x in (g0, g1, w + 0.17):
        stake(x, d + 0.17)
    stake(w + 0.17, m - 2.15)
    stake(w + 0.17, m + 2.15)
    for k in range(2):  # steps down to the snow
        rbox((g1 - g0 - 0.3, 0.16, 0.42), ((g0 + g1) / 2, -0.10 - 0.09 * k, d + 0.24 + 0.36 * k), base, 0.03, h=h, top=STONE_LIGHT if base != OAK else OAK_LIGHT)
    if not knob:
        for a, b, s in ((0.3, g0 - 1.2, 1), (g1 + 0.6, g1 + (w - g1) * 0.45, 2), (g1 + (w - g1) * 0.62, w - 0.6, 3)):
            if b - a > 0.6:
                snow_strip([(x, height - 0.04, d + 0.16) for x in np.linspace(a, b, max(4, round((b - a) / 0.5)))], 0.27, 0.09, h, seed=s, drip=0.07)


def timber(long, s, seed=1, high=2.8, gable=None, door=None, windows=(), every=2.9, lamps=(), glow=None):
    """A half-timbered wall from u = 0 to long. s = the look: wall, wall_low, wood, light, dark, lower ("logs" or "planks"), plank.
    gable = (u0, u1, apex); door = (u, wide, tall, kind)."""
    h = Heap()
    zp, zb = -0.34, -0.42
    e = 0.30
    # behind: one plain board
    put(h, [(-e, -0.3, zb), (long + e, -0.3, zb), (long + e, high, zb), (-e, high, zb)], [(0, 3, 2, 1)], [lin(s["dark"])] * 4, normals=[(0, 0, -1)] * 4, shade=0)
    panel(h, 0, long, 0.0, high, zp, s["wall_low"], s["wall"], 1)
    du = [door[0] - door[1] / 2 - 0.16, door[0] + door[1] / 2 + 0.16] if door else None
    n = max(2, round(long / every))
    posts = [long * i / n for i in range(n + 1)]
    if door:
        posts = [p for p in posts if not du[0] - 0.45 < p < du[1] + 0.45]
    # the lower third
    parts = [(0, long)] if not door else [(0, du[0]), (du[1], long)]
    for a, b in parts:
        if s["lower"] == "logs":
            for k in range(3):
                post((a, 0.16 + 0.27 * k, -0.24), (b, 0.16 + 0.27 * k, -0.24), 0.155, mix(s["wood"], s["light"], 0.15 + 0.25 * k), 7, h=h)
        else:
            m = max(1, round((b - a) / 0.42))
            for k in range(m):
                u0, u1 = a + (b - a) * k / m, a + (b - a) * (k + 1) / m
                c = mix(s["plank"], s.get("plank_light", OAK_LIGHT), 0.35 * ((k * 3) % 4) / 3)
                panel(h, u0 + 0.018, u1 - 0.018, 0.12, 0.86, -0.26, c * 0.9, c)
            panel(h, a, b, 0.0, 0.9, -0.275, mix(s["plank"], "#1f2b3a", 0.5), mix(s["plank"], "#1f2b3a", 0.5))
            bar(h, (a, 0.92), (b, 0.92), 0.16, -0.36, -0.12, s["wood"], top=s["light"])
            bar(h, (a, 0.08), (b, 0.08), 0.16, -0.36, -0.12, s["wood"])
    if s["lower"] == "logs":
        rnd = random.Random(seed)
        for k in range(round(long / 2.2)):
            u = rnd.uniform(0.5, long - 0.5)
            if door and du[0] - 0.5 < u < du[1] + 0.5:
                continue
            snow_strip([(u + q, 0.80, -0.20) for q in np.linspace(-0.28, 0.28, 4)], 0.24, 0.08, h, seed=k, drip=0.04)
    # posts, beams, braces
    bar(h, (-e, high - 0.14), (long + e, high - 0.14), 0.30, -0.46, -0.02, s["wood"], 0.05, s["light"])
    for p in posts:
        if 0.1 < p < long - 0.1:
            bar(h, (p, 0), (p, high - 0.2), 0.26, -0.38, -0.06, s["wood"], 0.04)
        for q in (-1, 1):
            u = p + q * 0.10
            if 0 < u + q * 0.6 < long and not (door and du[0] - 0.35 < u + q * 0.6 < du[1] + 0.35):
                bar(h, (u, high - 0.98), (u + q * 0.66, high - 0.26), 0.15, -0.34, -0.14, mix(s["wood"], s["light"], 0.25), 0.025)
    for u, y, r in windows:
        round_window(h, u, y, r, zp + 0.02, s.get("frame", s["wood"]), s.get("frame_light", s["light"]))
    if gable:
        u0, u1, apex = gable
        mid = (u0 + u1) / 2
        base = high - 0.05
        rows = [(u0 + 0.1, base), (u1 - 0.1, base), (mid, apex - 0.1)]
        poly(h, rows, zp, s.get("gable", s["wall"]), (mid, base + 0.5))
        put(h, [(u0, base, zb), (u1, base, zb), (mid, apex, zb)], [(0, 2, 1)], [lin(s["dark"])] * 3, normals=[(0, 0, -1)] * 3, shade=0)
        slope = (apex - base) / ((u1 - u0) / 2)
        if s.get("boards"):
            for u in np.arange(u0 + 0.5, u1 - 0.3, 0.42):
                y = base + slope * ((u1 - u0) / 2 - abs(u - mid)) - 0.2
                if y > base + 0.12:
                    panel(h, u - 0.018, u + 0.018, base, y, zp + 0.012, s["dark"], s["dark"])
        for q in (-1, 1):
            a = (mid + q * ((u1 - u0) / 2 + 0.35), base - slope * 0.35)
            bar(h, a, (mid - q * 0.05, apex + 0.05), 0.30, -0.56, -0.0, s["wood"], 0.05)
            t = 0.52
            foot = (mid + q * 0.12, base + 0.15)
            tip = (mid + q * (u1 - u0) / 2 * 0.36, base + (apex - base) * 0.60)
            bar(h, foot, tip, 0.17, -0.36, -0.12, mix(s["wood"], s["light"], 0.25), 0.025)
            for t0, t1, k in ((0.02, 0.40, 1), (0.55, 0.92, 2)) if q < 0 else ((0.10, 0.62, 3), (0.80, 0.97, 4)):
                pts = [(mid + q * ((u1 - u0) / 2 + 0.3) * (1 - t), base + 0.17 + (apex - base + 0.0) * t - slope * 0.3 * (1 - t) + 0.05, -0.28) for t in np.linspace(t0, t1, max(4, round((t1 - t0) * (u1 - u0) * 1.0)))]
                snow_strip(pts, 0.60, 0.17, h, seed=k + seed, drip=0.16)
        bar(h, (mid, base), (mid, apex - 0.1), 0.24, -0.38, -0.08, s["wood"], 0.04)
        rbox((0.62, 0.36, 0.66), (mid, apex + 0.10, -0.29), s["light"], 0.06, h=h, top=mix(s["light"], "#ffffff", 0.2))
    # snow on the beam
    free = [(0, long)] if not gable else [(a, b) for a, b in ((0, gable[0]), (gable[1], long)) if b - a > 0.8]
    for k, (a, b) in enumerate(free):
        m = max(1, round((b - a) / 5.5))
        for i in range(m):
            q0, q1 = a + (b - a) * (i + 0.04) / m, a + (b - a) * (i + 0.93) / m
            snow_strip([(u, high - 0.01, -0.24) for u in np.linspace(q0, q1, max(4, round((q1 - q0) / 0.55)))], 0.56, 0.20, h, seed=seed * 3 + i + k, drip=0.15)
    if door:
        u, w, t, kind = door
        if kind == "door":
            m = 4
            for k in range(m):
                a, b = u - w / 2 + w * k / m, u - w / 2 + w * (k + 1) / m
                c = mix(s["wood"], s["light"], 0.5 + 0.35 * (k % 2))
                panel(h, a + 0.015, b - 0.015, 0.04, t, -0.22, c * 0.92, c)
            panel(h, u - w / 2, u + w / 2, 0, t, -0.235, s["dark"], s["dark"])
            for y in (0.35, t - 0.35):
                bar(h, (u - w / 2, y), (u + w / 2, y), 0.16, -0.23, -0.17, s["wood"], 0.02)
            for q in (-1, 1):
                bar(h, (u + q * (w / 2 + 0.1), 0), (u + q * (w / 2 + 0.1), t + 0.05), 0.24, -0.38, -0.04, s["wood"], 0.04)
            bar(h, (u - w / 2 - 0.36, t + 0.13), (u + w / 2 + 0.36, t + 0.13), 0.28, -0.42, -0.0, s["light"], 0.05)
            snow_strip([(u + q, t + 0.26, -0.2) for q in np.linspace(-0.2, 0.7, 5)], 0.4, 0.10, h, seed=8, drip=0.08)
            rope([(u + w / 2 - 0.18, t * 0.42, -0.20), (u + w / 2 - 0.18, t * 0.44, -0.12), (u + w / 2 - 0.18, t * 0.58, -0.12), (u + w / 2 - 0.18, t * 0.60, -0.20)], 0.028, IRON_DARK, 5, h)
        else:  # an open arch into the dark house
            line = arch_line(u, w, t)
            hall = arch_line(u, w - 0.04, t - 0.02)
            v = [(u, 0.6, zp + 0.02)] + [(*p, zp + 0.02) for p in hall]
            c = [mix("#565d72", "#7d8496", 0.6)] + [mix("#8d94a6", "#3d4356", y / t) for _, y in hall]
            put(h, v, [(0, i + 1, i + 2) for i in range(len(hall) - 1)] + [(0, len(hall), 1)], A(c), normals=[(0, 0, 1)] * len(v), shade=0)
            band(h, line, 0.24, -0.40, -0.02, s.get("arch", s["wood"]), s.get("arch_light", s["light"]))
    for u, y in lamps:
        lamp(h, glow, u, y, -0.17)
    return h


def corner_post(h, x, z, tall, color, light, size=0.46, snow=0.18, seed=1):
    """A thick post with a stone foot, outside of the floor."""
    rbox((size + 0.16, 0.55, size + 0.16), (x, 0.0, z), STONE, 0.06, h=h, top=STONE_LIGHT)
    rbox((size, tall - 0.2, size), (x, 0.2 + (tall - 0.2) / 2, z), color, 0.06, h=h)
    rbox((size + 0.14, 0.34, size + 0.14), (x, tall + 0.10, z), color, 0.06, h=h, top=light)
    if snow:
        h.set(lump((size * 0.72, size * 0.72, snow), SNOW, SNOW_DARK, seed, 10, 3, 0.05, low=-0.35), (x, tall + 0.27, z))


def done(name, body, glow, w, d, smoke=(), more=(), night=False):
    lo = A([v[t].reshape(-1, 3).min(0) for q in body.parts.values() for v, t, *_ in q])
    print("model   building %d" % body.count(), lo.min(0).round(2))
    for q in body.parts.values():  # nothing on the floor
        for v, t, *_ in q:
            p = v[t].mean(1)
            bad = (p[:, 0] > 0.02) & (p[:, 0] < w - 0.02) & (-p[:, 1] > 0.02) & (-p[:, 1] < d - 0.02)
            bad &= p[:, 2] < 2.35
            if bad.any():
                print("model   ERROR? on the floor", p[bad][0].round(2), bad.sum())
    parts = [("Body", body, (0, 0, 0), None), ("Body_ground", ground(w, d, night), (0, 0, 0), None), ("Floor", floor(w, d), (0, 0, 0), None)]
    for i, g in enumerate(glow):
        if g.parts:
            parts.append(("Lamp_" + "abcdef"[i], g, (0, 0, 0), None))
    parts += [("Smoke_" + "abcd"[i], None, p, None) for i, p in enumerate(smoke)]
    save(name, parts + list(more))


LEFT = math.pi / 2


def hall_0():
    """A wooden chalet."""
    w, d = SIZES[0]
    s = {"wall": CREAM, "wall_low": CREAM_DARK, "wood": "#a9693a", "light": "#cb8d50", "dark": "#7c4a29", "lower": "logs"}
    h, glow = Heap(), Heap()
    h.set(timber(w, s, 1, gable=(0.0, w, 4.7), door=(3.4, 1.35, 1.95, "door"), lamps=((2.1, 1.65), (5.2, 1.65)), glow=glow))
    left, g2 = Heap(), Heap()
    left.set(timber(d, s, 2, lamps=((2.6, 1.7), (5.4, 1.7)), glow=g2))
    h.set(left, (0, 0, d), LEFT)
    glow.set(g2, (0, 0, d), LEFT)
    corner_post(h, -0.26, -0.26, 2.8, s["wood"], s["light"], seed=1)
    corner_post(h, w + 0.28, -0.26, 2.8, s["wood"], s["light"], seed=2)
    corner_post(h, -0.26, d + 0.28, 2.8, s["wood"], s["light"], seed=3)
    curb(h, w, d, s["wood"], s["light"], STONE, gap=(2.2, 4.2))
    # a small iron pipe for the smoke
    turned([(0.20, 0), (0.20, 1.5), (0.27, 1.5), (0.27, 1.68), (0.20, 1.70), (0.20, 1.95), (0.30, 2.0), (0.30, 2.12), (0.12, 2.12), (0.12, 2.0, "#2b2e38"), (0, 2.0, "#2b2e38")], IRON, (9.3, 2.9, -0.75), around=10, h=h)
    done("hall_0", h, [glow], w, d, [(9.3, 5.1, -0.75)])


def hall_1():
    """Timber and bricks with round windows."""
    w, d = SIZES[1]
    s = {"wall": CREAM, "wall_low": CREAM_DARK, "wood": "#a9693a", "light": "#cb8d50", "dark": "#7c4a29", "lower": "planks", "plank": "#b87a48", "gable": "#b5763f", "boards": True}
    h, glow = Heap(), Heap()
    h.set(timber(w, s, 1, gable=(0.0, 8.6, 4.7), door=(4.3, 1.8, 2.3, "arch"), windows=[(1.35, 1.72, 0.42), (6.85, 1.72, 0.42), (9.33, 1.72, 0.42), (12.0, 1.72, 0.42), (14.67, 1.72, 0.42)], lamps=((2.9, 1.75), (5.7, 1.75)), glow=glow))
    left, g2 = Heap(), Heap()
    left.set(timber(d, s, 2, every=3.3, windows=[(1.67, 1.72, 0.42), (5.0, 1.72, 0.42), (8.33, 1.72, 0.42)]))
    h.set(left, (0, 0, d), LEFT)
    corner_post(h, -0.26, -0.26, 2.8, s["wood"], s["light"], seed=1)
    for x, z in ((w + 0.42, -0.30), (-0.30, d + 0.34)):
        rbox((0.80, 0.5, 0.72), (x, -0.02, z), STONE, 0.06, h=h, top=STONE_LIGHT)
        brick_box(h, (0.62, 2.35, 0.58), (x, 0.22, z), 3, "frlb", BRICK, 0.2, long=0.32, high=0.2)
    smoke = []
    brick_box(h, (0.95, 2.6, 0.75), (10.4, 2.3, -0.95), 5, "frl", STONE_LIGHT, 0.0, long=0.4, high=0.24)
    rbox((0.6, 0.05, 0.42), (10.4, 5.12, -0.95), "#343846", 0.01, h=h)
    snow_strip([(x, 5.10, -0.68) for x in (9.95, 10.15, 10.4, 10.7)], 0.2, 0.12, h, seed=3, drip=0.08)
    smoke.append((10.4, 5.2, -0.95))
    curb(h, w, d, BRICK, BRICK_LIGHT, STONE, gap=(2.8, 5.2), post_color=s["wood"])
    done("hall_1", h, [glow], w, d, smoke)


def end_house(wide, deep, eaves, apex, wall, foot, trim, light, roof_, side="", window=None):
    """The end of a wing: a gable that looks to +z over x = -wide / 2 .. wide / 2, z = -deep .. 0. side: which sides can be seen (l, r)."""
    h = Heap()
    q = wide / 2
    wall(h, -q, q, 0.0, eaves, 0.0)
    for s in side:
        one = Heap()
        wall(one, -deep / 2, deep / 2, 0.0, eaves, 0.0)
        k = 1 if s == "r" else -1
        h.set(one, (k * q, 0, -deep / 2), k * LEFT)
    poly(h, [(-q, eaves - 0.02), (q, eaves - 0.02), (0, apex)], 0.0, foot, (0, eaves + 0.2))
    bar(h, (-q - 0.05, eaves), (q + 0.05, eaves), 0.2, -0.1, 0.08, trim, 0.04, light)
    for s in (-1, 1):
        rbox((0.22, eaves, 0.22), (s * (q - 0.03), eaves / 2, -0.03), trim, 0.04, h=h)
        slope = (apex - eaves) / q
        tip = (s * (q + 0.32), eaves - 0.32 * slope)
        n = A((s * slope, 1, 0)) / math.hypot(slope, 1)
        put(h, [(0, apex, 0.2), (*tip, 0.2), (*tip, -deep - 0.1), (0, apex, -deep - 0.1)], [(0, 1, 2, 3)], [lin(roof_)] * 4, normals=[n] * 4, shade=0.2)
        put(h, [(0, apex - 0.1, 0.2), (tip[0], tip[1] - 0.1, 0.2), (tip[0], tip[1] - 0.1, -deep), (0, apex - 0.1, -deep)], [(0, 1, 2, 3)], [lin(OAK_DARK)] * 4, normals=[-n] * 4, shade=0.2)
        bar(h, tip, (0, apex + 0.02), 0.24, 0.05, 0.26, trim, 0.04, light)
        a, b = A((*tip, 0.0)), A((0, apex, 0.0))
        for z0, z1, w in ((0.05, -deep * 0.5, 0.9), (-deep * 0.45, -deep, 0.8)):
            m = (a + b) / 2 + n * 0.02
            along = (b - a) / 2 * w
            v, c = [], []
            for i in range(5):
                z = z0 + (z1 - z0) * i / 4 + (0.24 if z0 > 0 and i == 0 else 0)
                for t, y in ((-1.0, 0.0), (-0.92, 0.14), (0.0, 0.18), (1.04 / w, 0.16)):
                    v.append(m + along * t * (1 + (0.10 * math.sin(i * 2 + s) if t < 0 else 0)) + n * y * (0.5 if i in (0, 4) else 1) + (0, 0, z))
                    c.append(mix(SNOW, SNOW_DARK, 0.7 if y == 0 else 0))
            f = [(i * 4 + k, i * 4 + k + 1, i * 4 + k + 5, i * 4 + k + 4) for i in range(4) for k in range(3)]
            if s < 0:
                f = [e[::-1] for e in f]
            put(h, v, f + [(0, 1, 2, 3)], A(c), shade=0.25)
    if window:
        window(h)
    return h


def canopy(h, x, z, wide=2.5, deep=2.2, stripes=True):
    """A roof on four posts over a stone step, front +z; (x, z) = the middle."""
    rbox((wide, 0.30, deep), (x, 0.08, z), STONE, 0.05, h=h, top=STONE_LIGHT)
    for s in (-1, 1):
        for t in (-1, 1):
            post((x + s * (wide / 2 - 0.15), 0.1, z + t * (deep / 2 - 0.15)), (x + s * (wide / 2 - 0.15), 1.95 + 0.25 * (t < 0), z + t * (deep / 2 - 0.15)), 0.09, "#a5693a", 6, h=h)
        rbox((0.12, 0.14, deep + 0.1), (x + s * (wide / 2 - 0.15), 2.05, z), "#a5693a", 0, tilt=0.12, h=h)
        rope([(x + s * (wide / 2 - 0.15), 1.5, z + deep / 2 - 0.15), (x + s * (wide / 2 - 0.55), 1.92, z + deep / 2 - 0.15)], 0.05, OAK, 4, h)
    if stripes:
        for k in range(8):
            u = x - wide / 2 + wide * (k + 0.5) / 8
            rbox((wide / 8, 0.09, 0.16), (u, 0.24, z + deep / 2 - 0.05), "#4a4d58" if k % 2 else YELLOW, 0, h=h)
    for k in range(5):
        u = x - wide / 2 - 0.15 + (wide + 0.3) * (k + 0.5) / 5
        rbox(((wide + 0.3) / 5 - 0.02, 0.08, deep + 0.5), (u, 2.18, z), mix(OAK, OAK_LIGHT, 0.5 * (k % 2)), 0, tilt=0.22, h=h)
    for a, b, zz in ((-1.1, 0.2, -0.75), (0.1, 1.2, 0.0), (-1.2, -0.3, 0.6)):
        snow_strip([(x + u, 2.24 - 0.22 * zz, z + zz) for u in np.linspace(a, b, 5)], 0.7, 0.13, h, (0, -0.22, 1), 0.02, int(10 + zz * 4))


def hall_2():
    """Yellow, red and turquoise, with bunting and two big chimneys."""
    w, d = SIZES[2]
    red, red_light, teal, sun = "#c8463c", "#e4695a", "#46a596", "#ffc94a"
    s = {"wall": sun, "wall_low": "#eeb038", "wood": red, "light": red_light, "dark": "#8a2f2c", "lower": "planks", "plank": teal, "plank_light": "#7cccb8", "arch": teal, "arch_light": "#7cccb8"}
    h, glow = Heap(), Heap()
    n = 7
    bay = w / n
    h.set(timber(w, s, 1, door=(5.75, 2.0, 2.35, "arch"), windows=[(bay * k + bay / 2, 1.72, 0.44) for k in (0, 3, 4, 5, 6)] + [(3.72, 1.72, 0.44)], lamps=((4.3, 1.8), (7.2, 1.8)), glow=glow))
    left, g2 = Heap(), Heap()
    left.set(timber(d, s, 2, windows=[(1.5 + 3 * k, 1.72, 0.44) for k in range(4)], glow=g2))
    for k in range(4):
        bunting(left, (3 * k + 0.2, 2.56, -0.03), (3 * k + 2.8, 2.56, -0.03), 0.16, 6, size=0.27)
    h.set(left, (0, 0, d), LEFT)
    for k in range(n):
        if k not in (1, 2):
            bunting(h, (bay * k + 0.2, 2.56, -0.03), (bay * (k + 1) - 0.2, 2.56, -0.03), 0.16, 6, size=0.27)
    corner_post(h, -0.26, -0.26, 2.8, red, red_light, seed=1)

    def wall(one, a, b, y0, y1, z):
        panel(one, a, b, y0, y1, z, "#eeb038", sun)
        m = max(2, round((b - a) / 0.4))
        for k in range(m):
            c = mix(teal, "#7cccb8", 0.4 * (k % 2))
            panel(one, a + (b - a) * k / m + 0.015, a + (b - a) * (k + 1) / m - 0.015, 0.1, 0.8, z + 0.02, c * 0.9, c)
        bar(one, (a, 0.86), (b, 0.86), 0.12, z - 0.05, z + 0.08, red, 0.03, red_light)
        rbox((b - a + 0.1, 0.35, 0.2), ((a + b) / 2, -0.06, z), STONE, 0.04, h=one, top=STONE_LIGHT)

    def window(one):
        round_window(one, 0, 1.62, 0.42, 0.02, red, red_light)
        round_window(one, 0, 3.0, 0.20, 0.02, STONE, STONE_LIGHT, False)
    h.set(end_house(2.3, 2.6, 2.55, 3.75, wall, teal, red, red_light, "#c0523c", "l", window), (-1.72, 0, d + 0.34))
    for x, z in ((w + 0.24, -0.26), (-0.26, d + 0.24)):
        corner_post(h, x, z, 2.8, red, red_light, 0.42, seed=6)
    h.set(end_house(2.3, 2.8, 2.55, 3.75, wall, teal, red, red_light, "#c0523c", "r", window), (w + 0.42, 0, -1.98), LEFT)
    canopy(h, w + 2.35, -1.55, 2.2, 1.9)
    smoke = [chimney(h, 2.3, -2.0, 0.80, 4.3, 3, around=13), chimney(h, 4.9, -2.1, 0.74, 4.8, 4, around=13)]
    # poles with bunting over the wall
    poles = [(8.6, 1.5), (13.2, 1.9), (19.2, 1.4)]
    for i, (x, t) in enumerate(poles):
        pennant(h, x, 2.85, -0.3, t, ("#f7b52e", "#f7b52e", "#e8504a")[i], 0.95 if i != 1 else 0.01, 0.5 if i != 1 else 0.01, side=-1 if i == 0 else 1)
    for (x0, t0), (x1, t1) in zip(poles, poles[1:]):
        bunting(h, (x0, 2.8 + t0, -0.3), (x1, 2.8 + t1, -0.3), 0.55, 10, size=0.34)
    pennant(h, -1.72, 3.7, d - 0.3, 1.1, "#f7b52e", 0.8, 0.45, side=-1)
    curb(h, w, d, teal, "#ffc94a", STONE, gap=(3.6, 6.4), post_color=red)
    done("hall_2", h, [glow], w, d, smoke)


def pipe(h, pts, r=0.09, color=GOLD, rings=True, around=6):
    """A golden pipe with round corners and collars."""
    p = [A(q, float) for q in pts]
    line = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        k = min(0.32, np.linalg.norm(b - a) * 0.45, np.linalg.norm(c - b) * 0.45)
        u, v = b + (a - b) / np.linalg.norm(a - b) * k, b + (c - b) / np.linalg.norm(c - b) * k
        line += [u, (u + 2 * b + v) / 4, v]
    line.append(p[-1])
    rope(line, r, color, around, h)
    if rings:
        for a, b in zip(p, p[1:]):
            long = np.linalg.norm(b - a)
            u = (b - a) / long
            for t in ([] if long < 0.7 else [0.5] if long < 1.6 else [0.36 / long, 1 - 0.36 / long]):
                turned([(r, -0.06, GOLD_DARK), (r * 1.5, 0.0, GOLD_LIGHT), (r, 0.06, GOLD_DARK)], GOLD, a + (b - a) * t, u, around + 1, h)


def arch_window(h, u, y, wide, tall, z, dark=False):
    line = arch_line(u, wide, tall, 5, 0)
    line = [(a, b + y) for a, b in line]
    v = [(u, y + tall * 0.5, z)] + [(*p, z) for p in line]
    low, high = ("#2c2f45", "#4b4763") if dark else ("#6fbfe6", "#d8f4ff")
    put(h, v, [(0, i + 1, i + 2) for i in range(len(line) - 1)] + [(0, len(line), 1)], [mix(low, high, 0.5)] + [mix(low, high, 1 - (p[1] - y) / tall if dark else (p[1] - y) / tall) for p in line], normals=[(0, 0, 1)] * len(v), shade=0)
    band(h, line, 0.09, z - 0.02, z + 0.09, GOLD, GOLD_LIGHT)
    if not dark:
        for a, b in (((u, y), (u, y + tall)), ((u - wide / 2, y + tall * 0.5), (u + wide / 2, y + tall * 0.5))):
            k = 0.022
            p = [(a[0] - (k if a[0] == b[0] else 0), a[1] - (0 if a[0] == b[0] else k)), (b[0] + (k if a[0] == b[0] else 0), a[1] - (0 if a[0] == b[0] else k)), (b[0] + (k if a[0] == b[0] else 0), b[1] + (0 if a[0] == b[0] else k)), (a[0] - (k if a[0] == b[0] else 0), b[1] + (0 if a[0] == b[0] else k))]
            poly(h, p, z + 0.02, GOLD)
        rbox((wide + 0.24, 0.09, 0.14), (u, y - 0.03, z + 0.05), GOLD, 0, h=h, top=GOLD_LIGHT)


def pilaster(h, u, tall, z0=-0.36, z1=-0.04, wide=0.30):
    rbox((wide + 0.10, 0.34, z1 - z0), (u, 0.17, (z0 + z1) / 2), STONE, 0, h=h, top=STONE_LIGHT)
    rbox((wide, tall - 0.3, z1 - z0 - 0.06), (u, 0.3 + (tall - 0.3) / 2, (z0 + z1) / 2 - 0.03), GOLD, 0, h=h)
    rbox((wide + 0.08, 0.10, z1 - z0), (u, tall * 0.52, (z0 + z1) / 2), GOLD_LIGHT, 0, h=h)


def finial(h, x, y, z, size=1.0):
    turned([(0.14, 0, GOLD_DARK), (0.15, 0.06), (0.08, 0.10), (0.13, 0.20, GOLD_LIGHT), (0.07, 0.30), (0, 0.44, GOLD_LIGHT)] if size == 1 else [(r * size, t * size, c) for r, t, c in ((0.14, 0, GOLD_DARK), (0.15, 0.06, GOLD), (0.08, 0.10, GOLD), (0.13, 0.20, GOLD_LIGHT), (0.07, 0.30, GOLD), (0, 0.44, GOLD_LIGHT))], GOLD, (x, y, z), around=5, h=h)


GEMS = (("#35d6d0", "#c8fff6"), ("#5fdc6a", "#dcffd0"), ("#c86af0", "#f6dcff"), ("#ffb53a", "#fff0c0"))


def crystal(h, glow, u, y, z, k, size=1.0):
    """A hanging lamp of crystal; y = the hook."""
    low, high = GEMS[k % 4]
    s = size
    rope([(u, y, z), (u, y - 0.22 * s, z)], 0.015, "#6b4a1c", 3, h)
    turned([(0.10 * s, -0.36 * s, GOLD_DARK), (0.11 * s, -0.32 * s), (0.04 * s, -0.22 * s, GOLD_LIGHT), (0, -0.2 * s)], GOLD, (u, y, z), around=6, h=h)
    glow.set(lathe([(0.0, -0.80 * s), (0.07 * s, -0.70 * s), (0.135 * s, -0.52 * s), (0.10 * s, -0.36 * s)], [low, mix(low, high, 0.35), high, mix(low, high, 0.5)], 6, kind="glow"), (u, y, z))


def brick_wall(long, high, plan, seed=1, glow=None):
    """The wall of the golden factory. plan = [(what, u0, u1)]: windows, arcade, gap."""
    h = Heap()
    z = -0.36
    put(h, [(-0.3, -0.3, -0.5), (long + 0.3, -0.3, -0.5), (long + 0.3, high, -0.5), (-0.3, high, -0.5)], [(0, 3, 2, 1)], [lin(BRICK_DARK)] * 4, normals=[(0, 0, -1)] * 4, shade=0)
    for i, (what, u0, u1) in enumerate(plan):
        if what == "gap":
            continue
        if what == "arcade":
            n = max(1, round((u1 - u0) / 1.9))
            w = (u1 - u0) / n
            bricks(h, u0, u1, 0, 1.62, z, seed + i, 0.64, 0.33)
            panel(h, u0, u1, 1.62, high - 0.2, z, "#8a5a6e", "#5d3d58")
            for k in range(n):
                m = u0 + w * (k + 0.5)
                arch_window(h, m, 0.02, w - 0.72, 1.35, z + 0.02, True)
                rbox((0.34, 1.12, 0.26), (u0 + w * k, 0.56, z + 0.15), BRICK, 0, h=h)
                rbox((0.46, 0.12, 0.30), (u0 + w * k, 1.16, z + 0.16), GOLD, 0, h=h, top=GOLD_LIGHT)
                line = [(a, b + 1.72) for a, b in arch_line(m, w - 0.16, 1.14, 5)][1:-1]
                band(h, line, 0.10, z, z + 0.22, GOLD, GOLD_LIGHT)
                for a, b in ((line[0], (line[0][0], 1.75)), (line[-1], (line[-1][0], 1.75))):
                    bar(h, (a[0] + (-0.05 if a[0] < m else 0.05), a[1]), (b[0] + (-0.05 if a[0] < m else 0.05), b[1]), 0.10, z, z + 0.2, GOLD, 0)
                for q in range(6):
                    b = m - w / 2 + w * (q + 0.5) / 6
                    panel(h, b - 0.035, b + 0.035, 1.72, 1.98, z + 0.21, GOLD_DARK, GOLD)
                crystal(h, glow[0], m, high - 0.22, z + 0.16, k, 1.35)
            bar(h, (u0, 1.64), (u1, 1.64), 0.16, z - 0.02, z + 0.32, GOLD, 0.04, GOLD_LIGHT)
            bar(h, (u0, 2.02), (u1, 2.02), 0.08, z + 0.12, z + 0.28, GOLD, 0.02, GOLD_LIGHT)
        else:
            bricks(h, u0, u1, 0, high - 0.1, z, seed + i, 0.64, 0.33)
            n = max(1, round((u1 - u0) / 2.6))
            w = (u1 - u0) / n
            for k in range(n):
                arch_window(h, u0 + w * (k + 0.5), 1.15, 0.72, 1.25, z + 0.02)
                if k:
                    pilaster(h, u0 + w * k, high - 0.1)
        for u in (u0, u1):
            if 0.2 < u < long - 0.2:
                pilaster(h, u, high - 0.1)
        bar(h, (u0, 0.10), (u1, 0.10), 0.2, z - 0.02, z + 0.14, STONE, 0.03, STONE_LIGHT)
        bar(h, (u0 - 0.1, high - 0.10), (u1 + 0.1, high - 0.10), 0.24, z - 0.18, z + 0.33, GOLD, 0.05, GOLD_LIGHT)
        m = max(1, round((u1 - u0) / 4.5))
        for k in range(m):
            a, b = u0 + (u1 - u0) * (k + 0.05) / m, u0 + (u1 - u0) * (k + 0.92) / m
            snow_strip([(u, high + 0.01, z + 0.03) for u in np.linspace(a, b, max(4, round((b - a) / 0.9)))], 0.5, 0.17, h, seed=seed + k + i, drip=0.10)
    return h


def tower(h, glow, u, wide=4.4):
    """The clock tower over the big door; returns the middle of the clock."""
    q = wide / 2
    z = -0.30
    cy, r = 4.25, 1.28
    side = 4.4
    bricks(h, u - q, u + q, 0, side, z, 11, 0.64, 0.33, skip=lambda x, y: math.hypot(x - u, y - cy) < r + 0.05 or (abs(x - u) < 0.75 and y < 1.9))
    n = 10
    top = [(u + q * math.cos(math.pi * i / n), side + q * 0.72 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    poly(h, top, z, "#4f9d98", (u, side + 0.3))
    # the plate with golden curls behind the clock
    turned([(r + 0.42, 0, "#3f8f8c"), (r + 0.38, 0.05, "#63b8b0"), (0, 0.05, "#63b8b0")], "#4f9d98", (u, cy, z), (0, 0, 1), 20, h, 0.3)
    for k in range(16):
        a = TAU * k / 16 + TAU / 32
        c = A((u + (r + 0.26) * math.cos(a), cy + (r + 0.26) * math.sin(a), z + 0.062))
        o, t = A((math.cos(a), math.sin(a), 0)), A((-math.sin(a), math.cos(a), 0))
        e, g = (0.10, 0.05) if k % 2 else (0.06, 0.13)
        put(h, [c - o * e, c + t * g, c + o * e, c - t * g], [(0, 1, 2, 3)], [lin(GOLD), lin(GOLD_LIGHT), lin(GOLD), lin(GOLD_LIGHT)], normals=[(0, 0, 1)] * 4, shade=0)
    turned([(r + 0.08, 0.02, GOLD_DARK), (r + 0.09, 0.14, GOLD), (r + 0.02, 0.19, GOLD_LIGHT), (r - 0.10, 0.18, GOLD), (r - 0.14, 0.10, GOLD_DARK), (r - 0.14, 0.09, "#e7d7b4"), (r - 0.3, 0.09, "#fff6e0"), (0, 0.09, "#fffaf0")], GOLD, (u, cy, z), (0, 0, 1), 20, h, 0.25)
    for k in range(12):
        a = TAU * k / 12
        big = k % 3 == 0
        p = A((u + (r - 0.30) * math.sin(a), cy + (r - 0.30) * math.cos(a), z + 0.105))
        if big:
            turned([(0.10, 0, GOLD_DARK), (0.09, 0.02, GOLD), (0, 0.025, GOLD_LIGHT)], GOLD, p - (0, 0, 0.01), (0, 0, 1), 8, h)
        else:
            d, e = A((math.sin(a), math.cos(a), 0)) * 0.085, A((math.cos(a), -math.sin(a), 0)) * 0.03
            put(h, [p - d - e, p - d + e, p + d + e, p + d - e], [(0, 1, 2, 3)], [lin(GOLD_DARK)] * 4, normals=[(0, 0, 1)] * 4, shade=0)
    # corner columns, arched gable, crest
    for s in (-1, 1):
        x = u + s * (q - 0.02)
        rbox((0.50, 0.6, 0.30), (x, 0.24, z + 0.12), STONE, 0, h=h, top=STONE_LIGHT)
        rbox((0.40, 2.3, 0.26), (x, 1.6, z + 0.10), BRICK, 0, h=h)
        for y in (0.60, 2.75):
            rbox((0.50, 0.14, 0.30), (x, y, z + 0.13), GOLD, 0, h=h, top=GOLD_LIGHT)
        rbox((0.36, 1.6, 0.26), (x, 3.6, z + 0.10), GOLD, 0.05, h=h)
        rbox((0.56, 0.18, 0.40), (x, 4.42, z + 0.10), GOLD_LIGHT, 0.05, h=h)
        turned([(0.24, -0.14, GOLD_DARK), (0.27, 0.0, GOLD), (0.24, 0.12, GOLD_LIGHT), (0.10, 0.14, GOLD), (0.08, 0.17, GOLD_LIGHT), (0, 0.18, GOLD_LIGHT)], GOLD, (x + s * 0.12, 4.68, z + 0.06), (0, 0, 1), 11, h)
    band(h, [(u - q * math.cos(math.pi * i / n) * 1.0, side + 0.12 + q * 0.72 * math.sin(math.pi * i / n)) for i in range(n + 1)], 0.26, z - 0.16, z + 0.28, GOLD, GOLD_LIGHT)
    bar(h, (u - q, 2.62), (u + q, 2.62), 0.14, z, z + 0.24, GOLD, 0.03, GOLD_LIGHT)
    turned([(0.30, 0, GOLD_DARK), (0.32, 0.12, GOLD), (0.24, 0.18, GOLD_LIGHT), (0.19, 0.16, "#2f8fc0"), (0.10, 0.22, "#7fd8f4"), (0, 0.24, "#e6fbff")], GOLD, (u, side + q * 0.72 + 0.32, z + 0.12), (0, 0, 1), 10, h)
    for s in (-1, 1):
        orb(0.14, GOLD, (u + s * 0.36, side + q * 0.72 + 0.18, z + 0.14), 7, 5, h, GOLD_DARK)
    finial(h, u, side + q * 0.72 + 0.58, z + 0.1, 0.9)
    # the round roof behind
    rows = []
    deep = 2.0
    for zz in (z - 0.12, z - 0.12 - deep):
        rows += [(u - (q + 0.05) * math.cos(math.pi * i / n), side + 0.2 + q * 0.74 * math.sin(math.pi * i / n), zz) for i in range(n + 1)]
    m = n + 1
    put(h, rows, [(i, i + 1, m + i + 1, m + i) for i in range(n)], [mix(OAK, OAK_DARK, 0.5 * (i % 2)) for i in range(m)] * 2, normals=[(-math.cos(math.pi * i / n), math.sin(math.pi * i / n), 0) for i in range(m)] * 2, shade=0.3)
    for s in (-1, 1):
        put(h, [(u + s * q, 2.5, z - 0.1), (u + s * q, side + 0.2, z - 0.1), (u + s * q, side + 0.2, z - deep), (u + s * q, 2.5, z - deep)], [(0, 1, 2, 3)], [lin(BRICK_DARK)] * 4, normals=[(s, 0, 0)] * 4, shade=0.2)
        rows = [(u + s * q * math.cos(a) * 1.02, side + 0.30 + q * 0.78 * math.sin(a), z - 0.75) for a in np.linspace(0.45, 1.35, 6)]
        snow_strip(rows, 1.1, 0.16, h, (0, 0, 1), 0.02, 5 + s)
    # the door
    hall = arch_line(u, 1.9, 2.2, 8)
    v = [(u, 0.7, z + 0.03)] + [(*p, z + 0.03) for p in hall]
    put(h, v, [(0, i + 1, i + 2) for i in range(len(hall) - 1)] + [(0, len(hall), 1)], [lin("#6a7088")] + [mix("#7d839a", "#33384c", p[1] / 2.2) for p in hall], normals=[(0, 0, 1)] * len(v), shade=0)
    band(h, hall, 0.30, z, z + 0.26, GOLD, GOLD_LIGHT)
    prism([(-0.17, -0.2), (0.17, -0.2), (0.24, 0.22), (-0.24, 0.22)], 0, 0.30, GOLD_LIGHT, 0.04, GOLD, h, (u, 2.36, z))
    for s in (-1, 1):
        rbox((0.42, 0.34, 0.29), (u + s * 1.1, 0.17, z + 0.145), GOLD_DARK, 0.04, h=h, top=GOLD)
        lamp(h, glow, u + s * 1.66, 1.75, -0.14, size=1.0)
    return (u, cy, z)


def hall_3():
    """The golden factory at night: bricks, pipes, crystal lamps and the big clock."""
    w, d = SIZES[3]
    h = Heap()
    glow = [Heap(), Heap()]
    tu = 8.4
    h.set(brick_wall(w, 3.0, [("windows", 0, tu - 2.2), ("gap", tu - 2.2, tu + 2.2), ("windows", tu + 2.2, tu + 4.6), ("arcade", tu + 4.6, w)], 1, glow[1:]))
    clock = tower(h, glow[0], tu)
    left, g2 = Heap(), [Heap(), Heap()]
    left.set(brick_wall(d, 3.0, [("windows", 0, 3.4), ("arcade", 3.4, 9.4), ("windows", 9.4, d)], 20, g2[1:]))
    h.set(left, (0, 0, d), LEFT)
    for a, b in zip(glow, g2):
        if b.parts:
            a.set(b, (0, 0, d), LEFT)
    # corner
    rbox((0.5, 3.3, 0.5), (-0.27, 1.6, -0.27), GOLD, 0.06, h=h, top=GOLD_LIGHT)
    finial(h, -0.27, 3.25, -0.27, 1.2)
    pipe(h, [(3.1, 0.2, -0.12), (3.1, 0.85, -0.12), (0.55, 0.85, -0.12), (0.55, 2.62, -0.12), (2.2, 2.62, -0.12), (2.2, 3.5, -0.3), (tu - 2.3, 3.5, -0.3)], 0.085)
    pipe(h, [(3.95, 0.72, -0.12), (5.9, 0.72, -0.12), (5.9, 2.55, -0.12)], 0.075)
    pipe(h, [(tu + 2.1, 3.9, -0.35), (tu + 3.0, 3.9, -0.35), (tu + 3.0, 2.95, -0.35)], 0.13)
    pipe(h, [(tu + 6.2, 2.95, -0.38), (tu + 6.2, 3.75, -0.38), (tu + 10.2, 3.75, -0.38), (tu + 10.2, 2.95, -0.38)], 0.14)
    pipe(h, [(tu - 2.2, 4.3, -0.55), (tu - 3.6, 4.3, -0.7), (tu - 3.6, 2.9, -0.7)], 0.15)
    smoke = []
    for i, (x, z, r, t) in enumerate(((2.6, -1.7, 0.60, 4.3), (tu + 3.9, -1.7, 0.46, 4.1), (w - 3.4, -1.7, 0.48, 3.6))):
        x0, y, z0 = chimney(h, x, z, r, t, 7 + i, top=(GOLD, GOLD_LIGHT), around=8, slim=0.75, snow=False, brick=0.55)
        q = r * 0.75
        for k in range(2):
            turned([(q * 1.02, -0.08, GOLD_DARK), (q * 1.25, 0.0, GOLD_LIGHT), (q, 0.08, GOLD_DARK)], GOLD, (x, t - 0.45 - k * 0.8, z), around=8, h=h)
        smoke.append((x0, y, z0))

    def wall(one, a, b, y0, y1, z):
        bricks(one, a, b, y0, y1, z, 5, 0.64, 0.33)
        rbox((b - a + 0.1, 0.35, 0.2), ((a + b) / 2, -0.06, z), STONE, 0.04, h=one, top=STONE_LIGHT)

    def window(one):
        for u in (-0.5, 0.5):
            arch_window(one, u, 1.1, 0.5, 1.0, 0.02)
        round_window(one, 0, 3.1, 0.24, 0.02, GOLD, GOLD_LIGHT)
        finial(one, 0, 3.98, 0.1, 1.1)
    h.set(end_house(2.4, 2.8, 2.65, 3.9, wall, BRICK, GOLD, GOLD_LIGHT, OAK_DARK, "l", window), (-1.78, 0, d + 0.34))
    for x, z in ((w + 0.24, -0.27), (-0.27, d + 0.24)):
        rbox((0.46, 3.2, 0.46), (x, 1.5, z), GOLD, 0.06, h=h, top=GOLD_LIGHT)
        finial(h, x, 3.08, z)
    h.set(end_house(2.4, 3.0, 2.65, 3.9, wall, BRICK, GOLD, GOLD_LIGHT, OAK_DARK, "r", window), (w + 0.42, 0, -2.06), LEFT)
    canopy(h, w + 2.35, -1.6, 2.2, 1.9)
    curb(h, w, d, BRICK, GOLD, STONE, gap=(tu - 1.5, tu + 1.5), post_color=GOLD, knob=True)
    # hands of the clock, both point up
    hands = []
    for name, long, wide in (("SpinZ_long", 0.92, 0.055), ("SpinZ_short", 0.60, 0.075)):
        one = Heap()
        prism([(-wide * 0.6, -0.16), (wide * 0.6, -0.16), (wide * 0.7, long * 0.55), (wide * 2.0, long * 0.70), (0, long), (-wide * 2.0, long * 0.70), (-wide * 0.7, long * 0.55)], 0, 0.03, GOLD, 0.012, GOLD_DARK, one, middle=(0, long * 0.5))
        turned([(0.13, 0.0, GOLD_DARK), (0.12, 0.045, GOLD), (0, 0.06, GOLD_LIGHT)], GOLD, d=(0, 0, 1), around=9, h=one)
        hands.append((name, one, (clock[0], clock[1], clock[2] + (0.17 if "long" in name else 0.115)), None))
    done("hall_3", h, glow, w, d, smoke, hands, True)


ALL = {"hall_0": hall_0, "hall_1": hall_1, "hall_2": hall_2, "hall_3": hall_3}

if __name__ == "__main__":
    run(ALL)
