"""The valley of the big yeti (docs/references/battle_yeti_valley.jpg): assets/models/battle/arena_10.glb and .json. The same oval as the other small arenas
(arena.py), but rocks and snow around it, his cave with the bed at the back, and an empty middle where he walks. Only the penguins start here.
tools/blender/build.sh arena_yeti.py"""
import json
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arena  # noqa: E402
import shapes  # noqa: E402
from arena import A, B, SHADE, SNOW, TAU, edge, heap, outside, smooth, snow_shade, up  # noqa: E402
from battle_yeti import ICE, ICE_DARK, ICE_LIGHT, WOOD, WOOD_DARK, WOOD_LIGHT  # noqa: E402
from furniture_kit import ball, blob, box, dye, look, made, mix, place, ring, slab, stick, turned  # noqa: E402
from shapes import sheet, tube  # noqa: E402

ROCK, ROCK_DARK, ROCK_LIGHT = "#8b8fa3", "#5d6078", "#b3b5c2"
WARM, LAMP, IRON = "#ffb765", "#ffd98a", "#4a4356"
QUILT = ("#e4574d", "#f3b63f", "#3fa595", "#f3d9a8")
BUNTING = ("#e4574d", "#f3b63f", "#3fa595")
SPAWNS = [(0.0, 5.0), (-2.0, 6.0), (2.0, 6.0)]
# what one hides behind: x, z, turn (degrees)
ARCS = [(-6.4, -3.9, 38, 1), (-2.9, -5.6, -4, 1), (7.6, 2.9, 112, -1)]   # low walls of stone, bent
CUBES = [(4.0, -4.7), (4.5, 5.3)]
LOGS = [(7.6, -2.0, 24), (-4.4, 5.5, -14)]
ROCKS = [(-8.0, 0.2)]
BANK = [(-8.4, 3.9, 1.05, 0.85)]


def flat(o):
    for p in o.data.polygons:
        p.use_smooth = False
    return o


def rock(x, z, rx, high, seed, snow=True, h=0.0, around=8):
    """A boulder with hard edges, snow on its head."""
    rnd = random.Random(seed)
    rows = [(1.02, -0.12), (1.06, 0.30), (0.88, 0.72), (0.52, 1.0)]
    v = []
    for q, t in rows:
        for k in range(around):
            a = TAU * (k + 0.35 * rnd.random()) / around
            r = rx * q * rnd.uniform(0.86, 1.12)
            v.append(up(x + r * math.cos(a), z + r * math.sin(a), h + high * t * rnd.uniform(0.94, 1.05)))
    v.append(up(x, z, h + high * 1.04))
    f = []
    for i in range(len(rows) - 1):
        for k in range(around):
            a, b, c, d = i * around + k, i * around + (k + 1) % around, (i + 1) * around + (k + 1) % around, (i + 1) * around + k
            f += [(a, b, c), (a, c, d)]
    f += [((len(rows) - 1) * around + k, (len(rows) - 1) * around + (k + 1) % around, len(v) - 1) for k in range(around)]
    o = flat(shapes._object("rock", v, shapes._outwards(v, [list(q) for q in f]), look(ROCK)))
    tint = rnd.uniform(0.0, 0.35)
    parts = [dye(o, lambda p, n, c: mix(mix(mix(c, "#9a8c8c", tint), ROCK_LIGHT, 0.7 * max(0.0, n.z)), ROCK_DARK, 0.55 * max(0.0, 0.35 - n.z) + 0.25 * max(0.0, n.x)))]
    if snow:
        parts.append(dye(blob("cap", (rx * 0.80, rx * 0.76, high * 0.24 + 0.08), up(x, z, h + high * 0.93), look(SNOW), around=12, rings=6), snow_shade(h + high * 0.7, h + high * 1.1)))
        for k in range(3):
            a = rnd.uniform(0, TAU)
            parts.append(dye(blob("cap", (rx * 0.36, rx * 0.34, high * 0.16 + 0.05), up(x + rx * 0.6 * math.cos(a), z + rx * 0.6 * math.sin(a), h + high * 0.80), look(SNOW), around=9, rings=5), snow_shade(h + high * 0.6, h + high)))
    return parts


def arc_wall(x, z, turn, bend):
    """3.2 m of small stones with snow, bent."""
    parts, a = [], math.radians(turn)
    rnd = random.Random(int(x * 10))

    def at(t, d=0.0):
        s = t * 1.6
        q = bend * 0.55 * (t * t - 0.4) + d
        return x + s * math.cos(a) + q * math.sin(a), z - s * math.sin(a) + q * math.cos(a)
    for row in range(3):
        n = 6
        for k in range(n):
            t = -1 + (2 * k + 1 + (0.35 if row % 2 else -0.0)) / n
            if t > 1.0:
                continue
            px, pz = at(t)
            qx, qz = at(t + 0.05)
            w = math.atan2(-(qz - pz), qx - px)
            o = box((0, 0, 0), (0.52 + 0.04 * rnd.random(), 0.50, 0.31), "#a9b2c6", "soft", 0.07, edge="#c6cddb")
            much = rnd.uniform(0, 0.25)
            parts.append(place(dye(o, lambda p, m, c: mix(c, ROCK_DARK, much + 0.25 * max(0.0, -m.z))), up(px, pz, 0.15 + 0.31 * row), (0, 0, w)))
    top = [up(*at(t), 0.98 + 0.03 * math.sin(9 * t)) for t in (-1.02, -0.6, -0.2, 0.2, 0.6, 1.02)]
    parts.append(dye(tube("snow", top, [0.20, 0.29, 0.31, 0.29, 0.31, 0.20], look(SNOW), around=9, steps=2), snow_shade(0.75, 1.2)))
    for t in (-0.9, -0.3, 0.35, 0.95):
        parts.append(dye(blob("foot", (0.42, 0.34, 0.14), up(*at(t, 0.28 * (1 if t > 0 else -1)), 0), look(SNOW), around=9, rings=4), snow_shade(0, 0.12)))
    return parts


def cubes(x, z):
    """Three blocks of ice, a fourth on top."""
    parts = []
    for dx, dz, h, s, t in ((-0.52, 0.28, 0, 0.92, 0.2), (0.55, 0.22, 0, 0.88, -0.25), (0.05, -0.48, 0, 0.94, 0.5), (0.0, 0.02, 0.86, 0.86, 0.12), (-0.05, 0.98, 0, 0.36, 0.5)):
        o = box((0, 0, 0), (s, s, s), ICE, "shine", 0.09, edge=ICE_LIGHT)
        parts.append(place(dye(o, lambda p, n, c: mix(mix(c, ICE_DARK, 0.35 * (0.5 - p.z / s) + 0.2 * max(0.0, n.x)), "#ffffff", 0.45 * max(0.0, n.z))), up(x + dx, z + dz, h + s / 2 - 0.02), (0, 0, t)))
    for dx, dz, r in ((-0.8, 0.5, 0.4), (0.7, 0.62, 0.45), (0.5, -0.8, 0.5), (-0.6, -0.55, 0.45)):
        parts.append(dye(blob("foot", (r, r * 0.8, 0.14), up(x + dx, z + dz), look(SNOW), around=10, rings=4), snow_shade(0, 0.12)))
    parts.append(dye(blob("cap", (0.36, 0.34, 0.10), up(x, z, 1.71), look(SNOW), around=11, rings=5), snow_shade(1.65, 1.8)))
    return parts


def log(x, z, turn):
    parts = []
    o = tube("log", [(-1.35, 0, 0.44), (-0.5, 0, 0.46), (0.5, 0, 0.45), (1.35, 0, 0.44)], [0.44, 0.43, 0.44, 0.46], look(WOOD), around=16, steps=3)
    parts.append(dye(o, lambda p, n, c: mix(c, WOOD_DARK, 0.7 if math.sin(math.atan2(n.y, n.z) * 9 + p.x * 0.8) > 0.35 else 0.25 * max(0.0, -n.z))))
    for s in (-1, 1):
        for r, c in ((0.40, WOOD_LIGHT), (0.27, "#b98350"), (0.24, WOOD_LIGHT), (0.12, "#b98350"), (0.09, WOOD_LIGHT)):
            parts.append(ball((1.36 * s + 0.012 * s * (0.44 - r) * 6, 0, 0.44), (0.02, r, r), c, "soft", 18, 6))
    parts.append(dye(tube("branch", [(-0.35, 0, 0.75), (-0.42, 0.02, 1.0), (-0.52, 0.0, 1.16)], [0.14, 0.12, 0.10], look(WOOD_DARK), around=8, steps=1)))
    parts.append(dye(tube("snow", [(-1.25, 0, 0.86), (-0.7, 0, 0.90), (0.1, 0, 0.91), (0.7, 0, 0.90), (1.28, 0, 0.87)], [0.16, 0.24, 0.27, 0.24, 0.16], look(SNOW), around=9, steps=2), snow_shade(0.7, 1.1)))
    for px, py, r in ((-1.0, -0.42, 0.4), (0.9, 0.42, 0.45), (0.3, -0.46, 0.35)):
        parts.append(dye(blob("foot", (r * 1.3, r * 0.6, 0.15), (px, py, 0), look(SNOW), around=10, rings=4), snow_shade(0, 0.12)))
    for o in parts:
        place(dye(o), up(x, z), (0, 0, math.radians(turn)))
    return parts


def crystals(x, z, size, seed):
    rnd = random.Random(seed)
    parts = []
    for k in range(5):
        a = TAU * k / 5 + rnd.random()
        lean = 0.0 if k == 0 else 0.45
        long = size * (1.5 if k == 0 else rnd.uniform(0.7, 1.0))
        r = 0.0 if k == 0 else 0.34 * size
        o = shapes.crystal("crystal", up(x + r * math.cos(a), z + r * math.sin(a), -0.05), (lean * math.cos(a), -lean * math.sin(a), 1.0), long, 0.24 * size * (1.2 if k == 0 else 0.9), look("#6fdcf5", "glow"))
        flat(o)
        parts.append(dye(o, lambda p, n, c: mix(mix(c, "#d8fbff", 0.75 * max(0.0, -0.6 * n.x + 0.3 * n.z)), "#2fa3dc", 0.6 * max(0.0, 0.7 * n.x + 0.2))))
    parts.append(dye(blob("foot", (0.7 * size, 0.6 * size, 0.15), up(x, z), look(SNOW), around=12, rings=4), snow_shade(0, 0.12)))
    return parts


def lamp(x, z, side, high=2.1):
    """A lantern on a wooden post; its glass shines."""
    parts = [stick(up(x, z, -0.2), up(x, z, high), 0.10, WOOD), stick(up(x - 0.12 * side, z, high - 0.10), up(x + 0.72 * side, z, high - 0.02), 0.075, WOOD), stick(up(x, z, high - 0.55), up(x + 0.42 * side, z, high - 0.10), 0.05, WOOD_DARK)]
    parts.append(dye(blob("cap", (0.17, 0.17, 0.09), up(x, z, high + 0.02), look(SNOW), around=9, rings=5)))
    parts += lantern(x + 0.62 * side, z, high - 0.72)
    parts.append(dye(blob("foot", (0.36, 0.32, 0.14), up(x, z), look(SNOW), around=10, rings=4), snow_shade(0, 0.12)))
    return parts


def lantern(x, z, h, k=1.0):
    parts = [place(turned([(0.15 * k, 0.0), (0.15 * k, 0.05), (0.13 * k, 0.06)], (0, 0, 0), IRON, "soft", 4), up(x, z, h)), place(turned([(0.115 * k, 0.05 * k), (0.135 * k, 0.32 * k)], (0, 0, 0), LAMP, "glow", 4), up(x, z, h)),
             place(turned([(0.19 * k, 0.31 * k), (0.06 * k, 0.45 * k), (0.01, 0.46 * k)], (0, 0, 0), IRON, "soft", 4), up(x, z, h)), stick(up(x, z, h + 0.44 * k), up(x, z, h + 0.62 * k), 0.022, IRON)]
    return parts


def bunting(p, q, h0, h1, n, sag=0.45):
    a, b = np.array(up(*p, h0)), np.array(up(*q, h1))
    def at(t):
        m = a * (1 - t) + b * t
        return np.array((m[0], m[1], m[2] - sag * 4 * t * (1 - t)))
    parts = [tube("line", [tuple(at(k / 10)) for k in range(11)], 0.025, look("#8a5a3a"), around=5, steps=1)]
    for k in range(n):
        m0, m1 = at((k + 0.15) / n), at((k + 0.85) / n)
        tip = (m0 + m1) / 2 + np.array((0, -0.12, -0.36))
        v = [tuple(m0), tuple(m1), tuple(tip)]
        for f in ((0, 1, 2), (2, 1, 0)):
            parts.append(dye(shapes._object("flag", v, [f], look(BUNTING[k % 3]))))
    return parts


def pine(x, z, size, h=0.0):
    parts = [stick(up(x, z, h - 0.3), up(x, z, h + 0.7 * size), 0.17 * size, WOOD_DARK)]
    for r, z0, z1 in ((1.0, 0.45, 1.45), (0.78, 1.05, 1.95), (0.54, 1.6, 2.6)):
        n = 9
        cone = sheet("green", lambda u, v: up(x + size * r * (1 - v) * (1 + 0.10 * (round(u * n * 2) % 2)) * math.cos(TAU * u), z + size * r * (1 - v) * (1 + 0.10 * (round(u * n * 2) % 2)) * math.sin(TAU * u), h + size * (z0 + (z1 - z0) * v - 0.10 * (round(u * n * 2) % 2) * (1 - v))), n * 2, 2, look("#3f8a6a"), closed=True)
        if sum(p.normal.z for p in cone.data.polygons) < 0:
            cone.data.flip_normals()
        parts.append(dye(cone, lambda p, m, c: mix(c, "#24594f", 0.6 * max(0.0, m.x))))
        white = sheet("snow", lambda u, v: up(x + size * r * (0.86 - 0.86 * v) * (1 - 0.14 * (round(u * n * 2) % 2)) * math.cos(TAU * u), z + size * r * (0.86 - 0.86 * v) * (1 - 0.14 * (round(u * n * 2) % 2)) * math.sin(TAU * u), h + size * (z0 + 0.20 + (z1 - z0 - 0.12) * v)), n * 2, 2, look(SNOW), closed=True)
        if sum(p.normal.z for p in white.data.polygons) < 0:
            white.data.flip_normals()
        parts.append(dye(white, lambda p, m, c: mix(c, SHADE, 0.7 * max(0.0, m.x))))
    return parts


def foot_print(x, z, turn, left):
    """A yeti was here."""
    c, s = math.cos(turn), math.sin(turn)
    parts = []
    for dx, dz, rx, rz in ((0, 0.10, 0.24, 0.36), (-0.20, -0.36, 0.07, 0.09), (-0.07, -0.43, 0.075, 0.095), (0.07, -0.43, 0.075, 0.095), (0.20, -0.36, 0.07, 0.09)):
        dx = dx * (1 if left else -1)
        n = 14 if rx > 0.1 else 8
        v = [up(x + (dx + rx * math.cos(TAU * k / n)) * c - (dz + rz * math.sin(TAU * k / n)) * s, z + (dx + rx * math.cos(TAU * k / n)) * s + (dz + rz * math.sin(TAU * k / n)) * c, 0.022) for k in range(n)]
        o = shapes._object("print", v, [list(range(n))[::-1]], look("#b3cbe6"))
        if o.data.polygons[0].normal.z < 0:
            o.data.flip_normals()
        parts.append(dye(o))
    return parts


def disc(x, z):
    """A round place of flat stones."""
    parts = [dye(blob("disc", (0.95, 0.80, 0.03), up(x, z, 0.0), look("#c3c9d6"), around=20, rings=4))]
    for k in range(11):
        a = TAU * k / 11
        parts.append(place(box((0, 0, 0), (0.44, 0.24, 0.07), "#a7acbc", "soft", 0.03, edge="#c4c8d4"), up(x + 1.0 * math.cos(a), z + 0.85 * math.sin(a), 0.02), (0, 0, -a + math.pi / 2)))
    return parts


# --- the cave ---

CAVE = (0.6, -11.3)


def clock(x, z, h, k=1.0):
    """A giant alarm clock without numbers, looks to the camera."""
    gold, face = "#f3b63f", "#fff6e2"
    parts = [turned([(0.62, 0.16), (0.70, 0.10), (0.72, 0.0), (0.70, -0.14), (0.4, -0.2)], (0, 0, 0), gold, "shine", 26), turned([(0.01, 0.12), (0.60, 0.12)], (0, 0, 0), face, "soft", 26)]
    for i in range(12):
        a = TAU * i / 12
        parts.append(box((0.50 * math.sin(a), 0.50 * math.cos(a), 0.125), (0.05, 0.05, 0.02), "#6b4a3a", "soft", 0.0))
    parts += [stick((0, 0, 0.15), (0.24, 0.16, 0.15), 0.035, "#4a3a44"), stick((0, 0, 0.15), (-0.06, 0.40, 0.15), 0.028, "#4a3a44"), ball((0, 0, 0.15), 0.06, "#e4574d", "shine", 10, 6)]
    for o in parts:
        place(dye(o), (0, 0, 0), (math.pi / 2, 0, 0))
    for s in (-1, 1):
        parts.append(ball((0.40 * s, 0, 0.78), (0.27, 0.22, 0.20), gold, "shine", 14, 8, (0, 0.5 * s, 0)))
        parts.append(stick((0.36 * s, 0, -0.55), (0.50 * s, 0, -0.86), 0.07, "#c98a2c", "shine"))
    parts.append(tube("grip", [(-0.24, 0, 0.90), (-0.18, 0, 1.14), (0.18, 0, 1.14), (0.24, 0, 0.90)], 0.04, look("#c98a2c", "shine"), around=7, steps=3))
    return [place(o, up(x, z, h + 0.86 * k), (0.25, 0, 0.15)) for o in [scaled(dye(o), k) for o in parts]]


def scaled(o, k):
    for v in o.data.vertices:
        v.co *= k
    return o


def bed(x, z, turn, h):
    parts = [box((0, 0, 0.34), (2.0, 3.0, 0.34), WOOD, "soft", 0.10), box((0, 0.05, 0.58), (1.86, 2.8, 0.30), "#fbf0dc", "soft", 0.12)]
    for y, tall in ((1.48, 1.45), (-1.48, 0.78)):
        parts.append(box((0, y, tall * 0.55), (1.9, 0.14, tall * 0.75), WOOD_LIGHT, "soft", 0.06))
        parts.append(tube("top", [(-0.95, y, tall * 0.88), (0, y, tall * 1.08), (0.95, y, tall * 0.88)], 0.10, look(WOOD), around=8, steps=4))
        for s in (-1, 1):
            parts += [stick((1.0 * s, y, 0), (1.0 * s, y, tall), 0.11, WOOD), ball((1.0 * s, y, tall + 0.08), 0.15, WOOD_LIGHT, "soft", 10, 7)]
    o = blob("pillow", (0.78, 0.44, 0.20), (0, 1.0, 0.86), look("#a9d6f0"), rot=(0.25, 0, 0), around=20, rings=9)
    parts.append(dye(o, lambda p, n, c: mix(c, "#ffffff", 0.4 * max(0.0, n.z))))
    nx, ny = 5, 5

    def over(u, v):
        px = (u - 0.5) * 2.5
        drop = max(0.0, abs(px) - 0.95)
        puff = 0.05 * abs(math.sin(math.pi * nx * u) * math.sin(math.pi * ny * v))
        return (px - math.copysign(drop * 0.75, px), -1.42 + 2.0 * v, 0.79 + puff + 0.05 * math.sin(3 * v) - drop * 1.2)
    q = sheet("quilt", over, nx * 5, ny * 5, look(QUILT[0]))
    if sum(p.normal.z for p in q.data.polygons) < 0:
        q.data.flip_normals()

    def patch(p, n, c):
        i, k = int((p.x / 2.5 + 0.5) * nx), int((p.y + 1.42) / 2.0 * ny)
        return mix(np.array(shapes.linear(QUILT[(i * 2 + k) % 4])), "#5a2840", 0.25 * max(0.0, 0.6 - n.z))
    parts.append(dye(q, patch))
    parts.append(dye(tube("turned", [(-1.0, 0.60, 0.80), (0, 0.62, 0.88), (1.0, 0.60, 0.80)], [0.14, 0.17, 0.14], look("#fbf0dc"), around=9, steps=3)))
    return [place(dye(o), up(x, z, h), (0, 0, math.radians(turn))) for o in parts]


def cave():
    x0, z0 = CAVE
    parts = []
    # the warm inside: a niche, open to the camera
    inside = sheet("inside", lambda u, v: up(x0 + 3.7 * math.cos(math.pi * u) * (1 - 0.15 * v), z0 - 1.7 * math.sin(math.pi * u) * (1 - 0.25 * v), 3.7 * v), 14, 6, look("#a8683f"))
    middle = np.array(up(x0, z0 + 1, 1.5))
    if sum(np.dot(np.array(p.normal), middle - np.array(p.center)) for p in inside.data.polygons) < 0:
        inside.data.flip_normals()
    parts.append(dye(inside, lambda p, n, c: mix(mix(c, WARM, 0.75 * math.exp(-((p.x - x0) / 2.0) ** 2) * (1 - 0.18 * p.z)), "#4a2f3c", 0.18 * p.z + 0.10 * math.sin(5 * p.x) * math.sin(4 * p.z))))
    floor = turned([(3.75, -0.1), (3.75, 0.20), (3.55, 0.28), (0.01, 0.28)], (0, 0, 0), "#b79a86", "soft", 26, 30, 0.72)
    parts.append(place(dye(floor, lambda p, n, c: mix(mix(c, WARM, 0.55 * max(0.0, 1 - math.hypot(p.x, p.y) / 3.6) if p.z > 0.2 else 0.0), "#7a6468", 0.45 if (math.sin(2.6 * p.x + math.sin(2 * p.y)) > 0.93 or math.sin(3.0 * p.y + math.sin(2 * p.x)) > 0.93) else 0.0)), up(x0, z0 + 0.7, 0)))
    rnd = random.Random(5)
    for k in range(11):  # the arch
        a = math.pi * k / 10
        r = 4.25
        if 0 < k < 10:
            parts += arch_stone(x0 + r * math.cos(a), z0 - 0.5, 0.3 + 3.65 * math.sin(a), rnd)
    for s in (-1, 1):
        parts += rock(x0 + 4.5 * s, z0 + 0.5, 1.15, 2.1, 40 + s) + rock(x0 + 4.2 * s, z0 + 2.2, 0.85, 1.2, 50 + s)
        parts += rock(x0 + 6.2 * s, z0 - 0.6, 1.6, 3.2, 60 + s) + rock(x0 + 5.4 * s, z0 - 2.4, 1.9, 4.3, 70 + s)
    parts.append(dye(blob("roof", (5.4, 2.5, 1.35), up(x0, z0 - 1.9, 4.0), look(SNOW), around=26, rings=9), snow_shade(3.2, 5.0)))
    for k in range(9):
        a = math.pi * (k + 0.5) / 9
        q = up(x0 + 3.9 * math.cos(a), z0 - 0.35, 0.25 + 4.35 * math.sin(a))
        parts.append(dye(blob("snow", (0.75, 0.6, 0.32), q, look(SNOW), around=11, rings=6), snow_shade(q[2] - 0.3, q[2] + 0.3)))
    parts += bed(x0 + 1.1, z0 + 0.7, -16, 0.28)
    parts += [box(up(x0 - 1.75, z0 - 0.05, 0.62), (1.5, 0.8, 0.12), WOOD_LIGHT, "soft", 0.04)] + [box(up(x0 - 1.75 + 0.6 * s, z0 - 0.05, 0.42), (0.16, 0.6, 0.34), WOOD, "soft", 0.03) for s in (-1, 1)]
    parts += clock(x0 - 1.8, z0 - 0.05, 0.68, 0.95)
    parts += [q for x, z in ((-3.0, 1.5), (3.05, 1.55)) for q in lantern(x0 + x, z0 + z, 0.28, 1.5)]
    for k in range(3):  # steps down to the snow
        parts.append(box(up(x0 - 0.5, z0 + 3.35 + 0.36 * k, 0.26 - 0.08 * k), (2.0, 0.32, 0.09), WOOD_LIGHT, "soft", 0.03, edge=WOOD))
    return parts


def arch_stone(x, z, h, rnd):
    o = blob("stone", (0.85 * rnd.uniform(0.9, 1.15), 0.75, 0.72 * rnd.uniform(0.9, 1.1)), up(x, z, h), look(ROCK), rot=(rnd.random(), rnd.random(), rnd.random()), around=7, rings=5)
    return [dye(flat(o), lambda p, n, c: mix(mix(c, ROCK_LIGHT, 0.7 * max(0.0, n.z)), WARM if n.z < -0.2 else ROCK_DARK, 0.45 * max(0.0, 0.3 - n.z)))]


# --- all together ---

def ringing():
    """Rocks all round, high at the back and at the sides, low in front."""
    rnd = random.Random(12)
    parts, s, end = [], 0.0, arena.AT[-1]
    while s < end - 0.6:
        x, y, _ = edge(s)
        z = -y
        back = 1 - smooth(-6.0, 6.5, z)
        r = rnd.uniform(0.62, 0.95) + 0.25 * back
        if not (abs(x - CAVE[0]) < 4.3 and z < -5):
            q = edge(s, r * 0.95)
            parts += rock(q[0], -q[1], r, 0.65 + 1.15 * back * rnd.uniform(0.75, 1.1), int(s * 7), rnd.random() < 0.85)
            if z < 3.0:
                q = edge(s, 2.6)
                parts += rock(q[0], -q[1], 1.5, 1.3 + 2.0 * back, int(s * 5) + 3)
        s += r * 1.55
    return parts


def valley():
    arena.SPOTS[:] = [(x, z, 1.5, 0.25) for x, z, *_ in ARCS + CUBES + LOGS + ROCKS] + [(0.0, -7.2, 2.0, 0.15)]
    parts = arena.ground([], [], paths=[], hollow=False)
    path = [(0.4, -6.4, 0.1), (-0.3, -5.2, 0.0), (0.3, -4.0, -0.15), (-1.2, -2.6, 0.5), (-2.4, -1.2, 0.35), (-2.2, 0.4, 0.1), (-3.0, 1.8, 0.2), (-2.6, 3.2, 0.0), (2.4, -1.6, -0.9), (3.4, -0.6, -0.7), (3.2, 0.9, -0.3), (4.2, 2.2, -0.4)]
    for k, (x, z, t) in enumerate(path):
        parts += foot_print(x, z, math.pi - t, k % 2 == 0)
    for x, z in ((-11.4, -1.6), (11.5, 0.9), (-10.6, 5.0), (10.4, 5.2)):
        parts += disc(x, z)
    for x, z, r in ((-9.9, -4.6, 2.2), (9.9, -4.8, 2.2), (-9.9, 2.4, 1.5), (9.6, 3.6, 1.5)):  # warm light of the lamps on the snow
        glow = blob("light", (r, r * 0.8, 0.012), up(x, z, 0.012), look("#ffe3bd"), around=20, rings=4)
        parts.append(dye(glow, lambda p, n, c, x=x, z=z, r=r: mix(c, "#e9f1fb", min(1.0, math.hypot(p.x - x, (p.y + z) / 0.8) / r))))
    arena.trim(made("Ground", parts))
    parts = ringing() + cave()
    for one in ARCS:
        parts += arc_wall(*one)
    for one in CUBES:
        parts += cubes(*one)
    for one in LOGS:
        parts += log(*one)
    for x, z in ROCKS:
        parts += rock(x, z, 0.72, 1.15, 3) + rock(x - 0.85, z + 0.35, 0.46, 0.6, 4) + rock(x + 0.75, z + 0.42, 0.42, 0.55, 5)
    for i, (x, z, r, h) in enumerate(BANK):
        parts.append(heap(x, z, r, h, i))
    for x, z, k, seed in ((-4.6, -7.75, 0.95, 1), (5.9, -7.3, 1.05, 2), (-10.9, -3.6, 0.8, 3), (11.4, -3.2, 0.7, 4), (-12.3, 1.3, 0.55, 5), (8.4, -9.0, 1.2, 6)):
        parts += crystals(x, z, k, seed)
    parts += [stick(up(-1.15, -5.75, -0.1), up(-1.15, -5.75, 1.75), 0.08, WOOD), dye(blob("cap", (0.14, 0.14, 0.08), up(-1.15, -5.75, 1.76), look(SNOW), around=8, rings=5))]
    for h, c, s in ((1.42, "#e4574d", 1), (1.02, "#4a9be0", -1)):
        out = [(-0.42 * s, 0.12), (0.30 * s, 0.12), (0.50 * s, 0.0), (0.30 * s, -0.12), (-0.42 * s, -0.12)]
        for k, tint in ((1.0, "#f3b63f"), (0.74, c)):
            parts.append(place(dye(slab([(x * k, z * k) for x, z in out], -0.05 - 0.03 * (k < 1), 0.03, tint)), up(-1.15, -5.68, h), (0, 0.08 * s, 0)))
    for x, z, t in ((-8.9, 5.15, 0.6), (-7.2, 2.75, -0.15), (-9.6, 3.0, 0.9)):
        q = []
        for s in (-1, 1):
            q += [stick((0.55 * s, 0, -0.1), (0.55 * s, 0, 0.62), 0.07, WOOD), dye(blob("cap", (0.11, 0.11, 0.07), (0.55 * s, 0, 0.63), look(SNOW), around=8, rings=5))]
        q += [stick((-0.62, 0, h), (0.62, 0, h), 0.05, WOOD_LIGHT) for h in (0.22, 0.44)]
        parts += [place(dye(o), up(x, z), (0, 0, t)) for o in q]
    parts += lamp(-9.7, -5.6, 1) + lamp(9.9, -5.6, -1) + lamp(-12.0, 3.2, 1, 1.8) + lamp(12.0, 3.0, -1, 1.8)
    parts += bunting((-9.7, -5.7), (-4.0, -9.4), 2.2, 3.1, 8) + bunting((9.9, -5.7), (5.2, -9.4), 2.2, 3.1, 7)
    for x, z, k, h in ((-15.6, -5.8, 1.45, 0.8), (-13.4, -9.4, 1.6, 1.2), (-8.6, -12.2, 1.5, 1.6), (15.4, -6.0, 1.5, 0.8), (13.2, -9.8, 1.6, 1.2), (9.9, -13.0, 1.4, 1.6), (-16.4, -0.6, 1.3, 0.4), (16.6, 0.2, 1.35, 0.4), (-15.8, 5.2, 1.1, 0.2), (15.9, 5.6, 1.1, 0.2)):
        parts += pine(x, z, k, h)
    arena.trim(made("Walls", parts))


def boxes(x, z, turn, bend):
    """The bent wall as three straight pieces."""
    a, out = math.radians(turn), []
    for t in (-0.67, 0.0, 0.67):
        s, q = t * 1.6, bend * 0.55 * (t * t - 0.4)
        out.append({"at": [round(x + s * math.cos(a) + q * math.sin(a), 3), round(z - s * math.sin(a) + q * math.cos(a), 3)], "size": [1.15, 0.52], "turn": round(turn - math.degrees(math.atan(bend * 0.55 * 2 * t / 1.6)), 1), "high": 1.1, "kind": "stones"})
    return out


def write():
    walls = [w for one in ARCS for w in boxes(*one)]
    walls += [{"at": [x, z], "round": 1.0, "high": 1.5, "kind": "ice"} for x, z in CUBES]
    walls += [{"at": [x, z], "size": [2.75, 0.85], "turn": t, "high": 0.95, "kind": "log"} for x, z, t in LOGS]
    walls += [{"at": [x, z], "round": 0.9, "high": 1.1, "kind": "rock"} for x, z in ROCKS] + [{"at": [x, z], "round": r, "high": h, "kind": "drift"} for x, z, r, h in BANK]
    data = {"edge": [[round(A * math.cos(a), 3), round(B * math.sin(a), 3)] for a in np.arange(48) * TAU / 48], "walls": walls, "bushes": [], "puddles": [],
            "bases": {"blue": {"spawn": [list(p) for p in SPAWNS]}, "orange": {"spawn": [[0, -5.5], [-1.5, -5.5], [1.5, -5.5]]}}, "looks": {}, "home": [0.4, -6.6]}
    with open(os.path.join(shapes.OUT, "battle/arena_10.json"), "w") as f:
        f.write("{\n" + ",\n".join('"%s": %s' % (k, json.dumps(v)) for k, v in data.items()) + "\n}\n")


if __name__ == "__main__":
    shapes.reset()
    valley()
    shapes.export("battle/arena_10")
    write()
