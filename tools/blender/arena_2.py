"""The second arena of the snowball battle, a cove of pirates (docs/references/battle_arena_2.jpg): assets/models/battle/arena_2.glb and .json, and the
hideout palm.glb. A river runs round an island with a chest; two bridges, and dry ways round both ends of the river. Made of the pieces of arena.py.
tools/blender/build.sh arena_2.py"""
import math
import os
import random
import sys

import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arena  # noqa: E402
import battle_props  # noqa: E402
import shapes  # noqa: E402
from arena import A, B, FLOOR, ICE_DARK, ROPE, SHADE, SNOW, TAU, TEAM, WOOD, WOOD_DARK, WOOD_LIGHT, both, edge, heap, smooth, snow_shade, up  # noqa: E402
from furniture_kit import ball, blob, box, dye, look, made, mesh_of, mix, place, ring, rope, sheet, slab, turned  # noqa: E402

OUTER, INNER = (4.45, 4.10), (3.05, 2.85)          # the river round the island: half axes
ARM, REACH = 0.85, 6.05                            # its arms to the back and to the front: half width, how far from the middle
BRIDGE = 1.15                                      # half width of the gap in the water
CHEST = 0.95
SHIP = {"at": (-10.1, -4.25), "size": (4.4, 2.1), "turn": 10.0, "high": 1.3}
FENCES = [((-6.90, -1.45), (-7.20, -0.40)), ((-7.20, -0.40), (-7.02, 0.65)), ((-10.45, 2.95), (-8.75, 2.45))]
DRIFTS = [(-5.95, -4.55, 1.0, 1.05)]
BARRELS = [(-7.75, -6.15, 0.52), (-6.85, -6.75, 0.52)]
CRATE = {"at": (-5.35, 5.0), "size": 1.3, "turn": 24.0}
PILES = [(-11.95, -0.85, 0.75, 4), (-6.45, 5.35, 0.45, 3)]
PALMS = [(-3.9, -6.85, 1.15), (-10.4, 4.3, 1.25)]
TWIGS = [(-2.75, 6.75, 1.1)]
PUDDLES = [(-2.6, -5.6, 0.8), (-5.75, 0.6, 0.75), (-7.9, 4.7, 1.05)]
SPAWNS = [(-10.4, -1.7), (-9.2, -2.0), (-8.9, -0.6)]


def shore(axes, count=64):
    """A bank round the middle, the same on the left and on the right."""
    out = []
    for a in np.arange(count) * TAU / count:
        k = 1 + 0.022 * math.cos(6 * a) + 0.018 * math.sin(5 * a) + 0.012 * math.cos(10 * a)
        out.append((axes[0] * k * math.cos(a), axes[1] * k * math.sin(a)))
    return out


def arm(z):
    """Half the width of an arm at the distance z from the middle."""
    return (ARM * (1 + 0.10 * math.sin(2.6 * z)) + 0.75 * math.exp(-(z - 4.1) / 0.42)) * math.sqrt(max(0.0, 1 - max(0.0, (z - REACH + 0.8) / 0.8) ** 2))


def river():
    """The whole outer bank with both arms, and the island."""
    ring_ = shore(OUTER)
    out = []
    n = len(ring_)
    for s in (1, -1):  # z towards the camera first, then to the back
        part = [q for q in ring_ if q[1] * s > 0 and abs(q[0]) > 1.85]
        part.sort(key=lambda q: math.atan2(q[1], q[0]) % TAU)
        cut = [k for k in range(len(part) - 1) if part[k][0] * part[k + 1][0] < 0][0]
        first, last = part[:cut + 1], part[cut + 1:]
        side = 1 if first[-1][0] > 0 else -1
        z0 = OUTER[1] + 0.02
        zs = list(np.linspace(z0, REACH - 0.02, 8))
        out += first + [(side * arm(z), s * z) for z in zs] + [(-side * arm(z), s * z) for z in reversed(zs)] + last
    assert n
    return [out, shore(INNER, 48)]


def water_file():
    """Two bent polygons with the bridges between them."""
    outer, inner = river()
    out = []
    for s in (1, -1):
        o = [q for q in outer if q[1] * s > BRIDGE]
        i = [q for q in inner if q[1] * s > BRIDGE]

        def on(line, x_sign):  # the point of the bank exactly at the bridge
            for (ax, az), (bx, bz) in zip(line, line[1:] + line[:1]):
                if ax * x_sign > 0 and (az - s * BRIDGE) * (bz - s * BRIDGE) <= 0 and az != bz:
                    t = (s * BRIDGE - az) / (bz - az)
                    return (ax + (bx - ax) * t, s * BRIDGE)
        first = 1 if o[0][0] > 0 else -1
        order = lambda q: (math.atan2(q[1], q[0]) % TAU)  # noqa: E731
        i.sort(key=order)
        if (i[0][0] > 0) != (first > 0):
            i.reverse()
        out.append([on(outer, first)] + o + [on(outer, -first), on(inner, -first)] + i[::-1] + [on(inner, first)])
    return out


def bank(line, outwards):
    """The edge of the snow: a soft lip, then ice down into the water. outwards = 1: land is outside of the line."""
    p = np.array(line)
    d = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    n = np.stack([d[:, 1], -d[:, 0]], 1) / np.linalg.norm(d, axis=1)[:, None]
    if sum(p[k][0] * p[(k + 1) % len(p)][1] - p[k][1] * p[(k + 1) % len(p)][0] for k in range(len(p))) < 0:
        n = -n
    n = n * outwards
    rows = [(0.42, None, None), (0.22, 0.045, SNOW), (0.04, 0.030, "#ffffff"), (-0.03, -0.06, "#cdeaf6"), (-0.02, -0.16, "#a9dcf0"), (0.02, -0.55, "#5fa9d0")]
    m = len(p)
    v, c = [], []
    for off, level, colour in rows:
        for k in range(m):
            h = level
            x, z = p[k] + n[k] * off
            wave = 0.012 * math.sin(2.1 * k)
            if h is not None and h > 0 and abs(z) < BRIDGE + 0.12 and abs(x) > 2:
                h = -0.045  # under the planks
            v.append(up(x, z, arena.height(x, z) + 0.004 if h is None else h + wave))
            c.append(mix(FLOOR, SHADE, arena.shade_at(x, z)) if h is None else mix(colour, "#ffffff", 0.22 * (math.sin(1.7 * k) > 0.3) * (h < 0)))
    out = []
    for a, b, kind in ((0, 3, "soft"), (3, 5, "shine")):
        f = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(a, b) for i in range(m)]
        o = mesh_of("bank", v, f, look(SNOW, kind))
        good = sum(q.normal.z * q.area for q in o.data.polygons) if kind == "soft" else sum(np.dot(q.normal, (*-(n[q.vertices[0] % m]) * (1, -1), 0)) for q in o.data.polygons)
        if good < 0:
            o.data.flip_normals()
        points = np.array(v)
        out.append(dye(o, lambda q, _n, _c, points=points, c=c: c[int(np.argmin(((points - q) ** 2).sum(1)))]))
    return out


def water(lines):
    """One sheet at -0.24, light at the banks, with thin ripples along them."""
    grown = [np.array(lines[0]) * 1.03, np.array(lines[1]) * 0.96]
    pts = [(x, z) for x in np.arange(-4.8, 4.9, 0.6) for z in np.arange(-6.6, 6.7, 0.6)]
    v = [Vector(q) for q in pts]
    edges = []
    for line in grown:
        n = len(v)
        v += [Vector(q) for q in line]
        edges += [(n + k, n + (k + 1) % len(line)) for k in range(len(line))]
    v2, _e, faces, *_rest = delaunay_2d_cdt(v, edges, [], 0, 1e-5)
    grown = [[tuple(q) for q in g] for g in grown]
    f = [tuple(q) for q in faces if arena.wet(*(sum((v2[k] for k in q), Vector((0, 0))) / len(q)), grown)]
    o = mesh_of("water", [up(q.x, q.y, -0.24) for q in v2], f, look("#2fa9bf", "shine"))
    if sum(q.normal.z for q in o.data.polygons) < 0:
        o.data.flip_normals()
    every = np.concatenate([np.array(q) for q in lines])
    parts = [dye(o, lambda p, n, c: mix(mix("#78cfe0", "#2b9fbc", float(np.min(np.hypot(*(every - (p.x, -p.y)).T))) / 0.55), "#8fe3ea", 0.35 * max(0.0, math.sin(2.2 * p.x + 1.1) * math.sin(1.9 * p.y))))]
    for line, k in ((lines[0], 0.93), (lines[1], 1.10), (lines[1], 1.19)):
        q = np.array(line)
        m = len(q)
        v, f = [], []
        for i in range(m):
            w = 0.022 * max(0.0, math.sin(5 * TAU * i / m + 9 * k) + 0.35)
            for s in (-1, 1):
                x, z = q[i] * (k + s * w / 3.2) if k > 1 else q[i] - np.sign(q[i]) * 0 + q[i] * (k - 1 + s * w / 4)
                v.append(up(x, z, -0.232))
        for i in range(m):
            if math.sin(5 * TAU * i / m + 9 * k) > -0.35 and math.sin(5 * TAU * (i + 1) / m + 9 * k) > -0.35 and (k > 1 or abs(q[i][0]) > 1.4):
                j = (i + 1) % m
                f.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
        o = mesh_of("ripple", v, f, look("#c9f4f6", "shine"))
        if sum(p.normal.z for p in o.data.polygons) < 0:
            o.data.flip_normals()
        parts.append(dye(o))
    made("Water", parts)


def bridge(side):
    """Planks from the bank to the island, flat with the snow; posts with ropes at the corners."""
    parts = []
    rnd = random.Random(3)
    x0, x1 = INNER[0] - 0.42, OUTER[0] + 0.42
    n = 6
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        c = (WOOD, "#b67e4a", "#9c6536")[rnd.randrange(3)]
        o = box((side * x, rnd.uniform(-0.03, 0.03), -0.035), ((x1 - x0) / n - 0.025, 2 * BRIDGE + 0.05, 0.11), c, bevel=0.015, segments=1, edge=WOOD_LIGHT, turn=(0, 0, rnd.uniform(-0.02, 0.02)))
        parts.append(dye(o, lambda p, m, col: mix(col, WOOD_DARK, 0.4 * (m.z < 0.3))))
        if k % 2 == 0:
            s = rnd.choice((-1, 1))
            parts.append(dye(blob("snow", (0.11, 0.24, 0.030), (side * x, s * 0.75, 0.022), look(SNOW), around=8, rings=4)))
    for y in (-1, 1):
        parts.append(box((side * (x0 + x1) / 2, y * (BRIDGE - 0.12), -0.14), (x1 - x0, 0.12, 0.12), WOOD_DARK, bevel=0))
        tops = []
        for x in (x0 + 0.12, x1 - 0.12):
            at = (side * x, y * (BRIDGE + 0.12), 0)
            parts.append(dye(turned([(0.105, -0.5), (0.10, 0.62)], at, WOOD, around=6), lambda p, m, c: mix(c, WOOD_DARK, 0.45 * (1 - p.z))))
            parts.append(dye(blob("cap", (0.14, 0.14, 0.09), (*at[:2], 0.64), look(SNOW), around=7, rings=4), snow_shade(0.58, 0.70)))
            parts.append(ring((*at[:2], 0.46), 0.115, 0.032, ROPE, count=6, around=3))
            tops.append(np.array((*at[:2], 0.47)))
        a, b = tops
        parts.append(rope([tuple(a * (1 - t) + b * t - (0, 0, 0.9 * t * (1 - t))) for t in np.linspace(0, 1, 6)], 0.032, ROPE, around=5, steps=1))
    return parts


def little_fish(at, size, body, fin, turn):
    """Few triangles; looks to -X."""
    parts = [ball((0, 0, 0), (0.5, 0.17, 0.30), body, "shine", around=9, rings=6), slab([(0.40, 0.0), (0.72, -0.22), (0.66, 0.0), (0.72, 0.22)], -0.03, 0.03, fin, "shine"),
             slab([(-0.18, 0.24), (0.22, 0.20), (0.20, 0.38), (-0.05, 0.40)], -0.025, 0.025, fin, "shine")]
    parts += [ball((-0.31, s * 0.125, 0.06), (0.055, 0.03, 0.055), "#26303e", around=6, rings=4) for s in (-1, 1)]
    for o in parts:
        o.data.transform(Matrix.Scale(size, 4))
        place(dye(o, lambda p, n, c: mix(c, "#ffffff", 0.35 * max(0.0, n.z))), at, turn)
    return parts


def chest():
    """Full of fish and coins; the lid is open."""
    gold, wood = "#f2bd3d", "#8d5530"
    w, d, h = 1.45, 0.90, 0.55
    parts = [box((0, 0, h / 2), (w, d, h), wood, bevel=0.02, segments=1)]
    for z in (0.19, 0.37):
        parts.append(box((0, -d / 2 - 0.004, z), (w - 0.1, 0.012, 0.014), WOOD_DARK, bevel=0))
    for x in (-w / 2 + 0.05, w / 2 - 0.05):
        for y in (-d / 2 + 0.05, d / 2 - 0.05):
            parts.append(box((x, y, h / 2), (0.15, 0.15, h + 0.03), gold, "shine", bevel=0.02, segments=1))
    for z in (0.05, h - 0.03):
        parts.append(box((0, -d / 2, z), (w + 0.04, 0.06, 0.09), gold, "shine", bevel=0.015, segments=1))
        for s in (-1, 1):
            parts.append(box((s * w / 2, 0, z), (0.06, d, 0.09), gold, "shine", bevel=0.015, segments=1))
    parts += [box((0, -d / 2 - 0.05, h - 0.06), (0.22, 0.05, 0.24), "#ffd766", "shine", bevel=0.02, segments=1), ball((0, -d / 2 - 0.08, h - 0.05), (0.035, 0.012, 0.045), "#5b3a20", around=6, rings=4)]
    # the lid: half a barrel, tipped back
    lid = []

    def bow(u, v):
        a = math.pi * u
        return ((v - 0.5) * w, -d / 2 * math.cos(a), 0.36 * math.sin(a))
    for scale, flip in ((1.0, False), (0.93, True)):
        o = sheet("lid", lambda u, v: tuple(np.array(bow(u, v)) * scale), 8, 1, look(wood if not flip else "#6a3c20"))
        if (sum(p.normal.z for p in o.data.polygons) < 0) != flip:
            o.data.flip_normals()
        lid.append(dye(o))
    for v in (0.03, 0.5, 0.97):
        lid.append(rope([tuple(np.array(bow(u, v)) * 1.01) for u in np.linspace(0, 1, 9)], 0.045, gold, "shine", around=4, steps=1, wide=1.5))
    for s in (-1, 1):
        half = [(-d / 2 * math.cos(a), 0.36 * math.sin(a)) for a in np.linspace(0, math.pi, 9)]
        lid.append(place(slab(half[::-1], -0.02, 0.02, wood), (s * (w / 2 - 0.03), 0, 0), (0, 0, math.pi / 2)))
    lid.append(box((0, -d / 2, 0.02), (w + 0.04, 0.07, 0.09), gold, "shine", bevel=0.015, segments=1))
    for o in lid:
        dye(o)
        place(o, (0, -d / 2, 0))
        place(o, (0, d / 2, h), (-1.25, 0, 0))
    parts += lid
    parts.append(dye(blob("gold", (w * 0.45, d * 0.42, 0.20), (0, 0, h - 0.06), look("#ffcf4d", "shine"), around=12, rings=6), lambda p, n, c: mix(c, "#c98a1e", 0.6 * (math.sin(23 * p.x) * math.sin(27 * p.y) > 0.1))))
    for x, y, z, turn, tip in ((-0.38, -0.12, 0.70, 0.3, 0.5), (0.05, -0.18, 0.74, -0.2, 0.35), (0.38, -0.05, 0.72, 2.7, 0.4), (-0.10, 0.14, 0.86, 0.5, 0.9)):
        parts += little_fish((x, y, z), 0.42, "#7dc4e6", "#4a8fc0", (-0.5, tip, turn))
    for o in parts:
        dye(o)
        place(o, (0, 0, 0), (0, 0, -0.18))
    for x, y, r in ((-0.98, -0.30, 0.16), (-0.80, -0.62, 0.17), (1.0, -0.32, 0.17), (0.86, -0.60, 0.13), (-1.02, 0.12, 0.13)):
        parts.append(place(battle_props.lumpy(r, 9, 6, 5, 0.05), (x, y, r * 0.85)))
    parts.append(dye(blob("foot", (1.15, 0.85, 0.10), (0, 0, 0), look(SNOW), around=16, rings=4), snow_shade(0.0, 0.08)))
    return parts


# --- the ship ---

def ship(team):
    """Stuck in the snow, its bow (+x here) towards the middle; 4.4 m long and 2.1 m wide."""
    main, dark, light = TEAM[team]
    parts = []
    n = 12
    long = 2.2

    def section(t):
        """t = 0 stern .. 1 bow: x, half width, height of the rail."""
        x = -long + 2 * long * t
        wide = 1.02 * (0.80 + 0.20 * math.sin(math.pi * min(1.0, t * 1.4))) * (1 - max(0.0, (t - 0.45) / 0.55) ** 2.4) + 0.02
        return x, wide, 0.98 + 0.42 * (2 * t - 0.95) ** 2 + (0.18 if t < 0.05 else 0)
    rows = (0.0, 0.3, 0.55, 0.8, 1.0)

    def hull(u, v):
        x, wide, top = section(u)
        k = 0.62 + 0.38 * math.sin(math.pi / 2 * v) ** 0.8
        return x, wide * k, -0.15 + (top + 0.15) * v
    for s in (-1, 1):
        o = sheet("hull", lambda u, v: (lambda q: (q[0] + 0.25 * v * u ** 3, s * q[1], q[2]))(hull(u, v)), n, 6, look(WOOD))
        if sum(p.normal.y for p in o.data.polygons) * s < 0:
            o.data.flip_normals()
        dye(o, lambda p, m, c: mix(mix(c, WOOD_DARK, 0.7 if (p.z * 5.2) % 1 < 0.22 else 0.25 * (1 - p.z)), "#d9a066", 0.25 * max(0.0, p.z - 0.4)))
        parts.append(o)
        inner = sheet("inside", lambda u, v: (hull(u, v)[0] + 0.25 * v * u ** 3, s * hull(u, v)[1] * 0.93, 0.55 + (hull(u, 1)[2] - 0.55) * v), n, 1, look(WOOD_DARK))
        if sum(p.normal.y for p in inner.data.polygons) * s > 0:
            inner.data.flip_normals()
        parts.append(dye(inner))
        rail = [(section(t)[0] + 0.25 * t ** 3, s * section(t)[1] * 0.98, section(t)[2] + 0.03) for t in np.linspace(0, 1, 9)]
        parts.append(rope(rail, 0.075, main, around=4, steps=1))
        for t in (0.35, 0.62):
            x, wide, top = section(t)
            parts += [place(ring((0, 0, 0), 0.13, 0.035, dark, count=10, around=4, flat="y"), (x + 0.02, s * wide * 0.955, 0.62), (0, 0, 0)), ball((x + 0.02, s * wide * 0.945, 0.62), (0.12, 0.03, 0.12), "#22364e", "shine", 9, 5)]
        for t, q in ((0.15, 0.22), (0.5, 0.30), (0.8, 0.2)):
            x, wide, top = section(t)
            parts.append(dye(blob("snow", (q * 1.5, 0.13, 0.07), (x, s * wide * 0.97, top + 0.09), look(SNOW), around=9, rings=4)))
    x, wide, top = section(0.0)
    parts.append(dye(slab([(-wide * 0.62, -0.15), (wide * 0.62, -0.15), (wide, 0.7), (wide * 0.98, top), (-wide * 0.98, top), (-wide, 0.7)], -0.04, 0.04, WOOD), lambda p, m, c: mix(c, WOOD_DARK, 0.5 if (p.z * 5.2) % 1 < 0.3 else 0.1)))
    place(parts[-1], (x, 0, 0), (0, 0, math.pi / 2))
    parts.append(rope([(x, -wide, top + 0.03), (x, 0, top + 0.06), (x, wide, top + 0.03)], 0.075, main, around=5, steps=1))
    deck = [section(t) for t in np.linspace(0, 1, 9)]
    v = [(q[0] + 0.1 * (k / 8) ** 3, s * q[1] * 0.94, 0.60) for s in (-1, 1) for k, q in enumerate(deck)]
    parts.append(dye(mesh_of("deck", v, [(k, k + 1, 9 + k + 1, 9 + k) for k in range(8)], look(WOOD_LIGHT)), lambda p, m, c: mix(c, WOOD, 0.4 + 0.4 * math.sin(9 * p.x))))
    parts += [box((-1.35, 0, 0.82), (0.95, 1.05, 0.46), WOOD, bevel=0.03, segments=1, edge=WOOD_LIGHT), dye(blob("roof", (0.56, 0.60, 0.13), (-1.35, 0, 1.07), look(SNOW), around=12, rings=5), snow_shade(1.0, 1.15)),
              box((-0.865, 0, 0.78), (0.02, 0.34, 0.36), "#4a2c18", bevel=0)]
    parts.append(rope([(1.8, 0, 1.18), (2.5, 0, 1.50), (3.05, 0, 1.74)], [0.085, 0.07, 0.045], WOOD, around=7, steps=2))
    # mast, yard, crow's nest, sails
    parts.append(turned([(0.10, 0.5), (0.085, 2.4), (0.06, 3.55)], (0.05, 0, 0), WOOD, around=8))
    parts.append(turned([(0.10, 2.86), (0.20, 2.92), (0.24, 3.10), (0.20, 3.10), (0.17, 2.96)], (0.05, 0, 0), WOOD_LIGHT, around=10))
    parts.append(rope([(-0.90, 0.10, 2.32), (0.05, 0.10, 2.48), (1.0, 0.10, 2.64)], 0.05, WOOD_DARK, around=6, steps=1))

    def sail(corners, sag, cols=6, rows_=5):
        a, b, c, d = (np.array(q, float) for q in corners)
        for flip in (False, True):
            o = sheet("sail", lambda u, v: tuple((a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v + np.array((0, -sag * math.sin(math.pi * u) * math.sin(math.pi * min(v * 1.0 + 0.15, 1)), 0))), cols, rows_, look(main))
            if (sum(p.normal.y for p in o.data.polygons) < 0) == flip:
                o.data.flip_normals()
            parts.append(dye(o, lambda p, m, q: mix(mix(q, light, 0.55 * max(0.0, math.sin(3.4 * p.x + 2.2 * p.z))), dark, 0.45 * max(0.0, -math.sin(3.4 * p.x + 2.2 * p.z)))))
    sail(((-0.85, 0.02, 2.28), (-0.15, 0.02, 2.40), (-0.22, 0.02, 1.62), (-0.72, 0.02, 1.35)), 0.10)
    sail(((0.20, 0.02, 2.46), (0.28, 0.02, 2.46), (2.35, 0.02, 1.42), (0.35, 0.02, 1.12)), 0.20)
    for a, b in (((0.05, 0, 2.9), (2.95, 0, 1.72)), ((0.05, 0, 2.9), (-2.1, 0, 1.3))):
        parts.append(rope([a, b], 0.014, "#6b533c", around=3, steps=1))
    for x, y, q in ((-1.7, -1.05, 0.55), (-0.4, -1.12, 0.6), (0.9, -0.95, 0.5), (1.9, -0.45, 0.4), (-0.9, 1.1, 0.5), (0.7, 1.0, 0.5), (-2.3, 0.2, 0.5)):
        parts.append(dye(blob("snow", (q, q * 0.55, q * 0.42), (x, y, 0), look(SNOW), around=8, rings=4), snow_shade(0, 0.2)))
    side = 1 if team == "blue" else -1
    for o in parts:
        dye(o)
        if side < 0:  # the other ship is its mirror picture
            o.data.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
            o.data.flip_normals()
        place(o, up(side * SHIP["at"][0], SHIP["at"][1]), (0, 0, side * math.radians(SHIP["turn"])))
    return parts


def barrel(x, z, r):
    h = 1.05
    o = turned([(r * 0.80, 0.0), (r * 0.95, h * 0.25), (r, h * 0.5), (r * 0.95, h * 0.75), (r * 0.82, h), (r * 0.72, h), (r * 0.70, h - 0.08), (0.02, h - 0.04)], up(x, z), WOOD, around=14)
    dye(o, lambda p, n, c: mix(SNOW, SHADE, 0.2) if n.z > 0.6 and p.z > h - 0.12 and math.dist((p.x, -p.y), (x, z)) < r * 0.74 else mix(mix(c, WOOD_DARK, 0.5 * (1 - p.z / h)), WOOD_LIGHT, 0.45 * (math.sin(14 * math.atan2(-p.y - z, p.x - x)) > 0.2)))
    parts = [o]
    for t, q in ((0.16, 0.92), (0.38, 1.0), (0.64, 1.0), (0.86, 0.92)):
        parts.append(ring(up(x, z, h * t), r * q, 0.030, "#7d8da6", "shine", count=12, around=3))
    parts.append(dye(blob("foot", (r * 1.2, r * 0.5, 0.12), up(x, z + r * 0.8), look(SNOW), around=9, rings=4), snow_shade(0, 0.1)))
    return parts


def anchor(x, z, color, turn, lean=-0.35):
    parts = [ring((0, 0, 1.32), 0.13, 0.045, color, "shine", count=12, around=5, flat="y"), rope([(0, 0, 0.12), (0, 0, 1.2)], 0.065, color, "shine", around=6, steps=1),
             rope([(-0.32, 0, 1.02), (0.32, 0, 1.02)], 0.05, color, "shine", around=6, steps=1),
             rope([(-0.50, 0, 0.52), (-0.40, 0, 0.24), (0, 0, 0.08), (0.40, 0, 0.24), (0.50, 0, 0.52)], 0.07, color, "shine", around=6, steps=3)]
    for s in (-1, 1):
        parts.append(place(slab([(-0.15, -0.10), (0.15, -0.10), (0, 0.18)], -0.04, 0.04, color, "shine", bevel=0.01), (s * 0.50, 0, 0.55), (0, -s * 0.25, 0)))
    for o in parts:
        dye(o, lambda p, n, c: mix(mix(c, "#22304a", 0.35 * max(0.0, -n.z)), "#ffffff", 0.25 * max(0.0, n.z)))
        place(o, turn=(lean, 0, 0))
        place(o, up(x, z, 0.02), (0, 0, turn))
    return parts + [dye(blob("foot", (0.6, 0.34, 0.16), up(x, z + 0.05), look(SNOW), around=10, rings=5), snow_shade(0, 0.14))]


# --- ice cliffs round it ---

def rock(x, z, r, h, seed, n=9):
    """A block of ice with sharp faces and a thick hat of snow."""
    rnd = random.Random(seed)
    corners = [rnd.uniform(0.80, 1.12) for _ in range(n)]
    turn = rnd.uniform(0, 1)
    levels = [(1.06, -0.2), (1.0, h * 0.42), (0.88, h)]
    pts = []
    for q, z0 in levels:
        for i in range(n):
            a = TAU * (i + turn) / n
            k = corners[i] * (1 + rnd.uniform(-0.06, 0.06))
            pts.append(up(x + r * q * k * math.cos(a), z + r * q * k * math.sin(a), z0 * (1 + (rnd.uniform(-0.15, 0.15) if 0 < z0 < h else 0))))
    v, f, tones = [], [], []
    for j in range(2):
        for i in range(n):
            m = (i + 1) % n
            q = [pts[j * n + i], pts[j * n + m], pts[(j + 1) * n + m], pts[(j + 1) * n + i]]
            for tri in ((0, 1, 2), (0, 2, 3)) if (i + j) % 2 else ((0, 1, 3), (1, 2, 3)):
                f.append(tuple(range(len(v), len(v) + 3)))
                v += [q[k] for k in tri]
                tones.append(rnd.randrange(4))
    o = mesh_of("ice", v, f, look("#a9dcf0", "shine"))
    if sum(p.normal.x * (p.center.x - x) + p.normal.y * (p.center.y + z) for p in o.data.polygons) < 0:
        o.data.flip_normals()
    me = o.data
    me.materials.clear()
    for t in ("#a9dcf0", "#8fcfe9", "#c4eaf6", "#7dc1e2"):
        me.materials.append(look(t, "shine"))
    for p, t in zip(me.polygons, tones):
        p.material_index = t
        p.use_smooth = False
    parts = [dye(o, lambda p, m, c: mix(c, "#5a9fd0", 0.45 * (1 - smooth(0.0, h * 0.8, p.z))))]
    around = 14
    phase = rnd.uniform(0, 6)

    def rim(a):
        t = (a / TAU * n - turn) % n
        i = int(t)
        return corners[i] * (1 - (t - i)) + corners[(i + 1) % n] * (t - i)
    thick = 0.16 + 0.10 * r

    def point(u, k):
        a = TAU * u
        q, hh = ((0.0, thick), (0.45, thick * 0.95), (0.80, thick * 0.62), (0.98, 0.0), (0.97, None))[round(k * 4)]
        if hh is None:
            hh = -0.10 - 0.07 * h * (0.5 + 0.5 * math.sin(4 * a + phase)) - 0.10 * max(0.0, math.sin(7 * a + 2 * phase)) * h ** 0.5
        q *= rim(a) * r
        return up(x + q * math.cos(a), z + q * math.sin(a), h + hh + 0.05 * math.sin(2 * a + phase) * (q > 0))
    o = sheet("cap", point, around, 4, look("#ffffff"), closed=True)
    if sum(p.normal.z for p in o.data.polygons) < 0:
        o.data.flip_normals()
    parts.append(dye(o, lambda p, m, c: mix(c, SHADE, 0.08 + 0.75 * smooth(h + 0.05, h - 0.35, p.z) + 0.25 * max(0.0, 0.6 - m.z))))
    return parts


def cliffs():
    parts = []
    #        degrees from the back, radius, height, further out
    for i, (deg, r, h, out) in enumerate(((13.5, 0.75, 0.80, 0), (19.5, 0.95, 1.25, 0), (27, 1.25, 1.75, 0), (37, 1.6, 2.5, 0), (48, 2.0, 3.3, 0.1), (60, 2.3, 3.9, 0.5), (73, 2.0, 3.3, 0), (85, 1.65, 2.5, 0),
                                          (96, 1.35, 1.8, 0), (106.5, 1.15, 1.35, 0), (116, 1.05, 1.1, 0), (125.5, 1.0, 1.0, 0), (134, 0.62, 0.7, 0), (154, 0.95, 0.85, 0), (163, 0.72, 0.6, 0), (171, 0.60, 0.42, 0),
                                          (40, 2.6, 4.2, 3.0), (57, 3.2, 5.0, 3.6), (76, 2.6, 4.2, 3.2), (24, 1.6, 2.2, 2.2))):
        k = math.radians(deg)
        n = np.array((math.sin(k) / A, -math.cos(k) / B))
        n /= np.linalg.norm(n)
        at = np.array((A * math.sin(k), -B * math.cos(k))) + n * (r * 0.97 + 0.05 + out)
        for s in (-1, 1):
            parts += rock(s * at[0], at[1], r, h, 10 + i + (100 if s > 0 else 0))
    for x, z, r, h in ((0.0, 9.25, 0.95, 0.42), (-0.9, 9.35, 0.6, 0.25), (1.0, 9.4, 0.7, 0.3)):
        parts.append(heap(x, z, r, h, 5, 14, 5))
    return parts


def back_gate():
    """Three posts with ropes in the middle of the back."""
    parts = []
    tops = []
    for x in (-2.0, 0.0, 2.0):
        z = -B * math.sqrt(1 - (x / A) ** 2) - 0.35
        parts.append(dye(turned([(0.20, -0.1), (0.18, 1.2)], up(x, z), WOOD, around=9), lambda p, n, c: mix(mix(c, WOOD_DARK, 0.45 * (1 - p.z)), WOOD_LIGHT, 0.3 * (math.sin(9 * math.atan2(n.y, n.x)) > 0))))
        parts.append(dye(blob("cap", (0.24, 0.24, 0.14), up(x, z, 1.24), look(SNOW), around=9, rings=5), snow_shade(1.12, 1.3)))
        for k in range(2):
            parts.append(ring(up(x, z, 0.86 + 0.09 * k), 0.195, 0.045, (ROPE, "#b98f57")[k], count=7, around=3))
        tops.append(np.array(up(x, z, 0.92)))
    for a, b in zip(tops, tops[1:]):
        parts.append(rope([tuple(a * (1 - t) + b * t - (0, 0, 1.1 * t * (1 - t))) for t in np.linspace(0, 1, 8)], 0.05, ROPE, around=5, steps=1))
    return parts


# --- the hideout ---

def palm():
    """A palm with bushes round its foot: Trunk stays, Leaves (material bush) hides whoever stands there. 1.2 m round, 3.6 m high."""
    trunk = []
    line = [np.array((0.12 * t, 0.35 + 0.70 * t ** 2, 2.9 * t - 0.1)) for t in np.linspace(0, 1, 9)]
    for k, (a, b) in enumerate(zip(line, line[1:])):
        d = b - a
        q = 0.17 - 0.008 * k
        o = shapes.tube("ring", [tuple(a), tuple(b + d * 0.12)], [q * 0.86, q * 1.12], look(("#9b6b43", "#8a5c38")[k % 2]), around=8, steps=1)
        trunk.append(dye(o, lambda p, n, c: mix(c, "#5f3d24", 0.35 * max(0.0, n.x))))
    top = line[-1]
    for a in (0.5, 2.4, 4.4):
        trunk.append(ball(tuple(top + (0.13 * math.cos(a), 0.13 * math.sin(a), -0.06)), 0.10, "#6d4426", around=8, rings=6))
    made("Trunk", trunk)
    parts = []
    for k in range(8):
        a = TAU * k / 8 + 0.2
        long = 1.25 + 0.12 * math.sin(3 * k)
        d, s = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
        n = 6
        v, colors = [], []
        for i in range(n + 1):
            t = i / n
            mid = top + d * long * t + (0, 0, 0.42 * math.sin(math.pi * 0.75 * t) - 0.75 * t ** 2.2 + 0.05)
            w = 0.27 * math.sin(math.pi * (0.10 + 0.88 * t) ** 0.8) * (0.72 if i % 2 else 1.12)
            for q in (-1, 0, 1):
                v.append(tuple(mid + s * w * q + (0, 0, -0.32 * w * abs(q))))
        f = [(3 * i + q, 3 * i + q + 1, 3 * i + q + 4, 3 * i + q + 3) for i in range(n) for q in (0, 1)]
        for side in (0, 1):
            o = mesh_of("leaf", v, f, look("#3f9a55"))
            if (sum(p.normal.z for p in o.data.polygons) < 0) != bool(side):
                o.data.flip_normals()
            base = np.array(top)
            parts.append(dye(o, lambda p, m, c, d=d, base=base, long=long, side=side: mix(mix(c, "#2c7a49", 0.8 if side else 0.3 * (p.z < base[2])), "#f4fbff", 0.0 if side else 0.95 * smooth(0.62, 0.30, float(np.dot(np.array(p) - base, d)) / long))))
    parts.append(dye(blob("snow", (0.30, 0.30, 0.16), tuple(top + (0, 0, 0.12)), look("#ffffff"), around=10, rings=5)))
    # bushes at the foot, high enough for a penguin
    rnd = random.Random(9)
    for k in range(22):
        a = TAU * k / 22
        r0 = 0.28 if k % 2 else 0.62
        lean = 0.30 if k % 2 else 0.62
        foot = np.array((r0 * math.cos(a), r0 * math.sin(a), -0.02))
        d = np.array((math.cos(a) * lean, math.sin(a) * lean, 1.0))
        d /= np.linalg.norm(d)
        long = rnd.uniform(1.15, 1.45) if k % 2 else rnd.uniform(0.85, 1.05)
        s = np.cross(d, (math.cos(a), math.sin(a), 0.0))
        s /= np.linalg.norm(s)
        out = np.cross(s, d)
        v = []
        for t, w in ((0.0, 0.07), (0.35, 0.15), (0.7, 0.12), (1.0, 0.01)):
            mid = foot + d * long * t - np.array((0, 0, 1.0)) * 0.22 * t * t + np.array((math.cos(a), math.sin(a), 0)) * 0.22 * t * t
            v += [tuple(mid - s * w), tuple(mid + out * w * 0.35), tuple(mid + s * w), tuple(mid - out * w * 0.35)]
        f = [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(3) for j in range(4)]
        o = mesh_of("blade", v, shapes._outwards(v, [list(q) for q in f]), look("#4fa765"))
        parts.append(dye(o, lambda p, m, c, long=long: mix(mix("#2f7d50", c, p.z / 0.6), "#effaff", smooth(0.45, 0.95, p.z / long) + 0.4 * max(0.0, m.z))))
    for x, y, q in ((0.35, -0.25, 0.42), (-0.40, -0.10, 0.45), (0.0, 0.45, 0.40)):
        parts.append(dye(blob("foot", (q * 1.2, q, q * 0.28), (x, y, 0), look(SNOW), around=9, rings=4), snow_shade(0, 0.12)))
    battle_props.own(made("Leaves", parts), "bush")


def arena_2():
    arena.SPOTS[:] = [(*SHIP["at"], 2.0, 0.42)] + [(*q[:3], 0.32) for q in DRIFTS + BARRELS + PILES] + [(*CRATE["at"], 0.85, 0.32), (0.0, 0.0, 1.2, 0.25)]
    lines = river()
    parts = arena.ground(both(PUDDLES), [(-6.35, 3.45, 0.26), (6.35, 3.45, 0.26)], lines,
                         [(-8.2, -0.9, -6.6, 1.6, -4.9, 0.4), (-8.4, 1.4, -7.0, 3.4, -4.4, 3.4), (-8.6, -2.6, -6.6, -2.7, -4.9, -0.6)])
    arena.trim(made("Ground", parts + bank(lines[0], 1) + bank(lines[1], -1)))
    water(lines)
    parts = chest() + cliffs() + back_gate()
    for side, team in ((-1, "blue"), (1, "orange")):
        k = -side
        parts += ship(team) + bridge(side) + arena.gate(side)
        f = [tuple((k * x, z) for x, z in q) for q in FENCES]
        parts += arena.fence(*f[0], team) + arena.fence(*f[1], team, first=False) + arena.fence(*f[2], team)
        parts += arena.crate(k * CRATE["at"][0], CRATE["at"][1], CRATE["size"], k * CRATE["turn"])
        for x, z, r in BARRELS:
            parts += barrel(k * x, z, r)
        parts += anchor(k * -12.55, 0.75, "#5a7396" if team == "blue" else "#e2733a", -k * 0.5)
        parts += anchor(k * -5.0, -7.75, "#8593a8", k * 0.3)

    for i, (x, z, r, h) in enumerate(both(DRIFTS)):
        parts.append(heap(x, z, r, h, i))
    for p in both(PILES):
        parts += arena.pile(*p)
    parts += arena.stones([(-3.4, -8.0, 0.2), (3.6, -7.95, 0.18), (-12.3, 1.75, 0.2), (12.3, 1.75, 0.2)])
    arena.trim(made("Walls", parts))


def file_2():
    walls = [{"at": [k * SHIP["at"][0], SHIP["at"][1]], "size": list(SHIP["size"]), "turn": k * SHIP["turn"], "high": SHIP["high"], "kind": "ship", "team": team} for k, team in ((1, "blue"), (-1, "orange"))]
    walls += arena.fences_file(FENCES)
    walls += [{"at": [k * CRATE["at"][0], CRATE["at"][1]], "size": [CRATE["size"]] * 2, "turn": k * CRATE["turn"], "high": CRATE["size"], "kind": "crate"} for k in (1, -1)]
    walls += [{"at": [x, z], "round": r, "high": h, "kind": "drift"} for x, z, r, h in both(DRIFTS)]
    walls += [{"at": [x, z], "round": r, "high": 1.05, "kind": "barrel"} for x, z, r in both(BARRELS)]
    walls += [{"at": [x, z], "round": r, "high": 0.8, "kind": "pile"} for x, z, r, _n in both(PILES)]
    walls += [{"at": [0, 0], "round": 0.8, "high": 0.9, "kind": "chest"}]
    looks = {what: [[x, z, 0 if what == "palm" else 70, round(r / 1.2, 3), 0.0] for x, z, r in both(some)] for what, some in (("palm", PALMS), ("bush", TWIGS))}
    for k, team in ((1, "blue"), (-1, "orange")):  # on the masts
        a = k * math.radians(SHIP["turn"])
        looks["flag_" + team] = [[round(k * SHIP["at"][0] + k * 0.05 * math.cos(a), 3), round(SHIP["at"][1] - 0.05 * math.sin(a) * k, 3), 0.0, 0.8, 3.2]]
    arena.write(2, walls, both(PALMS + TWIGS), both(PUDDLES), SPAWNS, looks, CHEST, water_file())


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for piece in (palm, arena_2):
        if not names or piece.__name__ in names:
            shapes.reset()
            piece()
            shapes.export("battle/" + piece.__name__)
            if piece is arena_2:
                file_2()
