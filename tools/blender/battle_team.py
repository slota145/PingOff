"""Where the player chooses his team for the snowball battle (docs/references/battle_team.jpg): assets/models/battle/team.glb, seen from -Y (+z in the game).
Three ice podiums (tops flat, 1.05 m round: x = -3, 0, 3, heights 1.0, 1.5, 0.8), a fort of ice with flags and lamps behind them.
Nodes: Scene, Lights (lamps, paint_glow), Sky (evening colours, paint_glow, may be hidden), Flag0..3 with Cloth0..3 (material flag, UV as in flag_blue.glb).
tools/blender/build.sh battle_team.py"""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arena  # noqa: E402
import battle_props  # noqa: E402
import shapes  # noqa: E402
from arena import FLOOR, ICE, ICE_DARK, ICE_LIGHT, ROPE, SHADE, SNOW, TAU, WOOD, WOOD_DARK, WOOD_LIGHT, heap, smooth, snow_shade  # noqa: E402
from furniture_kit import ball, blob, box, dye, look, made, mesh_of, mix, place, ring, rope, sheet, slab, turned  # noqa: E402

PODIUMS = ((-3.0, 1.0), (0.0, 1.5), (3.0, 0.8))
LAMPS = ("#ff6f6f", "#ffd75e", "#63cdf5", "#ff8f7a", "#ffe07a")


def height(x, y):
    """Flat where they stand; hills behind."""
    far = max(0.0, y - 1.5)
    h = 0.05 * math.sin(0.9 * x + 1) * math.cos(1.1 * y) * smooth(1.6, 3.0, abs(y) + abs(x) * 0.3)
    h += smooth(6.5, 12, y) * (0.9 + 0.5 * math.sin(0.30 * x + 0.8)) + 0.25 * smooth(5.5, 9, abs(x)) * (1 + math.sin(0.7 * x + 0.5 * far))
    return h - 0.02 + 0.35 * smooth(-3.2, -5.5, y) * smooth(2, 7, abs(x))


def floor():
    xs = np.concatenate([np.linspace(-60, -14, 7), np.linspace(-12.5, 12.5, 26), np.linspace(14, 60, 7)])
    ys = np.concatenate([np.linspace(-16, -7, 5), np.linspace(-6, 8, 15), [10, 13, 18, 26, 40]])
    v = [(x, y, height(x, y)) for y in ys for x in xs]
    w = len(xs)
    f = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(ys) - 1) for i in range(w - 1)]
    o = mesh_of("snow", v, f, look(FLOOR))

    def shade(p, n, c):
        near = max(1 - smooth(1.2, 2.3, math.hypot(p.x - x, p.y)) for x, _h in PODIUMS)
        t = 0.12 + 0.16 * math.sin(0.8 * p.x + 2) * math.sin(1.1 * p.y) + 0.45 * near + 0.45 * smooth(3.0, 4.6, p.y) * smooth(7.5, 5.5, p.y) * smooth(9.5, 7.5, abs(p.x))
        return mix(mix(c, SHADE, t), "#e9c9d8", 0.55 * smooth(8, 22, p.y))
    return [dye(o, shade)]


def podium(x, high, seed):
    """A round block of ice with facets, snow on it that hangs over. The snow is flat at the height."""
    r, n = 1.30, 11
    rnd = random.Random(seed)
    v, f = [], []
    for z, k in ((-0.15, 1.02), (high - 0.10, 1.0)):
        for i in range(n):
            a = TAU * i / n + 0.2
            v.append((x + r * k * math.cos(a), r * k * math.sin(a), z))
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    parts = []
    for q in f:  # every facet by itself: hard edges, its own light
        o = mesh_of("ice", [v[k] for k in q], [(0, 1, 2, 3)], look(ICE, "shine"))
        t = rnd.uniform(0.0, 0.75)
        dye(o, lambda p, m, c, t=t: mix(mix("#8fd9ee", "#4fa6d6", 0.25 + 0.55 * t), "#e6fbff", 0.75 * smooth(0.1, 1.0, p.z / high) * (1 - t) + 0.12))
        parts.append(o)
        b = (np.array(v[q[0]]) + (0, 0, 0), np.array(v[q[3]]))
        parts.append(dye(shapes.tube("edge", [tuple(b[0]), tuple(b[1])], 0.022, look("#dff6fd", "shine"), around=3, steps=1)))
        # a slanting streak of light
        a0, a1, a2, a3 = (np.array(v[k]) for k in q)
        if t < 0.45 and high > 0.7:
            out = np.array(((a0 + a1) / 2 - (x, 0, 0)) * (1, 1, 0))
            out = out / np.linalg.norm(out) * 0.006
            s = [a0 + (a1 - a0) * u + (a3 - a0) * w + out for u, w in ((0.18, 0.22), (0.38, 0.22), (0.72, 0.85), (0.52, 0.85))]
            parts.append(dye(mesh_of("streak", [tuple(q_) for q_ in s], [(0, 1, 2, 3)], look("#eefcff", "shine"))))
    around = 40
    phase = rnd.uniform(0, 6)

    def drip(a):
        return 0.10 + 0.10 * (0.5 + 0.5 * math.sin(5 * a + phase)) + 0.07 * max(0.0, math.sin(9 * a + 2 * phase))
    rows = [(0.0, 0.0), (1.06, 0.0), (1.26, -0.025), (1.38, -0.09), (1.40, -0.16), (1.34, None)]

    def point(u, k):
        q, h = rows[round(k * 5)]
        a = TAU * u
        q *= 1 + 0.02 * math.sin(4 * a + phase) * (q > 1.1)
        return (x + q * math.cos(a), q * math.sin(a), high + (h if h is not None else -0.16 - drip(a)))
    o = sheet("top", point, around, 5, look("#ffffff"), closed=True)
    if sum(p.normal.z for p in o.data.polygons) < 0:
        o.data.flip_normals()
    parts.append(dye(o, lambda p, n, c: mix(c, SHADE, 0.10 + 0.9 * smooth(-0.05, -0.42, p.z - high))))
    for a, q in ((-2.2, 0.36), (-0.9, 0.30), (-1.55, 0.24)):
        parts.append(dye(blob("foot", (q * 1.4, q, q * 0.6), (x + 1.38 * math.cos(a + 0.3 * x), 1.38 * math.sin(a + 0.3 * x), 0.02), look(SNOW), around=9, rings=5), snow_shade(0, 0.2)))
    return parts


# --- the fort ---

def bricks(point, wide, z0, z1, row, long, seed, skip=None):
    """Raised blocks on a surface point(s, z, out): s = metres along it, 0 .. wide."""
    rnd = random.Random(seed)
    parts = []
    rows = max(1, round((z1 - z0) / row))
    v, f, colors = [], [], []
    for j in range(rows):
        h0, h1 = z0 + (z1 - z0) * j / rows, z0 + (z1 - z0) * (j + 1) / rows
        s = -long * (0.5 if j % 2 else 0.0)
        while s < wide - 0.05:
            e = s + long * rnd.uniform(0.85, 1.2)
            if wide - e < long * 0.35:
                e = wide
            a, b = max(s, 0.0), min(e, wide)
            s = e
            if b - a < 0.08 or skip and skip((a + b) / 2, (h0 + h1) / 2):
                continue
            g = 0.018
            k = len(v)
            v += [point(q, h, 0.0) for q, h in ((a + g, h0 + g), (b - g, h0 + g), (b - g, h1 - g), (a + g, h1 - g))]
            v += [point(q, h, 0.055) for q, h in ((a + 3.4 * g, h0 + 3.4 * g), (b - 3.4 * g, h0 + 3.4 * g), (b - 3.4 * g, h1 - 3.4 * g), (a + 3.4 * g, h1 - 3.4 * g))]
            f += [(k + 4, k + 5, k + 6, k + 7), (k, k + 1, k + 5, k + 4), (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7)]
            colors += [rnd.random()] * 5
    o = mesh_of("bricks", v, f, look(ICE, "shine"))
    for p in o.data.polygons:
        p.use_smooth = False
    # colours by face
    me = o.data
    me.materials.clear()
    tones = ["#c6e8f5", "#b8dff0", "#d5effa", "#abd6eb", "#eefaff"]
    for t in tones:
        me.materials.append(look(t, "shine"))
    for i, (p, c) in enumerate(zip(me.polygons, colors)):
        p.material_index = 4 if i % 5 == 3 else int(c * 3.99)
    dye(o, lambda p, n, c: mix(c, ICE_DARK, 0.18 * (1 - smooth(0, 3, p.z)) + 0.35 * max(0.0, -n.z)))
    parts.append(o)
    return parts


def tower(x, y, r, high, seed):
    parts = [turned([(r * 1.02, -0.1), (r * 0.94, high), (r * 0.92, high + 0.01)], (x, y, 0), "#93c3e2", "shine", 18, 60)]
    dye(parts[0], lambda p, n, c: mix(c, "#78aed4", 0.6 * (1 - p.z / high)))
    win = high * 0.60

    def on(s, z, out):
        a = math.pi + 0.25 + s / r
        q = r * (1.02 - 0.08 * z / high) + out
        return (x + q * math.cos(a), y + q * math.sin(a), z)
    mid = (math.pi / 2 - 0.25) * r
    parts += bricks(on, (math.pi - 0.5) * r, 0.0, high - 0.05, 0.60, 0.66, seed, lambda s, z: abs(s - mid) < 0.40 and abs(z - win) < 0.45)
    q = r * (1.02 - 0.08 * 0.60)
    hole = [(-0.21, -0.36), (0.21, -0.36), (0.21, 0.15)] + [(0.21 * math.cos(a), 0.15 + 0.21 * math.sin(a)) for a in np.linspace(0, math.pi, 7)[1:-1]] + [(-0.21, 0.15)]
    frame = [(k * 1.42, (h - 0.02) * 1.24 + 0.02) for k, h in hole]
    for o in (slab(frame, -q - 0.055, -q + 0.12, "#cfeaf6", "shine", bevel=0.02), slab(hole, -q - 0.070, -q + 0.12, "#456d9c")):
        parts.append(place(o, (x, y, win)))
    parts.append(dye(blob("sill", (0.36, 0.13, 0.07), (x, y - q - 0.06, win - 0.42), look(SNOW), around=10, rings=5)))
    # the wide top with battlements
    parts.append(turned([(r * 0.95, high - 0.12), (r * 1.20, high + 0.14), (r * 1.22, high + 0.55), (r * 0.98, high + 0.56), (r * 0.96, high + 0.30), (0.02, high + 0.30)], (x, y, 0), "#c6e8f5", "shine", 18, 40))
    dye(parts[-1], lambda p, n, c: mix(mix(c, ICE_DARK, 0.55 * max(0.0, -n.z) + 0.15 * (1 - smooth(high, high + 0.5, p.z))), "#ffffff", 0.5 * max(0.0, n.z)))
    n = 7
    for k in range(n):
        a0, a1 = TAU * (k - 0.29) / n - math.pi / 2, TAU * (k + 0.29) / n - math.pi / 2
        v = []
        for h in (high + 0.52, high + 0.95):
            for a, q in ((a0, 0.96), (a0, 1.23), (a1, 1.23), (a1, 0.96)):
                v.append((x + r * q * math.cos(a), y + r * q * math.sin(a), h))
        fs = shapes._outwards(v, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
        o = mesh_of("merlon", v, fs, look("#c6e8f5", "shine"))
        for p in o.data.polygons:
            p.use_smooth = False
        parts.append(dye(o, lambda p, m, c: mix(c, ICE_DARK, 0.30 * (p.z < high + 0.7))))
        a = (a0 + a1) / 2
        parts.append(dye(blob("cap", (r * 0.20, r * 0.33, 0.12), (x + r * 1.10 * math.cos(a), y + r * 1.10 * math.sin(a), high + 0.96), look("#ffffff"), rot=(0, 0, a), around=8, rings=4), snow_shade(high + 0.85, high + 1.05)))
    return parts


def curtain(x0, x1, y, high, seed, door=False):
    wide = x1 - x0
    parts = [box(((x0 + x1) / 2, y + 0.33, high / 2 - 0.1), (wide, 0.6, high), "#93c3e2", "shine", bevel=0)]
    mid = wide / 2

    def skip(s, z):
        return door and math.hypot(s - mid, max(0.0, z - 1.6)) < 1.25
    parts += bricks(lambda s, z, out: (x0 + s, y - out, z), wide, 0.0, high, 0.60, 1.0, seed, skip)
    if door:
        c = (x0 + x1) / 2
        arch = [(-0.95, 0.0), (0.95, 0.0), (0.95, 1.6)] + [(0.95 * math.cos(a), 1.6 + 0.95 * math.sin(a)) for a in np.linspace(0, math.pi, 10)[1:-1]] + [(-0.95, 1.6)]
        parts.append(place(dye(slab(arch, y - 0.02, y + 0.2, "#4d78a8"), lambda p, n, k: mix(k, "#8fb9dc", 0.5 * (1 - p.z / 2.5))), (c, 0, 0)))
        for k in range(9):
            a0, a1 = math.pi * k / 9 + 0.015, math.pi * (k + 1) / 9 - 0.015
            q = [(0.95 * math.cos(a0), 1.6 + 0.95 * math.sin(a0)), (1.32 * math.cos(a0), 1.6 + 1.32 * math.sin(a0)), (1.32 * math.cos(a1), 1.6 + 1.32 * math.sin(a1)), (0.95 * math.cos(a1), 1.6 + 0.95 * math.sin(a1))]
            parts.append(place(slab(q, y - 0.13, y + 0.1, ("#cdeaf6", "#b9e0f1")[k % 2], "shine", bevel=0.02), (c, 0, 0)))
        for s in (-1, 1):
            for k in range(3):
                parts.append(box((c + s * 1.135, y, 0.27 + 0.53 * k), (0.37, 0.26, 0.51), ("#b9e0f1", "#cdeaf6")[k % 2], "shine", bevel=0.02, segments=1))
    n = max(2, round(wide / 1.05))
    for k in range(n):
        x = x0 + wide * (k + 0.5) / n
        parts.append(box((x, y + 0.30, high + 0.18), (0.60, 0.62, 0.52), "#c6e8f5", "shine", bevel=0.03, segments=1, edge="#dcf3fb"))
        parts.append(dye(blob("cap", (0.36, 0.38, 0.13), (x, y + 0.30, high + 0.46), look("#ffffff"), around=10, rings=5), snow_shade(high + 0.34, high + 0.55)))
    return parts


# --- round about ---

def lamps(a, b, sag, count, first, wires, bulbs):
    a, b = np.array(a, float), np.array(b, float)
    pts = [tuple(a * (1 - t) + b * t - (0, 0, 4 * sag * t * (1 - t))) for t in np.linspace(0, 1, 9)]
    wires.append(rope(pts, 0.022, "#54433f", around=4, steps=2))
    for k in range(count):
        t = (k + 0.6) / (count + 0.2)
        p = a * (1 - t) + b * t - (0, 0, 4 * sag * t * (1 - t))
        wires.append(turned([(0.045, -0.14), (0.045, -0.03), (0.02, 0.0)], tuple(p), "#54433f", around=6))
        c = LAMPS[(k + first) % len(LAMPS)]
        o = ball(tuple(p - (0, 0, 0.23)), (0.115, 0.115, 0.13), c, "glow", around=8, rings=6)
        bulbs.append(dye(o, lambda q, n, col: mix(col, "#fffbe0", 0.75 * max(0.0, -0.5 * n.x - 0.5 * n.y + 0.4 * n.z))))


def post(x, y, high, r, rings=1):
    z = height(x, y)
    parts = [dye(turned([(r * 1.1, z - 0.1), (r, high)], (x, y, 0), WOOD, around=9), lambda p, n, c: mix(mix(c, WOOD_DARK, 0.5 * (1 - p.z / high)), WOOD_LIGHT, 0.3 * (math.sin(9 * math.atan2(n.y, n.x)) > 0)))]
    parts.append(dye(blob("cap", (r * 1.35, r * 1.35, r * 0.8), (x, y, high + 0.02), look(SNOW), around=9, rings=5), snow_shade(high - 0.08, high + 0.1)))
    parts.append(dye(blob("foot", (r * 2.1, r * 1.9, r * 0.8), (x, y, z), look(SNOW), around=9, rings=4), snow_shade(z, z + 0.1)))
    for k in range(3 * rings):
        parts.append(ring((x, y, high - 0.42 + 0.10 * k), r * 1.05, 0.05, (ROPE, "#b98f57", ROPE)[k % 3], count=8, around=3))
    return parts


def fences():
    parts = []
    for s in (-1, 1):
        spots = [(s * 9.4, -1.6), (s * 8.05, -0.55), (s * 6.95, 0.75), (s * 6.1, 2.1)]
        for p in spots:
            parts += post(p[0], p[1], height(*p) + 1.05, 0.17)
        for p, q in zip([(s * 11.0, -2.6)] + spots, spots):
            if p == q:
                continue
            a, b = np.array((*p, height(*p) + 0.78)), np.array((*q, height(*q) + 0.78))
            o = rope([tuple(a * (1 - t) + b * t - (0, 0, 1.3 * t * (1 - t))) for t in np.linspace(0, 1, 7)], 0.05, ROPE, around=4, steps=2)
            parts.append(dye(o, lambda v, n, c: mix(c, "#8f6a3b", 0.7 if math.sin(30 * v.x + 18 * v.y) > 0.2 else 0.0)))
    return parts


def pine(x, y, high, tint):
    parts = [turned([(0.16 * high / 3, -0.2), (0.12 * high / 3, 0.6 * high / 3)], (x, y, height(x, y)), WOOD_DARK, around=6)]
    for k in range(3):
        z, r = height(x, y) + high * (0.16 + 0.25 * k), high * (0.30 - 0.075 * k)
        v = [(x, y, z + high * 0.36)]
        n = 9
        v += [(x + r * q * math.cos(TAU * i / n + k), y + r * q * math.sin(TAU * i / n + k), z + 0.19 * high * (q < 1)) for q in (0.45, 1.0) for i in range(n)]
        f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)]
        o = mesh_of("pine", v, f, look("#5f8f86"))
        if sum(p.normal.z for p in o.data.polygons) < 0:
            o.data.flip_normals()
        for i in range(n):  # snow hangs down in points
            o.data.vertices[1 + i].co.z -= 0.07 * high * (0.5 + 0.5 * math.sin(3 * i + k))
        parts.append(dye(o, lambda p, m, c, z=z, r=r: mix(mix("#ffffff", c, smooth(0.35, 0.80, math.hypot(p.x - x, p.y - y) / r)), "#c9b3d2", tint)))
    return parts


def igloo(x, y, r):
    z = height(x, y) - 0.1
    c = "#8fb4d6"
    parts = [turned([(r * 0.98 * math.cos(t), r * 0.80 * math.sin(t)) for t in (0, 0.35, 0.7, 1.05, 1.35)] + [(0.02, r * 0.80)], (x, y, z), c, around=16, sharp=80)]

    def on(s, h, out):
        a, t = math.pi + 0.1 + s, h
        q = r + out
        return (x + q * math.cos(t) * math.cos(a), y + q * math.cos(t) * math.sin(a), z + q * 0.80 * math.sin(t))
    o = bricks(on, math.pi - 0.2, 0.0, 1.35, 0.27, 0.42, 5)
    parts += o
    parts.append(dye(blob("top", (r * 0.42, r * 0.42, r * 0.16), (x, y, z + r * 0.78), look("#ffffff"), around=10, rings=5)))
    d = [(-0.42, 0), (0.42, 0), (0.42, 0.45)] + [(0.42 * math.cos(a), 0.45 + 0.42 * math.sin(a)) for a in np.linspace(0, math.pi, 7)[1:-1]] + [(-0.42, 0.45)]
    parts.append(place(slab([(k * 1.4, h * 1.25) for k, h in d], -r * 1.18, -r * 0.6, "#d5ecf7", bevel=0.04), (x, y, z)))
    parts.append(place(slab(d, -r * 1.20, -r * 0.7, "#54789f"), (x, y, z)))
    return parts


def twigs(x, y, scale, seed):
    """Bare branches with snow on their tips, in the corners of the picture."""
    rnd = random.Random(seed)
    parts = []
    z = height(x, y)

    def grow(a, d, long, r, deep):
        d = np.array(d) / np.linalg.norm(d)
        b = a + d * long
        parts.append(shapes.tube("twig", [tuple(a), tuple((a + b) / 2 + (0.02, 0, 0)), tuple(b)], [r, r * 0.85, r * 0.7], look("#7b5140"), around=5, steps=1))
        if deep == 0:
            parts.append(dye(blob("snow", (r * 2.6, r * 2.4, r * 4.4), tuple(b), look("#ffffff"), around=7, rings=5), snow_shade(b[2] - r * 4, b[2] + r)))
            return
        for s in (-1, 1):
            grow(b, d + (s * rnd.uniform(0.45, 0.75), rnd.uniform(-0.2, 0.2), 0.15), long * 0.72, r * 0.72, deep - 1)
    for k in range(4):
        grow(np.array((x + (k - 1.5) * 0.35 * scale, y + 0.15 * (k % 2), z - 0.05)), ((k - 1.5) * 0.4, 0, 1), 0.55 * scale * (1.2 - 0.2 * (k % 2)), 0.045 * scale, 2 if k in (1, 2) else 1)
    parts.append(dye(blob("drift", (1.2 * scale, 0.7 * scale, 0.32 * scale), (x, y, z), look(SNOW), around=14, rings=6), snow_shade(z, z + 0.3)))
    return parts


def sky():
    """A bent wall far away: warm at the bottom, lilac above, with hills and clouds."""
    rows = [(-3, "#ffe0a8"), (4, "#ffd59c"), (9, "#ffc09c"), (14, "#f5aeb0"), (20, "#d9a8c8"), (30, "#b8a0d0"), (48, "#a596cc")]
    n = 20
    r = 48.0
    v = [(r * math.sin(a), r * math.cos(a) - 6, z) for z, _c in rows for a in np.linspace(-1.5, 1.5, n + 1)]
    f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(len(rows) - 1) for i in range(n)]
    o = mesh_of("sky", v, f, look("#ffd59c", "glow"))
    if o.data.polygons[0].normal.y > 0:
        o.data.flip_normals()
    tone = {round(z, 1): c for z, c in rows}
    parts = [dye(o, lambda p, m, c: mix(tone[round(p.z, 1)], "#fff0c0", 0.0))]
    for x, w, h, c in ((-27, 13, 7.5, "#d7aebf"), (-15, 10, 5.0, "#e3bcc4"), (25, 14, 8.5, "#cfa9c2"), (13, 9, 4.6, "#e3bcc4"), (38, 10, 6, "#d9b1c2"), (-39, 11, 6.5, "#d0a9c0")):
        pts = [(-w, -2), (w, -2), (w * 0.55, h * 0.45), (w * 0.22, h * 0.80), (0, h), (-w * 0.25, h * 0.72), (-w * 0.6, h * 0.38)]
        y = math.sqrt(max(0.0, 44 ** 2 - x * x)) - 6
        o = mesh_of("hill", [(x + a, y, b) for a, b in pts], [tuple(range(7))], look(c, "glow"))
        if o.data.polygons[0].normal.y > 0:
            o.data.flip_normals()
        parts.append(dye(o, lambda p, m, k, h=h: mix(k, "#f6d3c4", 1 - max(0.0, p.z) / h)))
    for x, z, s in ((-26, 14.5, 1.0), (24, 18, 1.25), (-38, 21, 0.8)):
        y = math.sqrt(46 ** 2 - x * x) - 6
        for dx, dz, q in ((0, 0, 2.6), (-3.2, -0.6, 1.9), (3.0, -0.7, 2.1), (-5.6, -1.1, 1.2), (5.4, -1.2, 1.3), (1.2, 1.1, 1.8)):
            o = ball((x + dx * s, y, z + dz * s), (q * 1.5 * s, 0.4, q * 0.62 * s), "#ffd9bb", "glow", around=10, rings=4)
            parts.append(dye(o, lambda p, m, c, z=z, s=s: mix(c, "#f3b9b4", smooth(1.2, -2.0, (p.z - z) / s))))
    made("Sky", parts)


def flags():
    for k, (x, y, z, s) in enumerate(((-3.3, 5.6, 5.40, 1.05), (3.3, 5.6, 5.40, 1.05), (-7.0, 6.0, 4.0, 0.95), (7.0, 6.0, 4.0, 0.95))):
        battle_props.flag("blue")
        pole, cloth = bpy.data.objects["Pole"], bpy.data.objects["Cloth"]
        cloth.parent = pole
        pole.location, pole.scale = (x, y, z), (s, s, s)
        for o, name in ((pole, "Flag%d" % k), (cloth, "Cloth%d" % k)):
            o.name = o.data.name = name


def team():
    parts = floor()
    for k, (x, h) in enumerate(PODIUMS):
        parts += podium(x, h, k + 2)
    parts += tower(-3.3, 5.6, 1.2, 5.0, 1) + tower(3.3, 5.6, 1.2, 5.0, 2) + tower(-7.0, 6.0, 1.0, 3.6, 3) + tower(7.0, 6.0, 1.0, 3.6, 4)
    parts += curtain(-2.2, 2.2, 5.7, 3.9, 5, True) + curtain(-6.1, -4.3, 5.9, 2.7, 6) + curtain(4.3, 6.1, 5.9, 2.7, 7)
    for x, r in ((-8.2, 0.9), (-5.2, 1.0), (-3.4, 0.8), (3.3, 0.9), (5.3, 1.0), (8.1, 0.9), (-1.9, 0.6), (1.8, 0.6)):
        parts.append(dye(blob("foot", (r, r * 0.6, r * 0.45), (x, 4.45 + 0.1 * abs(x) * (abs(x) > 5), height(x, 4.6)), look(SNOW), around=10, rings=4), snow_shade(0, 0.4)))
    parts += fences()
    bulbs = []
    for s in (-1, 1):
        parts += post(s * 8.4, 1.7, 4.7, 0.19)
        lamps((s * 8.4, 1.6, 4.25), (s * 6.7, 4.95, 3.45), 0.45, 5, 0 if s < 0 else 2, parts, bulbs)
        lamps((s * 8.4, 1.6, 4.25), (s * 13.0, 0.2, 4.6), 0.7, 4, 1, parts, bulbs)
        lamps((s * 6.3, 4.95, 3.2), (s * 4.2, 4.75, 3.2), 0.35, 3, 3 if s < 0 else 1, parts, bulbs)
    lamps((-2.35, 4.75, 4.5), (2.35, 4.75, 4.5), 0.5, 6, 0, parts, bulbs)
    for s in (-1, 1):
        parts += arena.crate(s * 5.15, -1.5, 0.95, s * 18)
        for o in arena.pile(s * 5.6, 0.6, 0.80, 4, 9, 6):
            parts.append(o)
        parts += twigs(s * 6.0, -3.3, 1.0, 3 + s)
        parts += igloo(s * 10.8, 8.6, 1.8)
        for x, y, h in ((14.6, 9.5, 4.2), (16.6, 8.2, 5.0), (13.8, 13, 3.6), (10.0, 14, 3.0), (18.5, 12, 4.6), (8.6, 16, 2.8)):
            parts += pine(s * x + 0.4 * s, y, h, 0.15 + 0.035 * (y - 8))
    for x, y, r in ((-3.7, -3.0, 0.36), (4.6, -2.6, 0.32), (3.5, -3.5, 0.38)):
        o = battle_props.lumpy(r, 14, 9, int(r * 100), 0.05)
        parts.append(place(o, (x, y, r * 0.9 + height(x, y))))
    made("Scene", parts)
    made("Lights", bulbs)
    flags()
    sky()


if __name__ == "__main__":
    os.makedirs(os.path.join(shapes.OUT, "battle"), exist_ok=True)
    shapes.reset()
    team()
    shapes.export("battle/team")
