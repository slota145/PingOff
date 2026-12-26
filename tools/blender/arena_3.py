"""The third arena of the snowball battle, the land of sweets (docs/references/battle_arena_3.jpg): assets/models/battle/arena_3.glb and .json, and the
hideouts cottoncandy.glb (pink) and cottoncandy_blue.glb. Made of the pieces of arena.py: the same wall of ice, forts of gingerbread, a cake in the middle.
tools/blender/build.sh arena_3.py"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arena  # noqa: E402
import battle_props  # noqa: E402
import shapes  # noqa: E402
from arena import FENCES, FORT, SHADE, SNOW, SPAWNS, TAU, both, candy, edge, smooth, snow_shade, up  # noqa: E402
from arena_2 import little_fish  # noqa: E402
from furniture_kit import ball, blob, box, dye, finish, look, made, mesh_of, mix, place, rope, sheet, slab, turned  # noqa: E402

GINGER, GINGER_DARK, GINGER_LIGHT = "#c07a3c", "#8a4d22", "#dba061"
ICING, BERRY, WAFER, WAFER_DARK = "#fffaf6", "#f6a5bd", "#eab868", "#c98a3e"
CHOCOLATE = ("#5c3320", "#6b3c26", "#8a5236", "#99603f", "#c08a64")
SPRINKLES = ("#f2647a", "#5cb8ea", "#ffd152", "#7ccf74", "#b487e0", "#ff9d52")
CAKE = 1.95
WAFERS = [((-4.95, -4.05), (-2.75, -3.45))]
SWEETS = [(-3.75, 4.35, 1.15)]                     # a heap of marshmallows
CORNER = [(-7.3, -5.95, 0.72)]                     # a big gumdrop with a cane
PILES = [(-11.9, -0.75, 0.75, 4), (-5.15, 5.35, 0.5, 3)]
COTTON = [(-3.2, -6.85, 1.15), (-10.3, 4.35, 1.2), (0.0, 6.0, 1.2)]
PUDDLES = [(0.0, -5.6, 1.35), (-5.0, 0.75, 0.85), (-7.3, 5.05, 1.2)]


def gumdrop(x, z, r, color, high=1.15, sugar=True, h=0.0, around=12):
    prof = [(r * 0.96, 0.0), (r, r * 0.18), (r * 0.90, r * high * 0.55), (r * 0.70, r * high * 0.85), (r * 0.36, r * high * 1.03), (0.01, r * high * 1.08)]
    o = turned(prof, up(x, z, h), color, "shine", around, 180)
    return dye(o, lambda p, n, c: mix(mix(c, "#ffffff", 0.16 * max(0.0, n.z) + (0.16 if sugar and math.sin(41 * p.x) * math.sin(37 * p.y) * math.sin(43 * p.z) > 0.12 else 0.0)), "#5a2850", 0.28 * max(0.0, 0.2 - n.z)))


def sprinkles(at, count, long=0.075, seed=1, kind="soft"):
    """at(rnd) -> point, normal."""
    rnd = random.Random(seed)
    out = []
    for k in range(count):
        p, n = (np.array(q, float) for q in at(rnd))
        d = np.cross(n, (rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        d /= max(np.linalg.norm(d), 1e-6)
        s = np.cross(n, d)
        w = long * 0.28
        v = [tuple(p + d * a * long / 2 + s * b * w + n * c * 0.025) for c in (0, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        o = mesh_of("sprinkle", v, shapes._outwards(v, [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]), look(SPRINKLES[k % len(SPRINKLES)], kind))
        out.append(dye(o))
    return out


def poured(x, z, h, r, drop, seed, color=ICING, around=26, dome=0.06, wavy=0.0):
    """Icing on something round: flat above, it runs down over the edge."""
    phase = random.Random(seed).uniform(0, 6)

    def point(u, k):
        a = TAU * u
        i = round(k * 5)
        q = (0.0, 0.6, 0.90, 1.0, 1.035, 1.0)[i] * r * (1 + wavy * math.sin(3 * a + phase))
        down = drop * (0.55 + 0.45 * math.sin(5 * a + phase) * math.cos(2 * a + 1))
        return up(x + q * math.cos(a), z + q * math.sin(a), h + (dome, dome, dome * 0.6, -0.03, -0.35 * down - 0.04, -down - 0.04)[i])
    o = sheet("icing", point, around, 5, look(color), closed=True)
    if sum(p.normal.z for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return dye(o, lambda p, n, c: mix(c, "#c3cfe9", 0.75 * smooth(0.0, drop, h - p.z) * 0.6 + 0.30 * max(0.0, 0.5 - n.z)))


# --- the cake ---

def cake():
    parts = []
    ringing = turned([(1.72, -0.1), (1.86, 0.10), (1.88, 0.26), (1.78, 0.44), (1.5, 0.52)], (0, 0, 0), "#e3a07c", around=30, sharp=180)
    parts.append(dye(ringing, lambda p, n, c: mix(mix(c, "#f4c3a6", 0.5 * max(0.0, n.z)), "#b96f58", 0.55 * (1 - smooth(0, 0.35, p.z)))))
    parts.append(poured(0, 0, 0.50, 1.74, 0.20, 3, around=34, wavy=0.02))
    for r, z0, z1, c in ((1.10, 0.50, 0.80, "#f3cf8e"), (1.13, 0.79, 0.89, ICING), (1.13, 0.87, 0.94, "#f07a92"), (1.10, 0.92, 1.24, "#f3cf8e")):
        o = turned([(r, z0), (r, z1)], (0, 0, 0), c, around=26, sharp=50)
        parts.append(dye(o, lambda p, n, k: mix(k, "#d99a55", 0.45 * (math.sin(17 * p.x + 5 * p.z) * math.sin(15 * p.y) > 0.35) if k[2] < 0.5 and k[1] > 0.4 else 0.0)))
    parts.append(poured(0, 0, 1.27, 1.13, 0.20, 7, "#fff6e6", 28))

    def top(rnd):
        a, q = rnd.uniform(0, TAU), rnd.uniform(0.2, 0.98)
        return (q * math.cos(a), q * math.sin(a), 1.31), (0, 0, 1)

    def low(rnd):
        a, q = rnd.uniform(0, TAU), rnd.uniform(1.25, 1.60)
        return (q * math.cos(a), q * math.sin(a), 0.545), (0, 0, 1)
    parts += sprinkles(top, 26, 0.12, 2) + sprinkles(low, 24, 0.12, 5)
    for x, y, turn, c, f in ((-0.42, -0.18, 0.2, "#5fb4e6", "#3f86c2"), (0.36, -0.36, -0.3, "#f58fb0", "#dc6488"), (0.05, 0.42, 0.35, "#f7b43f", "#dd8622")):
        parts += little_fish((x, y, 1.46), 0.62, c, f, (-0.95, 0.0, turn))
    for a, q, c in ((-2.45, 1.42, "#b06fd6"), (-2.62, 1.30, "#f3b740"), (-2.3, 1.28, "#f06f86"), (-0.62, 1.38, "#54c2b8"), (-0.45, 1.44, "#7ecb6d"), (-0.52, 1.26, "#f06f86"), (0.9, 1.4, "#5cb8ea"), (2.3, 1.4, "#f3b740")):
        parts.append(ball((q * math.cos(a), q * math.sin(a), 0.64), 0.115, c, "shine", 9, 6))
    parts.append(dye(blob("foot", (2.12, 2.06, 0.08), (0, 0, 0), look(SNOW), around=20, rings=3), snow_shade(0, 0.07)))
    for x, z, r, c in ((-1.62, -1.28, 0.36, "#f7c3cf"), (-2.12, -0.62, 0.32, "#c6ecd9")):  # marshmallows leaning on it
        parts.append(marshmallow(x, z, 0.0, r, 0.62, c))
    parts += peppermint(1.55, 1.62, 0.28, "#e23b44", 0.3)
    return parts


def marshmallow(x, z, h, r, high, color, tip=0.0):
    b = r * 0.28
    prof = [(r * 0.6, 0.0), (r * 0.92, b * 0.35), (r, b), (r * 1.02, high / 2), (r, high - b), (r * 0.90, high - b * 0.3), (r * 0.55, high), (0.01, high + 0.01)]
    o = turned(prof, (0, 0, 0), color, around=11, sharp=180)
    dye(o, lambda p, n, c: mix(mix(c, "#ffffff", 0.45 * max(0.0, n.z)), "#a58cc0", 0.35 * max(0.0, 0.15 - n.z) + 0.15 * (1 - p.z / high)))
    return place(o, up(x, z, h), (tip, 0, 0))


def peppermint(x, z, r, color, turn, h=0.0):
    """A round sweet standing on its edge, white and coloured rays that bend."""
    n, parts = 12, []
    rows = [(0.0, 0.10), (0.35, 0.10), (0.75, 0.085), (1.0, 0.0)]
    for s in (-1, 1):
        v, f, m = [], [], []
        for q, y in rows:
            for k in range(n):
                a = TAU * k / n + 0.9 * q
                v.append((r * q * math.cos(a), s * r * y * 3.2, r + r * q * math.sin(a)))
        for j in range(3):
            for k in range(n):
                f.append((j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k))
                m.append(k // 2 % 2)
        o = mesh_of("mint", v, f, look("#fff7f4", "shine"))
        o.data.materials.append(look(color, "shine"))
        for p, k in zip(o.data.polygons, m):
            p.material_index = k
        if sum(p.normal.y for p in o.data.polygons) * s < 0:
            o.data.flip_normals()
        parts.append(place(dye(o), up(x, z, h), (-0.25, 0, turn)))
    return parts


def lollipop(x, z, r, high, colors, lean=0.0, swirl=True):
    """A flat swirl on a stick, looking to the camera."""
    parts = [shapes.tube("stick", [(0, 0, -0.1), (0, 0, high)], 0.045, look("#fbf3e6"), around=6, steps=1)]
    if swirl:
        n, rings = 20, 5
        for s in (-1, 1):
            v, f, m = [], [], []
            for j in range(rings + 1):
                q = j / rings
                for k in range(n):
                    a = TAU * k / n + 2.4 * q
                    v.append((r * q * math.cos(a), s * r * 0.20 * (1 - q ** 4), high + r * 0.9 + r * q * math.sin(a)))
            for j in range(rings):
                for k in range(n):
                    f.append((j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k))
                    m.append(k // 2 % len(colors))
            o = mesh_of("swirl", v, f, look(colors[0], "shine"))
            for c in colors[1:]:
                o.data.materials.append(look(c, "shine"))
            for p, k in zip(o.data.polygons, m):
                p.material_index = k
            if sum(p.normal.y for p in o.data.polygons) * s < 0:
                o.data.flip_normals()
            parts.append(dye(o))
    else:
        parts.append(dye(ball((0, 0, high + r * 0.8), r, colors[0], "shine", 14, 9), lambda p, n, c: mix(mix(c, "#ffffff", 0.45 * max(0.0, n.z)), "#7a2040", 0.35 * max(0.0, -n.z))))
        parts.append(place(shapes.tube("band", [(r * 1.03 * math.cos(a), r * 1.03 * math.sin(a), 0) for a in np.arange(14) * TAU / 14], 0.03, look("#ffb3c0", "shine"), around=4, steps=1, closed=True), (0, 0, high + r * 0.8)))
    for o in parts:
        dye(o)
        place(o, turn=(0, lean, 0))
        place(o, up(x, z))
    return parts + [dye(blob("foot", (0.26, 0.22, 0.10), up(x, z), look(SNOW), around=8, rings=4), snow_shade(0, 0.08))]


def cane(x, z, high, r, thick, side, lean=0.12, colors=("#fdf6f2", "#e23b44")):
    """A walking stick of sugar; side = where its hook looks."""
    pts = [(0, 0, -0.15), (0, 0, high)] + [(side * r * (1 - math.cos(a)), 0, high + r * math.sin(a)) for a in np.linspace(0, math.pi, 8)[1:]] + [(side * 2 * r, 0, high - 0.18)]
    o = candy(pts, thick, colors=colors)
    place(o, turn=(0, -side * lean, 0))
    return [place(o, up(x, z)), dye(blob("foot", (thick * 2.6, thick * 2.2, 0.10), up(x, z), look(SNOW), around=8, rings=4), snow_shade(0, 0.08))]


# --- walls to hide behind ---

def wafer(p, q, high=1.15, thick=0.46):
    a, b = np.array(p), np.array(q)
    long = float(np.linalg.norm(b - a))
    turn = math.atan2(-(b - a)[1], (b - a)[0])
    parts = []
    for s in (-1, 0, 1):  # two wafers with cream between them
        t = thick * (0.30 if s else 0.36)
        o = box((0, s * thick * 0.34, high / 2 + 0.02), (long - 0.10 * (s == 0), t, high - 0.10 * (s == 0)), WAFER if s else "#8d5136", bevel=0.025, segments=1, edge=WAFER_DARK if s else None)
        parts.append(dye(o, lambda v, n, c: mix(c, "#a5642c", 0.30 * (1 - v.z / high))))
        if s:
            y = s * thick * 0.34 + s * t / 2
            step = 0.26
            for k in range(-9, 10):  # the net of the waffle iron
                for d in (-1, 1):
                    x0 = k * step
                    line = [(x0 + d * (h - high / 2), h) for h in (0.06, high - 0.02)]
                    (xa, za), (xb, zb) = line
                    lo, hi = -long / 2 + 0.04, long / 2 - 0.04
                    t0 = max(0.0, min(((lo if xb > xa else hi) - xa) / (xb - xa), 1.0)) if xb != xa else 0
                    t1 = min(1.0, max(((hi if xb > xa else lo) - xa) / (xb - xa), 0.0))
                    if t1 - t0 < 0.05:
                        continue
                    e = [(xa + (xb - xa) * t_, y + s * 0.004, za + (zb - za) * t_) for t_ in (t0, t1)]
                    w = 0.018
                    v = [(e[0][0] - w, e[0][1], e[0][2]), (e[0][0] + w, e[0][1], e[0][2]), (e[1][0] + w, e[1][1], e[1][2]), (e[1][0] - w, e[1][1], e[1][2])]
                    o = mesh_of("net", v, [(0, 1, 2, 3)], look("#d39a4c"))
                    if o.data.polygons[0].normal.y * s < 0:
                        o.data.flip_normals()
                    parts.append(dye(o))
    for x, r in ((-long * 0.36, 0.42), (long * 0.1, 0.36), (long * 0.4, 0.40)):
        for s in (-1, 1):
            parts.append(dye(blob("foot", (r, 0.20, 0.13), (x, s * thick * 0.55, 0), look(SNOW), around=8, rings=4), snow_shade(0, 0.1)))
    m = (a + b) / 2
    return [place(dye(o), up(*m), (0, 0, turn)) for o in parts]


def heap_of_sweets(x, z, side):
    """Marshmallows on top of each other, a gumdrop and a peppermint beside them."""
    c = ("#d9c3f0", "#fbe6a8", "#bfe8d8", "#f8c3cf", "#c9e2f8")
    parts = [marshmallow(x - side * 0.62, z + 0.28, 0, 0.40, 0.66, c[0]), marshmallow(x + side * 0.16, z + 0.42, 0, 0.40, 0.66, c[1]), marshmallow(x - side * 0.22, z - 0.42, 0, 0.40, 0.66, c[4]),
             marshmallow(x + side * 0.55, z - 0.32, 0, 0.38, 0.62, c[2]), marshmallow(x - side * 0.30, z + 0.20, 0.66, 0.38, 0.62, c[2]), marshmallow(x + side * 0.30, z - 0.02, 0.64, 0.38, 0.62, c[3])]
    parts.append(gumdrop(x + side * 0.82, z + 0.48, 0.30, "#4a9be0"))
    parts += peppermint(x - side * 1.0, z + 0.68, 0.25, "#e23b44", -0.3)
    parts.append(dye(blob("foot", (1.25, 1.05, 0.10), up(x, z), look(SNOW), around=16, rings=4), snow_shade(0, 0.08)))
    return parts


# --- gingerbread ---

def flecks(p):
    return math.sin(19 * p.x + 3 * p.z) * math.sin(23 * p.y + 5 * p.x) * math.sin(17 * p.z + 1.3)


def fort_skin(o, shade, half, high, team):
    """The fort of arena.py as gingerbread (made looking to -Y)."""
    def brown(p, n, c):
        now = shade(p, n, c)
        if abs(p.x) < 0.80 and p.z < 1.9 and -half * 0.90 < p.y < -half + 1.4:
            return mix("#a9683a", "#4a2814", (p.y + half * 0.9) / 0.9)
        if p.z > high - 0.34 and abs(p.x) < half * 0.72 and abs(p.y) < half * 0.72:
            return now
        k = mix(GINGER, GINGER_DARK, 0.42 * (1 - smooth(-0.1, 1.6, p.z)) + 0.25 * max(0.0, n.x))
        return mix(k, GINGER_LIGHT, 0.6 * max(0.0, n.z) + 0.25 * (flecks(p) > 0.35))
    parts = [dye(o, brown)]
    line = [(-0.86, -half * 1.03, 0.0), (-0.86, -half * 0.97, 1.1)] + [(0.86 * math.cos(a), -half * 0.95, 1.15 + 0.80 * math.sin(a)) for a in np.linspace(math.pi, 0, 7)[1:-1]] + [(0.86, -half * 0.97, 1.1), (0.86, -half * 1.03, 0.0)]
    parts.append(candy(line, 0.105, around=6, rows=22, wide=3))
    for sx in (-1, 1):
        for sy in (-1, 1):
            if sy < 0 or sx == (-1 if team == "blue" else 1):  # one corner nobody sees
                q = half * 0.90
                parts.append(candy([(sx * q * 1.03, sy * q * 1.03, -0.05), (sx * q * 0.97, sy * q * 0.97, high - 0.30)], 0.105, around=6, rows=13, wide=3))
    r = half * 0.79
    drops = ("#4a9be0", "#2f7fd0") if team == "blue" else ("#ff9d3c", "#f0782a")
    for i in range(12):
        side, k = divmod(i, 3)
        x, y = ((-r + 2 * r * k / 3, -r), (r, -r + 2 * r * k / 3), (r - 2 * r * k / 3, r), (-r, r - 2 * r * k / 3))[side]
        corner = k == 0
        h = 0.58 if corner else 0.38
        w = 0.82 if corner else 0.66
        b = box((x, y, high + h / 2 - 0.06), (w, w, h), GINGER, bevel=0.05, segments=1, edge=GINGER_LIGHT)
        parts.append(dye(b, lambda p, n, c: mix(c, GINGER_DARK, 0.25 * max(0.0, 0.3 - n.z))))
        parts.append(poured(x, -y, high + h - 0.05, w * 0.60, 0.17, i, around=10, dome=0.07))
        if not (corner and y > 0):  # flags stand on the two at the back
            parts.append(gumdrop(x, -y, 0.19 if corner else 0.21, drops[i % 2], 1.25, h=high + h, around=8))
    # icing hangs from the top of the walls
    for turn in range(4):
        n = 14
        v = []
        for i in range(n + 1):
            t = i / n * 2 - 1
            drop = 0.16 + 0.13 * math.sin(7 * t + turn) ** 2
            for y, z in ((-half * 0.90, high + 0.02), (-half * 1.0, high - 0.02), (-half * 1.0, high - drop), (-half * 0.95, high - drop - 0.05)):
                v.append((t * half * 0.93, y, z))
        f = [(4 * i + j, 4 * i + 4 + j, 4 * i + 5 + j, 4 * i + 1 + j) for i in range(n) for j in range(3)]
        o = mesh_of("icing", v, f, look(ICING))
        if sum(p.normal.y for p in o.data.polygons) > 0:
            o.data.flip_normals()
        parts.append(place(dye(o, lambda p, m, c: mix(c, SHADE, 0.7 * smooth(high, high - 0.35, p.z))), turn=(0, 0, turn * math.pi / 2)))
    for x, y, q in ((-1.45, -half * 1.04, 0.5), (1.5, -half * 1.05, 0.45)):
        parts.append(dye(blob("foot", (q, q * 0.7, q * 0.4), (x, y, 0), look(SNOW), around=10, rings=5), snow_shade(0.0, 0.25)))
    return parts


def biscuit(a, b, h):
    """A piece of the front wall baked of gingerbread, with icing and sprinkles."""
    parts = []
    v = [edge(s, q, z) for z in (-0.12, h) for s, q in ((a + 0.02, 0.06), (a + 0.02, 1.14), (b - 0.02, 1.14), (b - 0.02, 0.06))]
    f = shapes._outwards(v, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
    o = finish(mesh_of("biscuit", v, f, look(GINGER)), 0.06, 1, GINGER_LIGHT, 20)
    parts.append(dye(o, lambda p, n, c: mix(c, GINGER_DARK, 0.35 * (1 - smooth(-0.1, 1.0, p.z)))))
    for i in range(5):  # holes like in a real biscuit
        for j in range(3):
            s = a + (b - a) * (i + 0.5 + 0.18 * (-1) ** j) / 5
            for out, turn in ((1.145, 1), (0.055, -1)):
                m, n = np.array(edge(s, out, 0.16 + 0.24 * j)), np.array(edge(s, out + 0.1)) - np.array(edge(s, out))
                n /= np.linalg.norm(n)
                t = np.array((-n[1], n[0], 0))
                q = [tuple(m + n * 0.004 * turn + (t * math.cos(w) + np.array((0, 0, 1.0)) * math.sin(w)) * 0.045) for w in np.arange(6) * TAU / 6]
                d = mesh_of("hole", q, [tuple(range(6))], look("#7a4320"))
                if np.dot(d.data.polygons[0].normal, n) * turn < 0:
                    d.data.flip_normals()
                parts.append(dye(d))
    parts.append(arena.cap(a + 0.03, b - 0.03, h, 0.06, 1.14, random.Random(int(a * 7))))

    def top(rnd):
        return edge(rnd.uniform(a + 0.25, b - 0.25), rnd.uniform(0.25, 0.95), h + 0.155), (0, 0, 1)
    return parts + sprinkles(top, 22, 0.11, int(a * 5))


# --- the hideout ---

def cotton(colors, seed):
    """Candy floss on a stick, 1.2 m round and 2.2 m high; Floss (material bush) hides who stands in it, Stick stays."""
    light, main, dark = colors
    made("Stick", [shapes.tube("stick", [(0, 0.1, -0.1), (0, 0.1, 1.2)], 0.09, look("#b98a5a"), around=8, steps=1), dye(blob("foot", (0.9, 0.8, 0.14), (0, 0, 0), look(SNOW), around=14, rings=4), snow_shade(0, 0.1))])
    rnd = random.Random(seed)
    parts = []
    for z, r, q, n in ((0.42, 0.62, 0.47, 7), (0.88, 0.66, 0.50, 7), (1.32, 0.46, 0.46, 6), (1.68, 0.20, 0.40, 4)):
        for k in range(n):
            a = TAU * k / n + z * 3
            s = q * rnd.uniform(0.9, 1.1)
            parts.append(ball((r * math.cos(a), r * math.sin(a), z + rnd.uniform(-0.05, 0.05)), (s, s, s * 0.80), main, around=8, rings=6))
    parts.append(rope([(0, 0, 1.75), (0.04, 0, 2.0), (0.12, 0, 2.16), (0.22, 0, 2.20)], [0.30, 0.20, 0.10, 0.02], main, around=9, steps=2))
    for o in parts:
        dye(o, lambda p, n, c: mix(mix(c, dark, 0.65 * max(0.0, 0.25 - n.z) + 0.25 * (1 - smooth(0.1, 1.0, p.z))), light, 0.75 * max(0.0, n.z) * (0.6 + 0.4 * math.sin(6 * p.z + 3 * math.atan2(p.y, p.x)))))
    battle_props.own(made("Floss", parts), "bush")


def cottoncandy():
    cotton(("#ffe3ef", "#f9b3d0", "#d77fae"), 3)


def cottoncandy_blue():
    cotton(("#e9f8ff", "#a9dcf3", "#6fb2dc"), 4)


# --- all together ---

def arena_3():
    arena.SPOTS[:] = [(*FORT["at"], 2.35, 0.40), (0.0, 0.0, 1.9, 0.30)] + [(*q[:3], 0.32) for q in SWEETS + CORNER + PILES] + [(-3.85, -3.75, 1.1, 0.32)]
    small = [(1.75, -4.75, 0.30), (-8.75, 5.75, 0.30), (8.75, 5.75, 0.30), (-3.75, 0.0, 0.24), (3.75, 0.0, 0.24)]
    parts = arena.ground(both(PUDDLES), small, colors=CHOCOLATE, hollow=False)
    for x, z, r in both(PUDDLES):
        for a, q in ((0.6, 0.35), (2.9, 0.42)) if r > 1 else ((1.0, 0.3),):
            parts.append(marshmallow(x + r * q * math.cos(a), z + r * q * math.sin(a), -0.03, 0.15, 0.15, "#fff4ea"))
    arena.trim(made("Ground", parts))
    parts = cake() + arena.wall(biscuit) + arena.outer()
    for side, team in ((-1, "blue"), (1, "orange")):
        k = -side
        parts += arena.fort(team, fort_skin) + arena.gate(side, True)
        f = [tuple((k * x, z) for x, z in q) for q in FENCES]
        parts += arena.fence(*f[0], team) + arena.fence(*f[1], team, first=False) + arena.fence(*f[2], team)
        for p, q in WAFERS:
            parts += wafer((k * p[0], p[1]), (k * q[0], q[1]))
        for x, z, r in SWEETS:
            parts += heap_of_sweets(k * x, z, k)
        for x, z, r in CORNER:
            parts.append(gumdrop(k * x, z, r, "#ffc23f" if k > 0 else "#f0566a", 1.2))
            parts += cane(k * (x + 0.75), z - 0.95, 2.05, 0.34, 0.15, -k)
        parts.append(gumdrop(k * -1.5, -8.0, 0.36, "#4fbf6a" if k > 0 else "#ffc23f"))
        parts += cane(k * -12.45, 2.6, 1.55, 0.28, 0.125, k)
        parts += peppermint(k * -12.1, 3.1, 0.27, "#4a9be0" if k > 0 else "#e23b44", 0.4 * k)
    red, yellow = ("#e8475a", "#fff3e0", "#ffcf57"), ("#f7a92f", "#ffe9b0")
    parts += lollipop(-4.75, -8.02, 0.78, 1.75, red, -0.06) + lollipop(-2.15, -8.42, 0.58, 1.25, ("#36a9a0", "#ffe37a", "#4a9be0", "#fff3e0"), 0.10) + lollipop(-3.75, -8.25, 0.30, 0.85, ("#ef4f68",), -0.1, False)
    parts += lollipop(4.75, -8.02, 0.78, 1.75, yellow, 0.06) + lollipop(2.15, -8.42, 0.58, 1.25, ("#e8475a", "#fff3e0"), -0.10) + lollipop(3.75, -8.25, 0.30, 0.85, ("#7ccf74",), 0.1, False)
    for p in both(PILES):
        parts += arena.pile(*p)
    arena.trim(made("Walls", parts))


def file_3():
    walls = arena.forts_file() + arena.fences_file(FENCES)
    walls += [arena.box_wall((k * p[0], p[1]), (k * q[0], q[1]), 0.5, 1.15, "wafer") for k in (1, -1) for p, q in WAFERS]
    walls += [{"at": [x, z], "round": r, "high": 1.25, "kind": "sweets"} for x, z, r in both(SWEETS)]
    walls += [{"at": [x, z], "round": r, "high": 0.9, "kind": "gumdrop"} for x, z, r in both(CORNER)]
    walls += [{"at": [x, z], "round": r, "high": 0.8, "kind": "pile"} for x, z, r, _n in both(PILES)]
    walls += [{"at": [0, 0], "round": 1.15, "high": 1.3, "kind": "cake"}]
    looks = {what: [[x, z, 0, round(r / 1.2, 3), 0.0] for x, z, r in some] for what, some in
             (("cottoncandy", [(3.2, *COTTON[0][1:]), (10.3, *COTTON[1][1:]), COTTON[2]]), ("cottoncandy_blue", COTTON[:2]))}
    arena.write(3, walls, both(COTTON), both(PUDDLES), SPAWNS, {**looks, **arena.fort_flags()}, CAKE)


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for piece in (cottoncandy, cottoncandy_blue, arena_3):
        if not names or piece.__name__ in names:
            shapes.reset()
            piece()
            shapes.export("battle/" + piece.__name__)
            if piece is arena_3:
                file_3()
