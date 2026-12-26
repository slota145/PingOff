"""The snowball battle (docs/references/battle_arena.jpg): assets/models/battle/. arena_1.glb is everything that never moves (nodes Ground, Walls,
Water), arena_1.json what the game must know about it: see write(). What moves is in battle_props.py.
Places here are written like in the game: (x, z), x right, z towards the camera; turns are degrees round the vertical axis (rotation_degrees.y).
Both teams have the same arena: everything in the lists of the left half is mirrored.
tools/blender/build.sh arena.py; the other arenas are made of the same pieces: arena_2.py, arena_3.py."""
import json
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from furniture_kit import (ball, blob, box, dye, finish, look, made, mesh_of, mix, place, ring, rope, sheet, slab, stick, turned)  # noqa: E402
from shapes import export, material, reset  # noqa: E402

TAU = 2 * math.pi
SNOW, SHADE, DEEP = "#f7fbff", "#bfd7ee", "#93bbdf"
FLOOR = "#e6f0fa"
ICE, ICE_DARK, ICE_LIGHT = "#abdff2", "#78bde2", "#e2f7fd"
WOOD, WOOD_DARK, WOOD_LIGHT, ROPE = "#a8703f", "#7d4e2b", "#cd9a5f", "#cda66d"
TEAM = {"blue": ("#2f7fd0", "#1f5fa8", "#5aa5ea"), "orange": ("#f0782a", "#c4561a", "#ff9d52")}

# --- the plan ---

A, B = 13.0, 8.5                                   # the walkable oval
HOLE = 1.95                                        # with its rim
FORT = {"at": (-11.0, -4.5), "size": 4.0, "turn": 46.0, "high": 2.7}
FENCES = [((-6.42, -1.85), (-6.80, -0.70)), ((-6.80, -0.70), (-6.64, 0.40)), ((-10.35, 2.85), (-8.5, 2.2))]
CRATE = {"at": (-7.35, -5.9), "size": 1.4, "turn": 14.0}
DRIFTS = [(-3.75, -3.85, 1.15, 1.2), (-3.6, 4.3, 1.25, 1.1)]     # x, z, radius, height
PILES = [(-11.9, -0.75, 0.75, 4), (-4.95, 5.25, 0.5, 3)]         # x, z, radius, balls along the edge
BUSHES = [(-3.4, -6.7, 1.15), (-10.3, 4.35, 1.25), (0.0, 5.9, 1.2)]
PUDDLES = [(0.0, -5.5, 1.35), (-4.9, 0.75, 0.85), (-7.0, 5.05, 1.2)]
SMALL = [(1.75, -4.6, 0.33), (-8.55, 5.9, 0.35), (8.55, 5.9, 0.35), (-3.7, 0.0, 0.26), (3.7, 0.0, 0.26)]
PATHS = [(-7.4, -1.9, -4.9, -2.0, -2.7, -1.7), (-8.0, 1.0, -6.0, 2.4, -3.0, 2.0), (-6.2, 4.0, -5.9, 3.0, -5.9, 2.4)]  # foot prints: bent lines of three points
ICY = (DEEP, "#74bcd6", "#9adbe6", "#b4e8ee", "#ffffff")          # a puddle from its shore to the middle, streaks
STONES = [(-2.18, 0.72, 0.21), (-1.85, 1.42, 0.10), (1.72, -1.72, 0.22), (1.95, 1.15, 0.34), (2.45, 0.62, 0.12), (1.20, 1.95, 0.20),
          (-12.35, 1.7, 0.24), (-12.0, 2.15, 0.14), (12.35, 1.7, 0.24), (12.0, 2.15, 0.14), (-1.4, -8.05, 0.22), (1.9, -7.95, 0.18)]
SPAWNS = [(-8.5, -2.1), (-7.7, -3.5), (-9.7, -0.7)]
# where the snow is a little blue: x, z, radius, how much (both halves). The other arenas put their own here.
SPOTS = [(*FORT["at"], 2.35, 0.40)] + [(*q[:3], 0.32) for q in DRIFTS + PILES] + [(*CRATE["at"], 0.9, 0.32)]
GATE = (-8.9, -6.3)                                # the hole in the front wall, x from .. to


def both(items):
    """The left half and its mirror; what stands in the middle only once."""
    return [tuple(p) for p in items] + [(-p[0], *p[1:]) for p in items if p[0] != 0]


def up(x, z, h=0.0):
    return (x, -z, h)


def noise(x, z):
    return 0.5 * math.sin(0.83 * x + 1.7) * math.cos(0.71 * z + 0.4) + 0.3 * math.sin(1.9 * x - 1.3 * z + 2.0) + 0.2 * math.sin(2.7 * z + 1.1 * x)


def smooth(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


# --- the wall: a line round the oval, measured in metres ---

LINE = [(A * math.sin(k * TAU / 2000), -B * math.cos(k * TAU / 2000)) for k in range(2000)]  # from the back over the right side
AT = np.concatenate([[0.0], np.cumsum([math.dist(LINE[k], LINE[(k + 1) % 2000]) for k in range(2000)])])


def edge(s, out=0.0, h=0.0):
    """The point s metres along the oval, pushed outside."""
    k = float(np.interp(s % AT[-1], AT, np.arange(2001))) * TAU / 2000
    x, z = A * math.sin(k), -B * math.cos(k)
    n = np.array((x / A ** 2, z / B ** 2))
    n /= np.linalg.norm(n)
    return up(x + n[0] * out, z + n[1] * out, h)


def along(x):
    """Where the front half of the line has this x."""
    return float(np.interp(math.pi - math.asin(x / A), np.arange(2001) * TAU / 2000, AT))


def outside(x, z):
    """Metres from the oval, about: < 0 inside."""
    r = math.hypot(x / A, z / B)
    return (r - 1) * math.hypot(x, z) / max(r, 1e-6) if r > 0.01 else -B


def tall(s):
    """The front is low: the penguins behind it must be seen."""
    return 1.62 - 0.40 * smooth(-1.0, 6.5, -edge(s)[1])


def block(s0, s1, z0, z1, inner, outer, rnd):
    """An ice block; the bevel is light like the edges of real ice."""
    v = [edge(s, o, h) for h in (z0, z1) for s, o in ((s0, inner), (s0, outer), (s1, outer), (s1, inner))]
    f = shapes._outwards(v, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
    o = finish(mesh_of("block", v, f, look(ICE, "shine")), 0.075, 1, ICE_LIGHT, 20)
    much = rnd.uniform(-0.12, 0.30)
    return dye(o, lambda p, n, c: mix(mix(c, ICE_DARK, 0.15 + much + 0.55 * (z1 - p.z) / (z1 - z0) * (1 - max(0.0, n.z))), "#ffffff", 0.10 + 0.3 * max(0.0, n.z)))


def snow_shade(low, high, more=0.0):
    """Snow: white above, blue below and on the sides away from the light."""
    return lambda p, n, c: mix(c, SHADE, more + 0.75 * (1 - smooth(low, high, p.z)) + 0.34 * max(0.0, 0.75 - n.z) + 0.22 * max(0.0, n.x))


def cap(s0, s1, top, inner, outer, rnd):
    """The snow on a block, hanging over its edges in soft tongues."""
    cols = 8
    phase, drops = rnd.uniform(0, TAU), rnd.uniform(1.6, 2.6)
    across = [(inner - 0.035, -0.13), (inner - 0.07, -0.02), (inner + 0.09, 0.11), ((inner + outer) / 2, 0.17), (outer - 0.09, 0.11), (outer + 0.07, -0.02), (outer + 0.035, -0.13)]

    def point(u, v):
        i, k = round(u * cols), round(v * 6)
        out, h = across[k]
        end = i in (0, cols)
        t = (min(max(i, 1), cols - 1) - 1) / (cols - 2)
        s = s0 - 0.03 + (s1 - s0 + 0.06) * t + (0.05 if i == 1 else -0.05 if i == cols - 1 else 0.0)
        if k in (0, 6):
            h -= 0.13 * max(-0.3, math.sin(phase + k + TAU * drops * t))
        if end:
            h = min(h, -0.10)
            out = min(max(out, inner - 0.03), outer + 0.03)
        return edge(s, out, top + h + 0.025 * math.sin(phase + 5 * t) * (0 < k < 6))
    o = sheet("cap", point, cols, 6, look(SNOW))
    if sum(p.normal.z for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return dye(o, snow_shade(top - 0.40, top + 0.10))


def in_fort(s):
    x, y, _ = edge(s, 0.4)
    return math.dist((abs(x), -y), (-FORT["at"][0], FORT["at"][1])) < FORT["size"] * 0.5


def wall(biscuit=None):
    """biscuit(a, b, height) -> parts: something else for the blocks beside the gates in the front."""
    rnd = random.Random(4)
    parts = []
    low, high = along(-GATE[1]), along(-GATE[0])       # the right gate (the line comes to it first)
    left0, left1 = along(GATE[1]), along(GATE[0])
    for s0, s1 in ((0.0, high), (low, left0), (left1, AT[-1])):
        s0, s1 = min(s0, s1), max(s0, s1)
        n = max(1, round((s1 - s0) / 2.35))
        cuts = [s0 + (s1 - s0) * k / n + (rnd.uniform(-0.18, 0.18) if 0 < k < n else 0) for k in range(n + 1)]
        for a, b in zip(cuts, cuts[1:]):
            if in_fort((a + b) / 2) and in_fort(a) and in_fort(b):
                continue
            h = tall((a + b) / 2)
            if biscuit and s0 == low and (a == s0 or b == s1):
                parts += biscuit(a, b, h)
                continue
            parts.append(block(a + 0.02, b - 0.02, h * 0.42, h, 0.10, 1.10, rnd))
            parts.append(cap(a + 0.03, b - 0.03, h, 0.10, 1.10, rnd))
        n = max(1, round((s1 - s0) / 1.75))
        for k in range(n):
            a, b = s0 + (s1 - s0) * k / n, s0 + (s1 - s0) * (k + 1) / n
            if biscuit and s0 == low and (k in (0, n - 1)):
                continue
            if not (in_fort(a) and in_fort(b)):
                parts.append(block(a + 0.02, b - 0.02, -0.12, tall((a + b) / 2) * 0.42 - 0.01, 0.04, 1.16, rnd))
    return parts


# --- the ground ---

def height(x, z):
    out = outside(x, z)
    h = -0.03 + 0.03 * noise(x * 0.9, z * 0.9)
    if out > 0:
        front = 1 - 0.75 * smooth(4, 12, z)
        h += (0.20 * smooth(0.6, 1.3, out) * (1 - smooth(1.5, 3.2, out)) * (1 + noise(x, z)) + 0.9 * smooth(3, 14, out) * front * (0.5 + 0.8 * noise(x * 0.33, z * 0.33)))
    return h


def shade_at(x, z):
    """How blue the snow is: soft hollows and the shadow where things stand."""
    out = outside(x, z)
    s = 0.12 + 0.22 * noise(x * 0.75 + 3, z * 0.95)
    s += 0.50 * smooth(-1.1, 0.1, out) * (1 - smooth(1.2, 3.4, out))
    for px, pz, r, much in SPOTS:
        s += much * (1 - smooth(r * 0.8, r * 1.55, math.dist((-abs(x), z), (px, pz))))
    return s


def ground(puddles, small, shores=(), paths=PATHS, colors=ICY, hollow=True):
    """The snow; shores = closed lines, inside the first and outside the others is water. The hole in the middle only without them."""
    def lines(half, step):
        n = math.ceil(half / step)
        q = [half * k / n for k in range(n + 1)]
        while q[-1] < 75:
            q.append(q[-1] + (q[-1] - q[-2]) * 1.5)
        return [-k for k in reversed(q[1:])] + q
    xs, zs = lines(15.2, 1.1 if shores else 0.90), lines(11.0, 1.0 if shores else 0.85)
    if shores:
        o = cut_snow([(x, z) for z in zs for x in xs], shores)
        return [o] + [q for x, z, r in puddles for q in puddle(x, z, r, colors=colors)] + [q for x, z, r in small for q in puddle(x, z, r, 12, colors)] + steps(paths)
    v = [up(x, z, height(x, z)) for z in zs for x in xs]
    f, w = [], len(xs)
    for j in range(len(zs) - 1):
        for i in range(w - 1):
            if min(math.hypot(x, z) for x in xs[i:i + 2] for z in zs[j:j + 2]) > 1.60 or not hollow:
                f.append((j * w + i, (j + 1) * w + i, (j + 1) * w + i + 1, j * w + i + 1))
    o = mesh_of("snow", v, f, look(FLOOR))
    parts = [dye(o, lambda p, n, c: mix(c, SHADE, shade_at(p.x, -p.y)))]
    for x, z, r in puddles:
        parts += puddle(x, z, r, colors=colors)
    for x, z, r in small:
        parts += puddle(x, z, r, 12, colors)
    return parts + steps(paths)


def cut_snow(points, shores):
    """The snow with holes for water: its triangles follow the shores."""
    lines = [np.array(q) for q in shores]
    far = [q for q in points if min(float(np.min(np.hypot(*(line - q).T))) for line in lines) > 0.40]
    v = [Vector(q) for q in far]
    edges = []
    for line in lines:
        n = len(v)
        v += [Vector(q) for q in line]
        edges += [(n + k, n + (k + 1) % len(line)) for k in range(len(line))]
    v2, _e, faces, *_rest = delaunay_2d_cdt(v, edges, [], 0, 1e-5)
    f = []
    for q in faces:
        m = sum((v2[k] for k in q), Vector((0, 0))) / len(q)
        if not wet(m.x, m.y, shores):
            f.append(tuple(q))
    o = mesh_of("snow", [up(q.x, q.y, height(q.x, q.y)) for q in v2], f, look(FLOOR))
    if sum(p.normal.z for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return dye(o, lambda p, n, c: mix(c, SHADE, shade_at(p.x, -p.y)))


def inside(x, z, line):
    odd = False
    for (ax, az), (bx, bz) in zip(line, line[1:] + line[:1]):
        if (az > z) != (bz > z) and x < (bx - ax) * (z - az) / (bz - az) + ax:
            odd = not odd
    return odd


def wet(x, z, shores):
    return inside(x, z, shores[0]) and not any(inside(x, z, q) for q in shores[1:])


def puddle(x, z, r, around=22, colors=ICY):
    """Ice lying in a soft hollow; the walkable snow is at 0, so it is only painted deep."""
    k = random.Random(round(x * 10) ** 2 + round(z * 10))
    p1, p2 = k.uniform(0, TAU), k.uniform(0, TAU)

    def form(a, q):
        m = q * (1 + 0.10 * math.sin(2 * a + p1) + 0.09 * math.sin(3 * a + p2) + 0.05 * math.sin(5 * a + p1))
        return x + r * 1.06 * m * math.cos(a), z + r * 0.92 * m * math.sin(a)
    out = []
    for name, rows, kind in (("rim", ((1.20, 0.010, SNOW), (1.05, 0.040, "#ffffff"), (0.96, 0.018, colors[0])), "soft"),
                             ("ice", ((0.98, 0.022, colors[1]), (0.78, 0.022, colors[2]), (0.0, 0.022, colors[3])), "shine")):
        v, c = [], []
        for q, h, colour in rows:
            for i in range(around):
                px, pz = form(TAU * i / around, q)
                v.append(up(px, pz, h if q < 1.1 else height(px, pz) + 0.002))
                now = mix(FLOOR, SHADE, shade_at(px, pz)) if q > 1.1 else mix(colour, colour, 0)
                if name == "ice" and 0.5 < q < 0.9 and math.sin(3.2 * (px - x) / r + 2.0 * (pz - z) / r + p1) > 0.8:
                    now = mix(now, colors[4], 0.55)
                c.append(now)
        f = [(j * around + i, (j + 1) * around + i, (j + 1) * around + (i + 1) % around, j * around + (i + 1) % around) for j in range(len(rows) - 1) for i in range(around)]
        o = mesh_of(name, v, f, look(SNOW, kind))
        if sum(p.normal.z for p in o.data.polygons) < 0:
            o.data.flip_normals()
        points = np.array(v)
        out.append(dye(o, lambda p, n, _c, points=points, c=c: c[int(np.argmin(((points - p) ** 2).sum(1)))]))
    return out


def steps(paths):
    """Little foot prints between the bases and the hole."""
    out = []
    for path in both(paths):
        side = 1 if path[0] < 0 else -1
        pts = [np.array((side * abs(path[k]), path[k + 1])) for k in (0, 2, 4)]
        n = max(3, int(math.dist(pts[0], pts[2]) / 0.42))
        for i in range(n):
            t = i / (n - 1)
            p = pts[0] * (1 - t) ** 2 + pts[1] * 2 * t * (1 - t) + pts[2] * t * t
            d = (pts[1] - pts[0]) * (1 - t) + (pts[2] - pts[1]) * t
            d /= np.linalg.norm(d)
            m = np.array((-d[1], d[0]))
            p = p + m * 0.13 * (-1) ** i
            v = [up(*(p + d * 0.13 * math.cos(q) + m * 0.085 * math.sin(q)), 0.014) for q in np.arange(7) * TAU / 7]
            o = mesh_of("step", v, [tuple(range(7))], look("#c9dcf1"))
            if o.data.polygons[0].normal.z < 0:
                o.data.flip_normals()
            out.append(dye(o))
    return out


def heap(x, z, r, high, seed, around=20, rows=7):
    """A drift: several soft tops, wavy foot."""
    rnd = random.Random(seed)
    q = [rnd.uniform(0, TAU) for _ in range(3)]
    tops = [(0.12, -0.12, 1.0, 0.72), (0.46 * math.cos(q[0]), 0.46 * math.sin(q[0]), 0.74, 0.56), (0.52 * math.cos(q[0] + 2.2), 0.52 * math.sin(q[0] + 2.2), 0.52, 0.52)]

    def point(u, v):
        a = TAU * u
        t = 1 - v
        m = 1.08 * (t + 0.05 * t * math.sin(3 * a + q[1]) + 0.03 * t * math.sin(5 * a + q[2]) + 0.22 * t ** 6)
        px, pz = m * math.cos(a), m * 0.94 * math.sin(a)
        h = sum((k * max(0.0, 1 - ((px - ox) ** 2 + (pz - oz) ** 2) / wide ** 2) ** 1.1) ** 5 for ox, oz, k, wide in tops) ** 0.2
        return up(x + px * r, z + pz * r, high * max(h, 0.20 * (1 - t ** 2)) - 0.04 * t ** 6)
    o = sheet("heap", point, around, rows, look(SNOW), closed=True)
    if sum(p.normal.z for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return dye(o, lambda p, n, c: mix(mix(FLOOR, SHADE, 0.35), c, smooth(0.0, 0.10, p.z)) if p.z < 0.10 else snow_shade(-0.25, high * 0.6)(p, n, c))


def hole():
    """The rim round the water: ice inside, a thick collar of snow, one side piled up higher."""
    around = 36

    def wave(a):
        return 1 + 0.045 * math.sin(3 * a + 0.6) + 0.035 * math.sin(5 * a + 1.9)
    # radius, height, colour, kind
    ice = [(1.36, -0.60, ICE_DARK), (1.40, -0.30, "#7cc3e0"), (1.47, 0.02, "#c9ecf8")]
    snow = [(1.47, 0.02, DEEP), (1.50, 0.12, SHADE), (1.62, 0.21, SNOW), (1.82, 0.21, SNOW), (2.05, 0.12, SNOW), (2.45, 0.025, SNOW), (2.80, -0.03, SNOW)]
    out = []
    for rows, kind in ((ice, "shine"), (snow, "soft")):
        n = len(rows)

        def point(u, v):
            r, h, _ = rows[round(v * (n - 1))]
            a = TAU * u
            pile = math.exp(-((math.sin((a - 2.35) / 2)) * 3.2) ** 2) + 0.35 * math.exp(-((math.sin((a - 5.6) / 2)) * 3.6) ** 2)
            top = 0.42 * pile if 0.15 < h else 0.18 * pile if r == 2.05 else 0.0
            return (r * wave(a) * 1.02 * math.cos(a), r * wave(a) * 0.98 * math.sin(a), h + top)
        o = sheet("rim", point, around, n - 1, look(SNOW, kind), closed=True)
        # it must look inside and up
        if sum(p.normal.z for p in o.data.polygons) < 0:
            o.data.flip_normals()
        radii = [r for r, _h, _c in rows]

        def shade(p, m, c, rows=rows, radii=radii):
            a = math.atan2(p.y / 0.98, p.x / 1.02)
            r = math.hypot(p.x / 1.02, p.y / 0.98) / wave(a)
            row = rows[int(np.argmin([abs(r - q) for q in radii]))]
            if r > 2.2:
                return mix(FLOOR, SHADE, shade_at(p.x, -p.y) + (0.18 if r < 2.6 else 0))
            return mix(row[2], SHADE, 0.35 * max(0.0, 0.8 - m.z))
        out.append(dye(o, shade))
    return out


def water():
    rows = [(1.45, "#1f8fa8"), (1.15, "#2ba7b8"), (0.75, "#45c3c9"), (0.35, "#5fd3d2")]
    around = 28
    v = [(0, 0, 0)] + [(r * math.cos(a), r * math.sin(a), 0) for r, _c in reversed(rows) for a in np.arange(around) * TAU / around]
    f = [(0, 1 + i, 1 + (i + 1) % around) for i in range(around)]
    f += [(1 + j * around + i, 1 + (j + 1) * around + i, 1 + (j + 1) * around + (i + 1) % around, 1 + j * around + (i + 1) % around) for j in range(3) for i in range(around)]
    o = mesh_of("water", v, f, look(rows[0][1], "shine"))
    dye(o, lambda p, n, c: mix(mix(rows[3][1], rows[0][1], (math.hypot(p.x, p.y) - 0.3) / 1.1), "#e6fbfb", 0.5 if 0.7 < math.hypot(p.x, p.y) < 0.8 and math.sin(3 * math.atan2(p.y, p.x)) > 0.5 else 0.0))
    w = made("Water", [o])
    w.location.z = -0.27
    return w


def stones(spots=STONES):
    out = []
    rnd = random.Random(8)
    for x, z, r in spots:
        v = blob("s", (r * 1.15, r * 0.95, r * 0.72), (0, 0, 0), look("#8f9db0"), around=7, rings=5)
        for p in v.data.vertices:
            p.co *= rnd.uniform(0.9, 1.1)
        finish(v, 0, 1, sharp=20)
        for p in v.data.polygons:
            p.use_smooth = False
        dye(v, lambda p, n, c: mix(mix(c, "#6d7c94", 0.7 * max(0.0, 0.4 - n.z)), "#eef5fc", 0.95 if n.z > 0.72 else 0.25 * max(0.0, n.z)))
        out.append(place(v, up(x, z, r * 0.36), (0, 0, rnd.uniform(0, 6))))
    return out


# --- what stands on it ---

def fort(team, skin=None):
    """A snow castle; the door is a niche. Modelled looking to -Y, the team is on its flags and banners."""
    half, high = FORT["size"] / 2, FORT["high"]
    n = 40

    def ring_at(a, h, size):
        c, s = math.cos(a), math.sin(a)
        k = (abs(c) ** 7 + abs(s) ** 7) ** (-1 / 7)
        lump = 0.03 * math.sin(3 * a + 2 * h) + 0.025 * math.sin(7 * a - 3 * h)
        return (size * k * c * (1 + lump * 0.5), size * k * s * (1 + lump * 0.5), h)
    rows = [(half * 1.06, -0.1), (half * 1.0, 0.25), (half * 0.93, 1.3), (half * 0.90, high - 0.35), (half * 0.955, high - 0.22), (half * 0.955, high),
            (half * 0.63, high), (half * 0.62, high - 0.32), (0.02, high - 0.26)]
    o = sheet("fort", lambda u, v: ring_at(TAU * u, rows[round(v * 8)][1], rows[round(v * 8)][0]), n, 8, look(SNOW), closed=True, caps=True)
    arch = [(-0.78, -0.2), (0.78, -0.2), (0.78, 1.15)] + [(0.78 * math.cos(a), 1.15 + 0.72 * math.sin(a)) for a in np.linspace(0, math.pi, 10)[1:-1]] + [(-0.78, 1.15)]
    cut = slab(arch, -half - 1, -half + 1.25, DEEP)
    m = o.modifiers.new("door", "BOOLEAN")
    m.object, m.operation, m.solver = cut, "DIFFERENCE", "EXACT"
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="door")
    bpy.data.objects.remove(cut)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(38)
    base = snow_shade(-0.1, 1.5)

    def shade(p, q, c):
        inside = abs(p.x) < 0.80 and p.z < 1.9 and p.y > -half * 0.90 and p.y < -half + 1.4
        if inside:
            return mix("#93b6dd", "#46699f", (p.y + half * 0.9) / 0.9)
        if p.z > high - 0.32 and math.hypot(p.x, p.y) < half * 0.98 and abs(p.x) < half * 0.72 and abs(p.y) < half * 0.72:
            return mix(SNOW, SHADE, 0.55)
        return base(p, q, mix(c, SHADE, 0.25))
    if skin:  # of gingerbread: arena_3.py
        parts = skin(o, shade, half, high, team)
        return in_place(parts + banners(team, half), team)
    parts = [dye(o, shade)]
    # a soft roll of snow round the door
    line = [(-0.86, -half * 1.02, 0.0), (-0.86, -half * 0.965, 1.1)] + [(0.86 * math.cos(a), -half * 0.945, 1.15 + 0.80 * math.sin(a)) for a in np.linspace(math.pi, 0, 7)[1:-1]] + [(0.86, -half * 0.965, 1.1), (0.86, -half * 1.02, 0.0)]
    parts.append(dye(rope(line, 0.105, SNOW, around=6, steps=2), snow_shade(0.0, 1.9, 0.02)))
    # battlements: four on every side with the corners, the corners higher
    r = half * 0.79
    for i in range(12):
        side, k = divmod(i, 3)
        x, y = ((-r + 2 * r * k / 3, -r), (r, -r + 2 * r * k / 3), (r - 2 * r * k / 3, r), (-r, r - 2 * r * k / 3))[side]
        corner = k == 0
        h = 0.74 if corner else 0.50
        b = box((x, y, high + h / 2 - 0.08), (0.84, 0.84, h) if corner else (0.70, 0.62, h) if side % 2 == 0 else (0.62, 0.70, h), SNOW, bevel=0.08, segments=1)
        for p in b.data.vertices:
            if p.co.z > high + 0.2:
                p.co.x, p.co.y = x + (p.co.x - x) * 0.92, y + (p.co.y - y) * 0.92
        parts.append(dye(b, snow_shade(high - 0.3, high + 0.45, 0.02)))
    # snow at the foot
    for x, y, r in ((-1.45, -half * 1.02, 0.55), (1.5, -half * 1.03, 0.5)):
        parts.append(dye(blob("foot", (r, r * 0.75, r * 0.5), (x, y, 0), look(SNOW), around=10, rings=6), snow_shade(0.0, 0.35)))
    return in_place(parts + banners(team, half), team)


def banners(team, half):
    """On a string, on the front and on the side that the camera sees."""
    parts = []
    main, dark, light = TEAM[team]
    see = -1 if team == "blue" else 1
    for turn, xs in ((0.0, (-1.30, 1.30)), (see * math.pi / 2, (-1.05, 0.0, 1.05))):
        spin = Matrix.Rotation(turn, 4, "Z")
        y = -half * 0.93
        more = []
        for x in xs:
            t = [(x - 0.21, 1.98), (x - 0.21, 1.28), (x, 1.46), (x + 0.21, 1.28), (x + 0.21, 1.98)]
            b = slab(t, y - 0.07, y - 0.03, main)
            more.append(dye(b, lambda p, q, c: mix(c, dark, 0.7 * smooth(1.98, 1.35, p.z) if q.y < -0.5 else 0.8)))
        w = max(abs(x) for x in xs) + 0.35
        more.append(rope([(-w, y - 0.04, 2.12), (-w * 0.5, y - 0.07, 1.98), (0, y - 0.07, 2.02), (w * 0.5, y - 0.07, 1.98), (w, y - 0.04, 2.12)], 0.022, WOOD_DARK, around=4, steps=2))
        for b in more:
            b.data.transform(spin)
        parts += more
    return parts


def in_place(parts, team):
    """From the middle of the arena, looking to -Y, to the place of the fort."""
    side = -1 if team == "blue" else 1
    for o in parts:
        dye(o)
        place(o, up(-side * FORT["at"][0], FORT["at"][1]), (0, 0, -side * math.radians(FORT["turn"])))
    return parts


def fort_spot(team, x, y):
    """Where a point of the fort (modelled looking to -Y) is in the arena: (x, z)."""
    side = -1 if team == "blue" else 1
    a = -side * math.radians(FORT["turn"])
    return side * -FORT["at"][0] + x * math.cos(a) - y * math.sin(a), FORT["at"][1] - (x * math.sin(a) + y * math.cos(a))


def fence(p, q, team, first=True, last=True):
    main, dark, light = TEAM[team]
    a, b = np.array(p), np.array(q)
    d = (b - a) / np.linalg.norm(b - a)
    long = float(np.linalg.norm(b - a))
    turn = math.atan2(-d[1], d[0])
    parts = []
    for i, z in enumerate((0.30, 0.60, 0.90)):
        o = box((long / 2, 0, z), (long - 0.10, 0.09, 0.265), (main, light, main)[i], bevel=0.02, segments=1, edge=dark, turn=(0, 0.012 * (-1) ** i, 0))
        parts.append(dye(o, lambda p, n, c: mix(mix(c, dark, 0.30 * max(0.0, 0.5 - n.z) * (1 - p.z)), "#ffffff", 0.18 * max(0.0, n.z))))
        for x in (0.22, long - 0.22):
            for s in (-1, 1):
                parts.append(ball((x, s * 0.05, z), (0.032, 0.016, 0.032), "#dfe8f2", around=5, rings=2))
    for x, on in ((0.0, first), (long, last)):
        if on:
            o = box((x, 0, 0.56), (0.19, 0.19, 1.22), WOOD, bevel=0.025, segments=1, edge=WOOD_LIGHT)
            parts.append(dye(o, lambda p, n, c: mix(c, WOOD_DARK, 0.45 * (1 - p.z / 1.1) * (1 - max(0.0, n.z)))))
            parts.append(dye(blob("foot", (0.26, 0.24, 0.10), (x, 0, 0.0), look(SNOW), around=8, rings=4), snow_shade(0, 0.09)))
    for o in parts:
        dye(o)
        place(o, up(*p), (0, 0, turn))
    return parts


def crate(x, z, size, turn):
    h, b = size / 2, 0.15
    parts = [box((0, 0, h), (size - 0.08, size - 0.08, size - 0.08), WOOD_LIGHT, bevel=0, edge=None)]
    for s in (-1, 1):
        for t in (-1, 1):
            parts.append(box((s * (h - b / 2), t * (h - b / 2), h), (b, b, size), WOOD, bevel=0.018, segments=1, edge=WOOD_LIGHT))
            for u in (0, 1):
                parts.append(box((0, t * (h - b / 2), size * u + (b / 2) * (1 - 2 * u)), (size - 2 * b, b, b), WOOD, bevel=0))
                parts.append(box((t * (h - b / 2), 0, size * u + (b / 2) * (1 - 2 * u)), (b, size - 2 * b, b), WOOD, bevel=0))
        for a in (0, math.pi / 2):
            o = box((0, s * (h - 0.05), h), (size * 1.02, 0.06, 0.13), WOOD, bevel=0, turn=(0, s * 0.72, 0))
            parts.append(place(o, turn=(0, 0, a)))
    for k in (-1, 0, 1):  # the gaps between the boards of the lid
        parts.append(box((k * 0.27, 0, size - 0.036), (0.018, size - 2 * b, 0.01), WOOD_DARK, bevel=0))
    for o in parts:
        dye(o, lambda p, n, c: mix(mix(c, WOOD_DARK, 0.40 * (1 - p.z / size) + 0.18 * (n.z < 0.5)), "#ffffff", 0.10 * max(0.0, n.z)))
        place(o, up(x, z), (0, 0, math.radians(turn)))
    foot = [dye(blob("foot", (0.5, 0.34, 0.17), up(x + 0.62 * a, z + 0.62 * b), look(SNOW), around=9, rings=5), snow_shade(0, 0.15)) for a, b in ((-1, 0.4), (0.9, 0.9))]
    return parts + foot


def pile(x, z, r, count, around=7, rings=4):
    """A pyramid of snowballs."""
    b = r / (count * 0.5 + 0.18) * 0.62
    rnd = random.Random(int(abs(x) * 10))
    out = []
    for row in range(count - 1):
        n = count - row
        for i in range(n):
            for j in range(n - i):
                px = (i + j / 2 - (n - 1) / 2) * 2 * b
                pz = (j - (n - 1) / 3) * 1.732 * b
                o = blob("ball", (b * 1.04,) * 3, up(x + px, z - pz, b * 0.9 + row * 1.633 * b), look(SNOW), around=around, rings=rings)
                out.append(dye(o, snow_shade(b * 0.3 + row * 1.63 * b, b * 1.6 + row * 1.63 * b, 0.02 + rnd.uniform(0, 0.06))))
    return out


def gate(side, sweet=False):
    """Two posts with a rope in the gap of the front wall."""
    a, b = (edge(along(-side * GATE[k]) + (0.38 if (k == 1) == (side < 0) else -0.38), 0.6) for k in (0, 1))
    parts = []
    for p in (a, b):
        o = turned([(0.215, -0.1), (0.20, 0.5), (0.19, 1.22), (0.17, 1.26)], p, WOOD, around=9)
        if sweet:
            o = candy([p, (p[0], p[1], 1.26)], 0.205)
        parts.append(dye(o, lambda q, n, c: mix(mix(c, WOOD_DARK, 0.5 * (1 - q.z / 1.2)), WOOD_LIGHT, 0.35 * (math.sin(9 * math.atan2(n.y, n.x)) > 0))))
        parts.append(dye(blob("cap", (0.25, 0.25, 0.15), (p[0], p[1], 1.30), look(SNOW), around=10, rings=6), snow_shade(1.18, 1.36)))
        parts.append(dye(blob("foot", (0.42, 0.36, 0.15), (p[0], p[1], 0.0), look(SNOW), around=10, rings=4), snow_shade(0, 0.12)))
        for k in range(3):
            parts.append(ring((p[0], p[1], 0.86 + 0.085 * k), 0.215, 0.05, (ROPE, "#b98f57", ROPE)[k], count=7, around=4))
    p0, p1 = np.array(a) + (0, 0, 0.94), np.array(b) + (0, 0, 0.94)
    pts = []
    for t in np.linspace(0, 1, 13):
        q = p0 * (1 - t) + p1 * t
        pts.append((q[0], q[1], q[2] - 1.5 * t * (1 - t)))
    o = rope(pts, 0.058, ROPE, around=6, steps=2)
    dye(o, lambda q, n, c: mix(c, "#8f6a3b", 0.75 if math.sin(34 * q.x + 14 * q.z) > 0.2 else 0.0))
    return parts + [o]


def candy(points, radius, turns=2.6, around=10, colors=("#fdf6f2", "#e23b44"), rows=None, wide=2):
    """A cane with red and white stripes that wind round it."""
    pts = [np.array(q, float) for q in points]
    along_ = np.concatenate([[0.0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(pts, pts[1:])])])
    rows = rows or max(3, round(along_[-1] / (radius * 1.1)))
    at = [np.array([np.interp(t, along_, [q[k] for q in pts]) for k in range(3)]) for t in np.linspace(0, along_[-1], rows + 1)]
    v, f = [], []
    for i, p in enumerate(at):
        d = at[min(i + 1, rows)] - at[max(i - 1, 0)]
        d /= np.linalg.norm(d)
        side = np.cross(d, (0, 1.0, 0.02))
        side /= np.linalg.norm(side)
        top = np.cross(side, d)
        for k in range(around):
            a = TAU * (k + i) / around  # one step further in every row: the faces run round like the stripes
            v.append(tuple(p + (side * math.cos(a) + top * math.sin(a)) * radius))
    for i in range(rows):
        for k in range(around):
            m = (k + 1) % around
            f.append([i * around + k, i * around + m, (i + 1) * around + m, (i + 1) * around + k])
    f += [list(range(around)), [rows * around + k for k in range(around)][::-1]]
    f = shapes._outwards(v, f)
    o = mesh_of("candy", v, f, look(colors[0], "shine"))
    o.data.materials.append(look(colors[1], "shine"))
    for n, p in enumerate(o.data.polygons):
        p.material_index = int(n < rows * around and n % around // wide % 2)
    return dye(o, lambda p, n, c: mix(c, "#7a3a5a", 0.18 * max(0.0, 0.2 - n.z)))


def outer():
    """Soft heaps and a few lumps outside."""
    out = []
    for i, (x, z, r, h) in enumerate(((-15.3, 5.4, 1.7, 0.5), (-10.6, 9.3, 0.9, 0.35), (15.6, 4.6, 1.9, 0.55), (4.8, 11.3, 1.5, 0.35), (-16.5, -5.5, 2.0, 0.9), (16.8, -4.6, 2.2, 0.8),
                                      (-7.0, -11.6, 2.4, 0.9), (5.5, -12.2, 2.8, 1.0), (13.0, 9.0, 0.7, 0.28), (-3.0, 10.6, 1.0, 0.25))):
        out.append(heap(x, z, r, h + height(x, z), 30 + i, 13, 4))
    return out


SUN = (-0.413, -0.492, 0.766)  # where the light of scenes/battle.tscn comes from
VIEWS = [SUN] + [(math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)) for a in np.radians((-52, -26, 0, 26, 52)) for e in np.radians((8, 30, 55, 82))]


def trim(o):
    """Takes away what neither the camera of the battle (it never turns, it always looks to the back) nor the sun can see."""
    me = o.data
    me.calc_normals_split()
    views = np.array(VIEWS)
    gone = [p.index for p in me.polygons if (views @ np.array(p.normal)).max() < -0.02]
    lost = set(gone)
    normals = [tuple(me.loops[k].normal) for p in me.polygons if p.index not in lost for k in p.loop_indices]
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[k] for k in gone], context="FACES")
    bm.to_mesh(me)
    bm.free()
    me.normals_split_custom_set(normals)
    return o


def arena_1():
    trim(made("Ground", ground(both(PUDDLES), SMALL) + hole()))
    water()
    parts = wall() + stones() + outer()
    for side, team in ((-1, "blue"), (1, "orange")):
        parts += fort(team)
        flip = -side
        f = [tuple((flip * x, z) for x, z in q) for q in FENCES]
        parts += fence(*f[0], team) + fence(*f[1], team, first=False) + fence(*f[2], team)
        parts += crate(flip * CRATE["at"][0], CRATE["at"][1], CRATE["size"], flip * CRATE["turn"])
        parts += gate(side)
    for i, (x, z, r, h) in enumerate(both(DRIFTS)):
        parts.append(heap(x, z, r, h, i))
    for p in both(PILES):
        parts += pile(*p)
    trim(made("Walls", parts))


def box_wall(p, q, thick, high, kind, team=None):
    """A wall for the game from (x, z) to (x, z)."""
    a, b = np.array(p), np.array(q)
    d = b - a
    turn = (math.degrees(math.atan2(-d[1], d[0])) + 90) % 180 - 90
    out = {"at": [round(float(k), 3) for k in (a + b) / 2], "size": [round(float(np.linalg.norm(d)), 3), thick], "turn": round(turn, 2), "high": high, "kind": kind}
    return {**out, "team": team} if team else out


def fences_file(fences):
    out = []
    for k, team in ((1, "blue"), (-1, "orange")):
        for p, q in fences:
            a, b = np.array((k * p[0], p[1])), np.array((k * q[0], q[1]))
            d = (b - a) / np.linalg.norm(b - a) * 0.09
            out.append(box_wall(a - d, b + d, 0.24, 1.1, "fence", team))
    return out


def forts_file():
    return [{"at": [k * FORT["at"][0], FORT["at"][1]], "size": [FORT["size"]] * 2, "turn": k * FORT["turn"], "high": FORT["high"], "kind": "fort", "team": team}
            for k, team in ((1, "blue"), (-1, "orange"))]


def fort_flags():
    corner = FORT["size"] / 2 * 0.79
    return {"flag_" + team: [[round(q, 3) for q in fort_spot(team, x, corner)] + [0.0, 1.0, FORT["high"] + 0.55] for x in (-corner, corner)] for team in TEAM}


def write(number, walls, bushes, puddles, spawns, looks, hole, water=()):
    """arena_<number>.json. walls: boxes turned like nodes in the game (size = along its own x and z) and round ones; looks: [x, z, turn, scale, height]
    of the props; water: polygons nobody walks on, bridges are the gaps between them."""
    data = {
        "edge": [[round(A * math.cos(a), 3), round(B * math.sin(a), 3)] for a in np.arange(48) * TAU / 48],
        "walls": walls,
        "bushes": [{"at": [x, z], "round": r} for x, z, r in bushes],
        "puddles": [{"at": [x, z], "round": r} for x, z, r in puddles],
        "hole": {"at": [0, 0], "round": hole},
        "bases": {"blue": {"spawn": [list(p) for p in spawns]}, "orange": {"spawn": [[-x, z] for x, z in spawns]}},
        "looks": looks,
    }
    if water:
        data["water"] = [[[round(float(x), 3), round(float(z), 3)] for x, z in q] for q in water]
    check(data)
    with open(os.path.join(shapes.OUT, "battle/arena_%d.json" % number), "w") as f:
        f.write("{\n" + ",\n".join('"%s": %s' % (k, json.dumps(v)) for k, v in data.items()) + "\n}\n")


def file_1():
    walls = forts_file() + fences_file(FENCES)
    walls += [{"at": [k * CRATE["at"][0], CRATE["at"][1]], "size": [CRATE["size"]] * 2, "turn": k * CRATE["turn"], "high": CRATE["size"], "kind": "crate"} for k in (1, -1)]
    walls += [{"at": [x, z], "round": r, "high": h, "kind": "drift"} for x, z, r, h in both(DRIFTS)]
    walls += [{"at": [x, z], "round": r, "high": 0.8, "kind": "pile"} for x, z, r, _n in both(PILES)]
    looks = {"bush": [[x, z, (37 * i) % 360, round(r / 1.2, 3), 0.0] for i, (x, z, r) in enumerate(both(BUSHES))]}
    write(1, walls, both(BUSHES), both(PUDDLES), SPAWNS, {**looks, **fort_flags()}, HOLE)


def check(data):
    """Stops when something fills a lane: everywhere a penguin (0.5 m) can stand, it must come from the hole, and between two things is either no way or a wide one."""
    def free(x, z):
        d = -outside(x, z)
        d = min(d, math.hypot(x, z) - data["hole"]["round"])
        for w in data["walls"]:
            dx, dz = x - w["at"][0], z - w["at"][1]
            if "round" in w:
                d = min(d, math.hypot(dx, dz) - w["round"])
            else:
                a = math.radians(w["turn"])
                u, v = abs(dx * math.cos(a) - dz * math.sin(a)) - w["size"][0] / 2, abs(dx * math.sin(a) + dz * math.cos(a)) - w["size"][1] / 2
                d = min(d, math.hypot(max(u, 0), max(v, 0)) + min(max(u, v), 0))
        for q in data.get("water", []):
            near = min(math.dist((x, z), np.array(a) + (np.array(b) - a) * min(max(np.dot(np.array((x, z)) - a, np.array(b) - a) / max(math.dist(a, b) ** 2, 1e-9), 0), 1)) for a, b in zip(q, q[1:] + q[:1]))
            d = min(d, -near if inside(x, z, q) else near + 0.15)
        return d
    step = 0.2
    room = {(i, j): free(i * step, j * step) for i in range(-65, 66) for j in range(-43, 44)}

    def reach(size):
        start = tuple(round(q / step) for q in data["bases"]["blue"]["spawn"][0])
        todo, seen = [start], {start}
        while todo:
            i, j = todo.pop()
            for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if q not in seen and room.get(q, -1) > size:
                    seen.add(q)
                    todo.append(q)
        return seen
    small, wide = reach(0.5), reach(0.9)
    lost = [q for q, d in room.items() if d > 0.5 and q not in small]
    away = [q for q in small if not any(math.dist(q, w) * step < 1.6 for w in wide)]
    print("model check: %d places, %d cut off, %d only through narrow ways" % (len(small), len(lost), len(away)), [(round(i * step, 1), round(j * step, 1)) for i, j in (lost + away)[:6]])
    for team in data["bases"].values():
        for x, z in team["spawn"]:
            assert free(x, z) > 0.6 and (round(x / step), round(z / step)) in wide, ("spawn", x, z, free(x, z))
    near = data["hole"]["round"] + 1.0
    assert all((round(x / step), round(z / step)) in small for x, z in ((near, 0), (-near, 0), (0, near), (0, -near))), "the middle"
    for a in data["walls"]:
        assert any(math.dist((-a["at"][0], a["at"][1]), o["at"]) < 0.01 for o in data["walls"]), "not mirrored"


def main():
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    os.makedirs(os.path.join(shapes.OUT, "battle"), exist_ok=True)
    if not names or "arena_1" in names:
        reset()
        arena_1()
        export("battle/arena_1")
        file_1()


if __name__ == "__main__":
    main()
