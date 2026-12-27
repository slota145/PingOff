"""The land of sweets on the belly slide (assets/models/slide/candy.glb, docs/references/battle_arena_3.jpg): lighter relatives of the things in
arena_3.py, one mesh per object; scripts/world/slide/candy.gd puts them along the track. tools/blender/build.sh slide_candy.py"""
import math
import os
import random
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arena_3  # noqa: E402
import shapes  # noqa: E402
import slide_paint  # noqa: E402
from arena import TAU, candy, smooth  # noqa: E402
from arena_3 import GINGER, GINGER_DARK, GINGER_LIGHT, SPRINKLES, WAFER, WAFER_DARK, gumdrop, marshmallow  # noqa: E402
from slide_paint import ball, blob, box, dye, facing, look, made, mesh_of, mix, place, rope, sheet, slab, stick, turned  # noqa: E402

ICING, PINK, ROSE, MINT, SKY = "#fffafc", "#ff9cc4", "#f0508c", "#a5ebd3", "#a8dcff"
LILAC, LEMON, CHERRY, COCOA, MILK = "#cdb2f5", "#ffe58a", "#e8354f", "#6b3a26", "#a86a48"
RED_WHITE = ("#fffaf8", "#ee3f55")
DUSK = "#8f5fa8"


def sweet(o, low=0.0, high=1.0, much=0.30):
    """Painted light of the sweets: lilac in the shade, nearly white above."""
    return dye(o, lambda p, n, c: mix(mix(c, DUSK, much * max(0.0, 0.25 - n.z) + 0.5 * much * (1 - smooth(low, high, p.z))), "#ffffff", 0.20 * max(0.0, n.z)))


def foot(r, at=(0, 0), h=0.16, color="#fff3f8"):
    return dye(blob("foot", (r, r * 0.85, h), (*at, 0), look(color), around=9, rings=4), lambda p, n, c: mix(c, "#f3b9d3", 0.7 * (1 - smooth(0, h * 0.6, p.z))))


def icing(at, r, drop, color=ICING, seed=1, around=20, dome=0.06, waves=5):
    """Icing on something round, it runs down over the edge."""
    phase = random.Random(seed).uniform(0, 6)
    x, y, h = at

    def point(u, k):
        a = TAU * u
        i = round(k * 4)
        q = (0.0, 0.72, 0.98, 1.04, 1.0)[i] * r
        down = drop * (0.55 + 0.45 * math.sin(waves * a + phase))
        return (x + q * math.cos(a), y + q * math.sin(a), h + (dome, dome * 0.9, 0.0, -0.45 * down, -down)[i])
    o = facing(sheet("icing", point, around, 4, look(color), closed=True), (0, 0, 1))
    return dye(o, lambda p, n, c: mix(mix(c, DUSK, 0.30 * smooth(0.0, drop * 1.2, h - p.z)), "#ffffff", 0.3 * max(0.0, n.z)))


def dots(count, at, long, seed=1):
    """Sprinkles as single flat leaves: two triangles each. at(rnd) -> point, normal."""
    rnd = random.Random(seed)
    parts = []
    for k in range(count):
        p, n = (np.array(q, float) for q in at(rnd))
        n /= np.linalg.norm(n)
        d = np.cross(n, (rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        d /= np.linalg.norm(d)
        s = np.cross(n, d) * long * 0.19
        d = d * long / 2
        parts.append(dye(facing(mesh_of("dot", [tuple(p + n * 0.015 + q) for q in (-d - s, d - s, d + s, -d + s)], [(0, 1, 2, 3)], look(SPRINKLES[k % len(SPRINKLES)])), n)))
    return parts


def around_on(r0, r1, z, x=0.0, y=0.0):
    def at(rnd):
        a, q = rnd.uniform(0, TAU), rnd.uniform(r0, r1)
        return (x + q * math.cos(a), y + q * math.sin(a), z), (0, 0, 1)
    return at


def cherry(at, r):
    x, y, z = at
    return [dye(ball((x, y, z + r * 0.8), r, CHERRY, around=10, rings=7), lambda p, n, c: mix(mix(c, "#ffffff", 0.75 * smooth(0.80, 0.98, float(np.dot(n, (-0.45, -0.5, 0.74))))), "#7a1030", 0.4 * max(0.0, -n.z))),
            rope([(x, y, z + r * 1.6), (x + r * 0.2, y, z + r * 2.4), (x + r * 0.8, y, z + r * 3.0)], r * 0.09, "#5f7a34", around=4, steps=1)]


# --- lollipops, canes, trees ---

def lolly(name, colors, turns=1.35, arms=8):
    """A round one, 2 m across, its middle 4.3 m high; both sides."""
    r, high = 1.15, 4.2
    n, rings_ = 24, 6
    parts = [dye(stick((0, 0, -0.3), (0, 0, high - r + 0.1), 0.10, "#fffaf2", around=6), lambda p, n_, c: mix(c, "#e4b9cf", 0.4 * max(0.0, n_.x)))]
    for s in (-1, 1):
        for kind in range(len(colors)):
            v, f, at = [], [], {}
            for j in range(rings_):
                for k in range(n):
                    if (k * arms // n) % len(colors) != kind:
                        continue
                    face = []
                    for jj, kk in ((j, k), (j, k + 1), (j + 1, k + 1), (j + 1, k)):
                        key = (jj, kk)
                        if key not in at:
                            q = jj / rings_
                            a = TAU * kk / n + turns * TAU * q ** 0.8 * 0.5
                            at[key] = len(v)
                            v.append((r * q * math.cos(a), s * 0.26 * (1 - q ** 3), high + r * q * math.sin(a)))
                        face.append(at[key])
                    f.append(face[1:] if j == 0 else face)
            parts.append(dye(facing(mesh_of("swirl", v, f, look(colors[kind])), (0, s, 0)), lambda p, n_, c: mix(mix(c, "#ffffff", 0.55 * smooth(0.55, 0.95, float(np.dot((p.x / r, (p.z - high) / r), (-0.6, 0.75)))) * 0.6), DUSK, 0.25 * smooth(0.0, -1.0, (p.z - high) / r))))
    # a bow of ribbon
    for s in (-1, 1):
        parts.append(sweet(blob("bow", (0.34, 0.12, 0.20), (s * 0.30, -0.12, high - r - 0.18), look(colors[0]), rot=(0, s * 0.35, 0), around=8, rings=5), high - 2, high))
    parts.append(foot(0.55, h=0.25))
    made(name, parts)


def cane(name, colors):
    """3.6 m high, its hook to +X."""
    pts = [(0, 0, -0.3), (0, 0, 2.7)] + [(0.62 * (1 - math.cos(a)), 0, 2.7 + 0.62 * math.sin(a)) for a in np.linspace(0, math.pi, 7)[1:]] + [(1.24, 0, 2.3)]
    made(name, [place(candy(pts, 0.21, around=8, rows=26, colors=colors), turn=(0, -0.08, 0)), foot(0.6, h=0.22)])


def cotton(name, colors, seed):
    """A tree of candy floss, 3.8 m high."""
    light, main, dark = colors
    rnd = random.Random(seed)
    parts = [dye(stick((0, 0, -0.3), (0, 0, 1.3), 0.16, "#fff6ee", around=7, end=0.13), lambda p, n, c: mix(c, "#ee3f55", 0.85 * (math.sin(math.atan2(p.y, p.x) + p.z * 7) > 0.3))), foot(0.6, h=0.2)]
    for z, r, q, n in ((1.45, 0.70, 0.70, 5), (2.15, 0.58, 0.72, 4), (2.85, 0.26, 0.60, 3)):
        for k in range(n):
            a = TAU * k / n + z * 3
            s = q * rnd.uniform(0.9, 1.12)
            parts.append(ball((r * math.cos(a), r * math.sin(a), z + rnd.uniform(-0.08, 0.08)), (s, s, s * 0.80), main, around=7, rings=4))
    parts.append(rope([(0, 0, 3.0), (0.05, 0, 3.4), (0.20, 0, 3.68), (0.42, 0, 3.70)], [0.42, 0.28, 0.13, 0.02], main, around=7, steps=1))
    for o in parts[2:]:
        dye(o, lambda p, n, c: mix(mix(c, dark, 0.75 * max(0.0, 0.30 - n.z)), light, 0.85 * max(0.0, n.z) * (0.62 + 0.38 * math.sin(5 * p.z + 3 * math.atan2(p.y, p.x)))))
    made(name, parts)


def gumdrops():
    parts = []
    for x, y, r, c in ((0, 0, 0.62, "#59cf7c"), (1.05, -0.35, 0.44, "#ffc23f"), (-0.85, -0.45, 0.40, "#ff6f91"), (0.55, 0.75, 0.42, "#8c7df0")):
        parts.append(gumdrop(x, -y, r, c, 1.2, h=-0.04, around=9))
    made("Gumdrops", parts + [foot(1.4, h=0.10)])
    parts = []
    for x, y, h, r, c in ((-0.55, 0.1, 0, 0.52, LILAC), (0.52, 0.2, 0, 0.52, LEMON), (0.0, 0.1, 0.78, 0.50, MINT), (0.75, -0.75, 0, 0.40, "#ffc2d6")):
        parts.append(marshmallow(x, -y, h, r, 0.80 if r > 0.45 else 0.62, c))
    for s in (-1, 1):  # a big peppermint leans on them
        n = 12
        for kind, c in enumerate(RED_WHITE):
            v = [(0, s * 0.16, 0)] + [(0.46 * q * math.cos(TAU * (k + 0.8 * q) / n), s * (0.15 if q < 0.9 else 0.03), 0.46 * q * math.sin(TAU * (k + 0.8 * q) / n)) for q in (0.5, 1.0) for k in range(n)]
            f = [t for k in range(kind, n, 2) for t in ((0, 1 + k, 1 + (k + 1) % n), (1 + k, 1 + n + k, 1 + n + (k + 1) % n, 1 + (k + 1) % n))]
            parts.append(place(sweet(facing(mesh_of("mint", v, f, look(c)), (0, s, 0)), -1, 0), (-0.72, -0.62, 0.44), (-0.3, 0, 0.35)))
    made("Marshmallows", parts + [foot(1.4, h=0.10)])


# --- what is baked ---

def cupcake(name, paper, cream, light):
    """3 m high."""
    n = 20
    parts = [dye(facing(sheet("paper", lambda u, v: ((0.92 + 0.42 * v) * (1 + 0.05 * (-1) ** round(u * n)) * math.cos(TAU * u), (0.92 + 0.42 * v) * (1 + 0.05 * (-1) ** round(u * n)) * math.sin(TAU * u), -0.2 + 1.35 * v), n, 1, look(paper), closed=True, flat=True), (0, 0, -1)),
                 lambda p, n_, c: mix(c, DUSK, 0.40 * (1 - smooth(-0.2, 1.0, p.z)) + 0.15 * (math.sin(math.atan2(p.y, p.x) * 10) > 0)))]
    parts.append(sweet(turned([(1.30, 1.02), (1.45, 1.18), (1.34, 1.35)], (0, 0, 0), "#e7ab6b", around=16, sharp=180)))
    r = [(1.36, 1.25), (1.42, 1.50), (1.02, 1.80), (1.08, 2.00), (0.68, 2.26), (0.72, 2.44), (0.34, 2.66), (0.12, 2.86)]

    def swirl(u, v):
        k = min(int(v * 7), 6)
        t = v * 7 - k
        q = r[k][0] * (1 - t) + r[k + 1][0] * t
        z = r[k][1] * (1 - t) + r[k + 1][1] * t
        return (q * math.cos(TAU * u), q * math.sin(TAU * u), z + 0.10 * math.sin(TAU * u) * (v < 0.95))
    o = facing(sheet("cream", swirl, 16, 7, look(cream), closed=True), (0, 0, 1))
    parts.append(dye(o, lambda p, n_, c: mix(mix(c, light, 0.9 * max(0.0, n_.z)), DUSK, 0.45 * max(0.0, 0.05 - n_.z))))

    def spot(rnd):
        a, v = rnd.uniform(0, TAU), rnd.choice((0.14, 0.42, 0.70))
        q = np.array(swirl(a / TAU, v + 0.05))
        return q * (1.02, 1.02, 1.0) + (0, 0, 0.03), (q[0], q[1], 0.9)
    parts += dots(22, spot, 0.26, 4) + cherry((0, 0, 2.78), 0.27) + [foot(1.5, h=0.25)]
    made(name, parts)


def cake():
    """A great cake like a hill: 11 m wide, 9 m high, candles on top; chocolate runs down in front. For the sea and the far bank."""
    parts = []
    z = -0.8
    for i, (r, h, c, ice) in enumerate(((5.2, 3.4, "#f6cd86", "#ffd3e4"), (3.7, 2.7, "#a8664a", ICING), (2.2, 2.2, "#f6cd86", PINK))):
        for k, (a, b, q, w) in enumerate(((0.0, 0.42, c, 1.0), (0.42, 0.56, "#fff3e6" if i != 1 else "#ffb7cf", 1.015), (0.56, 1.0, c, 1.0))):
            o = facing(sheet("cake", lambda u, v: (r * w * math.cos(TAU * u), r * w * math.sin(TAU * u), z + h * (a + (b - a) * v)), 18, 1, look(q), closed=True), (0, -1, 0))
            parts.append(sweet(o, z, z + h, 0.35))
        parts.append(icing((0, 0, z + h), r * 1.02, h * 0.36, ice, i, 22, 0.10, 6))
        n = (14, 10, 6)[i]
        for k in range(n):  # little heaps of cream round every floor
            a = TAU * (k + 0.5) / n
            c2 = (ICING, "#fff3a8", ICING)[i] if k % 2 else (ROSE, "#ff8fb8", LEMON)[i]
            parts.append(sweet(turned([(0.40, 0.0), (0.46, 0.18), (0.20, 0.50), (0.02, 0.68)], (r * 0.88 * math.cos(a), r * 0.88 * math.sin(a), z + h + 0.05), c2, around=6, sharp=180), z + h - 1, z + h + 0.6))
        z += h
    for k, c in enumerate((SKY, LEMON, MINT, LILAC, "#ffb0c8")):
        a = TAU * k / 5 + 0.3
        x, y = 1.1 * math.cos(a), 1.1 * math.sin(a)
        parts += [stick((x, y, z), (x, y, z + 1.25), 0.13, c, around=6), dye(turned([(0.03, 0.0), (0.15, 0.18), (0.10, 0.38), (0.01, 0.62)], (x, y, z + 1.28), "#ffc93a", "glow", around=6, sharp=180), lambda p, n, q: mix(q, "#ff7a2e", 0.7 * smooth(z + 1.65, z + 1.3, p.z)))]
    # the chocolate river: it falls over the edges in front
    path = [(-0.3, -1.9, 7.62), (-0.3, -2.42, 7.4), (-0.4, -2.5, 5.45), (-0.2, -3.6, 5.42), (-0.1, -3.95, 5.2), (0.0, -4.0, 2.75), (0.3, -5.1, 2.72), (0.4, -5.52, 2.4), (0.4, -5.6, -0.9)]
    wide = [0.35, 0.5, 0.55, 0.75, 0.8, 0.85, 1.1, 1.15, 1.3]
    v = [(p[0] + s * w, p[1] - (0.10 if s == 0 else 0), p[2] + (0.08 if s == 0 else 0)) for p, w in zip(path, wide) for s in (-1, 0, 1)]
    f = [(3 * i + k, 3 * i + k + 1, 3 * i + k + 4, 3 * i + k + 3) for i in range(8) for k in (0, 1)]
    o = facing(mesh_of("river", v, f, look(COCOA)), (0, -1, 0.3))
    parts.append(dye(o, lambda p, n, c: mix(c, "#c98a5e", 0.55 * (abs(p.x) < 0.45) * (0.5 + 0.5 * math.sin(5 * p.z)))))
    for x, y, r in ((-0.6, -5.8, 0.6), (0.5, -6.0, 0.8), (1.5, -5.7, 0.55)):
        parts.append(ball((x, y, -0.75), (r, r * 0.7, r * 0.5), "#c98a5e", around=8, rings=5))
    made("Cake", parts)


def house():
    """A gingerbread house, 4 m high, its door to -Y."""
    w, d, h = 1.7, 1.5, 2.1
    walls = [(-w, -0.2), (w, -0.2), (w, h), (0, h + 1.5), (-w, h)]
    parts = [dye(slab(walls, -d, d, GINGER), lambda p, n, c: mix(mix(c, GINGER_DARK, 0.4 * (1 - smooth(-0.2, 2.2, p.z)) + 0.2 * abs(n.x)), GINGER_LIGHT, 0.4 * smooth(1.5, 3.4, p.z)))]
    for s in (-1, 1):
        roof = [(s * 0.0, h + 1.72), (s * (w + 0.45), h - 0.32), (s * (w + 0.45), h - 0.02), (s * 0.0, h + 2.05)]
        parts.append(dye(slab(roof, -d - 0.35, d + 0.35, "#ffd3e4"), lambda p, n, c: mix(c, "#ffffff", 0.45 * max(0.0, n.z))))
        for k in range(3):
            for j, y in enumerate((-1.0, 0.0, 1.0)):
                t = 0.22 + 0.28 * k
                x, z = s * (w + 0.45) * t, h + 2.05 - 2.07 * t
                parts.append(sweet(ball((x, y + 0.3 * (k % 2), z), (0.22, 0.24, 0.20), ("#59cf7c", CHERRY, LEMON, "#5cb8ea", LILAC)[(k * 3 + j) % 5], around=7, rings=4), 1, 3))
        # icing under the edge, a cane at each corner
        n = 6
        x0, z0 = 0.0, h + 1.80
        v = []
        for i in range(n * 2 + 1):
            t = i / (n * 2)
            x, z = s * (w + 0.45) * t, h + 1.90 - 2.05 * t
            v += [(x, -d - 0.38, z + 0.14), (x, -d - 0.40, z - (0.16 + 0.22 * abs(math.sin(math.pi * i / 2 + 0.4))))]
        parts.append(dye(facing(mesh_of("edge", v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n * 2)], look(ICING)), (0, -1, 0))))
        parts.append(candy([(s * w, -d - 0.05, -0.2), (s * w, -d - 0.05, h - 0.1)], 0.15, around=6, rows=12, colors=RED_WHITE, wide=3))
        parts += [box((s * 1.02, -d, 1.35), (0.66, 0.12, 0.66), ICING, bevel=0), dye(box((s * 1.02, -d - 0.02, 1.35), (0.50, 0.12, 0.50), "#ffe08a", "glow", bevel=0)), box((s * 1.02, -d - 0.05, 1.35), (0.06, 0.10, 0.6), ICING, bevel=0), box((s * 1.02, -d - 0.05, 1.35), (0.6, 0.10, 0.06), ICING, bevel=0)]
    door = [(-0.42, 0), (0.42, 0)] + [(0.42 * math.cos(a), 1.05 + 0.42 * math.sin(a)) for a in np.linspace(0, math.pi, 6)]
    parts += [slab(door, -d - 0.08, -d + 0.05, COCOA), candy([(-0.52, -d - 0.05, 0), (-0.52, -d - 0.05, 1.05)] + [(-0.52 * math.cos(a), -d - 0.05, 1.05 + 0.52 * math.sin(a)) for a in np.linspace(0, math.pi, 6)[1:]] + [(0.52, -d - 0.05, 0)], 0.09, around=6, rows=18, colors=RED_WHITE, wide=1), ball((0.25, -d - 0.12, 0.8), 0.06, LEMON, around=6, rings=4)]
    heart = [(0, -0.30), (0.30, 0.02), (0.28, 0.20), (0.14, 0.26), (0, 0.14), (-0.14, 0.26), (-0.28, 0.20), (-0.30, 0.02)]
    parts.append(slab([(x * 1.3, z * 1.3 + h + 0.55) for x, z in heart], -d - 0.08, -d + 0.02, ROSE))
    parts += [box((0.95, 0.5, h + 1.5), (0.5, 0.5, 1.3), GINGER_DARK, bevel=0), icing((0.95, 0.5, h + 2.15), 0.40, 0.25, ICING, 2, 10, 0.10)]
    parts += [foot(2.4, h=0.25)]
    made("House", parts)


def donut():
    """Rolls about, 3.1 m high, its hole to -Y; the origin is in the middle."""
    n, m = 20, 10
    R, r = 1.05, 0.52

    def at(u, v, k=1.0, lift=1.45):
        a, b = TAU * u, TAU * v
        return ((R + r * k * math.cos(b)) * math.cos(a), r * k * 0.95 * math.sin(b), lift + (R + r * k * math.cos(b)) * math.sin(a))
    def torus(k, v0, v1, rows, color, wave=0.0):
        v, f = [], []
        for j in range(rows + 1):
            for i in range(n):
                t = v0 + (v1 - v0) * j / rows
                if wave and j in (0, rows):
                    t += wave * math.sin(5 * TAU * i / n) * (1 if j else -1)
                v.append(at(i / n, t, k))
        f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(rows) for i in range(n)]
        o = mesh_of("ring", v, f, look(color))
        good = sum(np.dot(p.normal, np.array(p.center) - np.array(((p.center[0]) / max(1e-6, math.hypot(p.center[0], p.center[2] - 1.45)) * R, 0, 1.45 + (p.center[2] - 1.45) / max(1e-6, math.hypot(p.center[0], p.center[2] - 1.45)) * R))) for p in o.data.polygons)
        if good < 0:
            o.data.flip_normals()
        return o
    parts = [sweet(torus(1.0, 0.0, 1.0, m, "#e7ab6b"), 0, 2)]
    parts.append(dye(torus(1.07, 0.52, 0.98, 6, "#ff8fbd", 0.03), lambda p, n_, c: mix(mix(c, "#ffffff", 0.40 * max(0.0, n_.z) + 0.15 * max(0.0, -n_.y)), DUSK, 0.25 * max(0.0, -n_.z))))

    def spot(rnd):
        u, v = rnd.uniform(0, 1), rnd.uniform(0.62, 0.88)
        p, q = np.array(at(u, v, 1.09)), np.array(at(u, v, 1.3))
        return p, q - p
    parts += dots(34, spot, 0.24, 6)
    made("Donut", [place(o, (0, 0, -1.45)) for o in parts])


def biscuit():
    """Floating biscuits with icing, instead of icebergs; the milk is at z = 0."""
    parts = []
    for i, (x, y, r, h, c) in enumerate(((0, 0, 3.6, 1.7, "#ffe0ec"), (3.9, 0.9, 2.3, 1.1, MINT), (-3.9, 0.2, 2.1, 0.9, ICING))):
        o = turned([(r * 0.95, -0.8), (r, h * 0.3), (r * 0.94, h)], (x, y, 0), GINGER_LIGHT, around=14, sharp=180)
        parts.append(dye(o, lambda p, n, q: mix(mix(q, GINGER_DARK, 0.45 * (1 - smooth(-0.6, h, p.z))), "#f3c98a", 0.5 * (math.sin(9 * math.atan2(p.y - y, p.x - x)) > 0) * max(0.0, 1 - abs(n.z)))))
        parts.append(icing((x, y, h), r * 0.96, h * 0.38, c, i, 14, 0.12))
        parts += dots(7, around_on(0.4, r * 0.85, h + 0.13, x, y), 0.42, i)
    parts += cherry((0.4, 0.2, 1.75), 0.7) + [gumdrop(-1.6, 0.9, 0.7, "#59cf7c", 1.2, h=1.75, around=9), gumdrop(1.7, 0.8, 0.55, "#8c7df0", 1.2, h=1.75, around=7)]
    made("Iceberg", parts)


def ice_cream():
    """A mountain of scoops in a waffle bowl, 12 m high; it stands in the milk."""
    parts = []
    n = 18
    o = facing(sheet("bowl", lambda u, v: ((3.6 + 1.6 * v) * math.cos(TAU * u), (3.6 + 1.6 * v) * math.sin(TAU * u), -1 + 4.2 * v), n, 4, look(WAFER), closed=True, flat=True), (0, 0, -1))
    parts.append(dye(o, lambda p, m, c: mix(c, WAFER_DARK, 0.75 * ((round((p.z + 1) / 1.05) + round(math.atan2(p.y, p.x) / TAU * n)) % 2) * 0.8)))
    parts.append(rope([(5.2 * math.cos(a), 5.2 * math.sin(a), 3.2) for a in np.arange(14) * TAU / 14], 0.28, "#f3c98a", around=5, steps=1, closed=True))
    for i, (x, y, z, r, c) in enumerate(((-2.3, -0.8, 4.0, 3.0, "#ffb3cf"), (2.3, -0.6, 4.0, 3.0, "#fff1c4"), (0, 1.8, 4.2, 3.0, "#b9d8ff"), (0, -0.2, 7.6, 3.1, "#b4efd6"))):
        o = blob("scoop", (r, r, r * 0.92), (x, y, z), look(c), around=14, rings=8)
        parts.append(dye(o, lambda p, m, q: mix(mix(q, "#ffffff", 0.45 * max(0.0, m.z)), DUSK, 0.32 * max(0.0, 0.1 - m.z) + 0.10 * (math.sin(3 * p.x) * math.sin(3.3 * p.y) * math.sin(2.7 * p.z) > 0.2))))
    parts.append(icing((0, -0.2, 10.0), 2.0, 1.7, COCOA, 3, 18, 0.65))
    parts += dots(16, lambda rnd: (lambda a, q: ((q * math.cos(a), -0.2 + q * math.sin(a), 10.62), (0, 0, 1)))(rnd.uniform(0, TAU), rnd.uniform(0.3, 1.2)), 0.5, 3) + cherry((0, -0.2, 10.5), 0.9)
    parts += [place(box((0, 0, 0), (0.9, 0.25, 4.4), WAFER, bevel=0), (2.6, 1.2, 9.2), (0.1, 0.35, 0.2)), candy([(-1.8, 1.6, 7.5), (-3.4, 1.9, 12.4)], 0.28, around=6, rows=12, colors=RED_WHITE, wide=3)]
    made("IceCream", parts)


# --- somebody ---

def bear(name, color, light, dark):
    """A gummy bear that dances, 1.7 m high; feet at z = 0."""
    parts = [blob("belly", (0.52, 0.42, 0.56), (0, 0, 0.62), look(color), around=12, rings=7), blob("head", (0.42, 0.38, 0.38), (0, -0.02, 1.32), look(color), around=12, rings=8), blob("nose", (0.17, 0.13, 0.13), (0, -0.37, 1.25), look(light), around=9, rings=6)]
    for s in (-1, 1):
        parts += [blob("ear", (0.15, 0.10, 0.15), (s * 0.29, 0, 1.64), look(color), around=8, rings=5), blob("ear", (0.08, 0.05, 0.08), (s * 0.29, -0.08, 1.64), look(light), around=7, rings=4),
                  blob("arm", (0.16, 0.17, 0.32), (s * 0.55, -0.12, 0.98), look(color), rot=(0, s * 0.75, 0), around=7, rings=5), blob("leg", (0.20, 0.30, 0.18), (s * 0.27, -0.24, 0.14), look(color), around=8, rings=5)]
    out = [dye(o, lambda p, n, c: mix(mix(mix(c, light, 0.55 * max(0.0, n.z) + 0.25 * smooth(0.5, 1.0, -n.y)), dark, 0.55 * max(0.0, 0.1 - n.z)), "#ffffff", 0.85 * smooth(0.90, 0.99, float(np.dot(n, (-0.45, -0.52, 0.73)))))) for o in parts]
    for s in (-1, 1):
        out += [ball((s * 0.155, -0.355, 1.40), (0.05, 0.03, 0.065), "#33202e", around=7, rings=5), ball((s * 0.155 - 0.015, -0.385, 1.425), 0.017, "#ffffff", around=5, rings=3)]
    out += [ball((0, -0.50, 1.29), (0.055, 0.03, 0.04), "#33202e", around=7, rings=4), rope([(-0.09, -0.475, 1.19), (0, -0.495, 1.15), (0.09, -0.475, 1.19)], 0.014, "#33202e", around=3, steps=2)]
    made(name, out)


def snowman():
    """Marshmallows on top of each other with a chocolate hat and a peppermint scarf: do not run into him. 1.7 m high."""
    parts = []
    for r, z0, z1 in ((0.62, -0.05, 0.72), (0.43, 0.72, 1.30)):
        b = r * 0.24
        o = turned([(r * 0.70, z0), (r * 0.96, z0 + b * 0.4), (r * 1.02, z0 + b * 1.4), (r * 1.02, z1 - b * 1.4), (r * 0.94, z1 - b * 0.3), (r * 0.6, z1)], (0, 0, 0), "#fffdfb", around=16, sharp=180)
        parts.append(dye(o, lambda p, n, c: mix(c, "#b79ad0", 0.45 * max(0.0, 0.35 - n.z) * (0.45 + abs(n.x)))))
    m = 14  # he has been dipped in chocolate
    v = [(q * math.cos(TAU * k / m), q * math.sin(TAU * k / m), z + e * 0.09 * math.sin(3 * TAU * k / m + 0.6)) for q, z, e in ((0.655, -0.05, 0), (0.675, 0.18, 0), (0.62, 0.32, 1)) for k in range(m)]
    o = mesh_of("dip", v, shapes._outwards(v, [[j * m + k, j * m + (k + 1) % m, (j + 1) * m + (k + 1) % m, (j + 1) * m + k] for j in range(2) for k in range(m)]), look(COCOA))
    parts.append(dye(o, lambda p, n, c: mix(c, "#b06c48", 0.6 * smooth(0.5, 1.0, float(np.dot(n, (-0.6, -0.7, 0.3)))))))
    # a hat of chocolate, the icing runs from it
    parts += [dye(turned([(0.50, 1.29), (0.52, 1.33), (0.38, 1.38), (0.35, 1.68), (0.29, 1.73)], (0, 0, 0), COCOA, around=14, sharp=60), lambda p, n, c: mix(c, "#b06c48", 0.5 * max(0.0, n.z) + 0.35 * smooth(0.6, 1.0, -n.x)))]
    parts += [turned([(0.395, 1.39), (0.41, 1.45), (0.38, 1.51)], (0, 0, 0), ROSE, around=14, sharp=180)] + cherry((0.0, 0, 1.70), 0.11)
    n = 14
    for k in range(n):  # the scarf: red and white pieces
        a0, a1 = TAU * k / n, TAU * (k + 1) / n
        v = [(q * math.cos(a), q * math.sin(a), z) for q, z in ((0.44, 0.83), (0.54, 0.75), (0.44, 0.66)) for a in (a0, a1)]
        parts.append(dye(facing(mesh_of("scarf", v, [(0, 1, 3, 2), (2, 3, 5, 4)], look(RED_WHITE[k % 2])), (math.cos(a0), math.sin(a0), 0))))
    for i in range(3):
        parts.append(box((0.26, -0.56 - 0.02 * i, 0.60 - 0.13 * i), (0.19, 0.07, 0.13), RED_WHITE[(i + 1) % 2], bevel=0, turn=(0, -0.12, 0)))
    for s in (-1, 1):
        parts += [ball((s * 0.155, -0.425, 1.10), (0.055, 0.03, 0.075), "#3a2018", around=8, rings=5), ball((s * 0.155 - 0.016, -0.452, 1.125), 0.018, "#ffffff", around=5, rings=3), ball((s * 0.27, -0.36, 0.98), (0.065, 0.03, 0.042), "#ff9fbe", around=7, rings=4),
                  rope([(s * 0.55, 0, 0.45), (s * 0.82, -0.05, 0.68), (s * 0.88, -0.05, 0.98)], 0.055, COCOA, around=5, steps=2), stick((s * 0.84, -0.05, 0.78), (s * 1.0, -0.05, 0.92), 0.035, COCOA, around=5)]
    parts += [dye(blob("nose", (0.07, 0.19, 0.07), (0, -0.58, 1.03), look("#ff8a2e"), taper=0.9, around=7, rings=5)), rope([(-0.13, -0.425, 0.93), (0.0, -0.445, 0.89), (0.13, -0.425, 0.93)], 0.018, "#3a2018", around=3, steps=2)]
    for z in (0.44, 0.60):
        parts.append(ball((0, -0.63, z), (0.06, 0.03, 0.06), "#59cf7c" if z < 0.5 else "#5cb8ea", around=7, rings=4))
    for i in range(5):
        a = TAU * i / 5 + 0.3
        parts.append(sweet(ball((0.62 * math.cos(a), 0.58 * math.sin(a), 0.03), (0.27, 0.23, 0.13), COCOA, around=7, rings=3), 0, 0.2))
    made("Snowman", parts)


# --- by the way ---

def posts():
    parts = [candy([(0, 0, -0.25), (0, 0, 0.90)], 0.14, around=8, rows=7, colors=RED_WHITE), dye(ball((0, 0, 0.90), (0.19, 0.19, 0.11), ICING, around=6, rings=4))]
    parts.append(turned([(0.135, 0.56), (0.185, 0.63), (0.135, 0.70)], (0, 0, 0), ROSE, around=6, sharp=180))
    made("Post", parts)
    o = rope([(0, t, 0.63 - 0.96 * t * (1 - t)) for t in np.linspace(0, 1, 7)], 0.055, "#d8327a", around=4, steps=1)
    made("Rope", [dye(o, lambda p, n, c: mix(c, "#ff9cc8", 0.6 * max(0.0, n.z)))])


def crumbs():
    """Sprinkles that lie on the icing of the bank (big) and on the ice (Sprinkles: thin, pale): 2.4 m wide, flat."""
    def flat(r):
        return lambda rnd: ((rnd.uniform(-r, r), rnd.uniform(-r, r), 0.0), (0, 0, 1))
    made("Crumbs", dots(16, flat(1.5), 0.27, 11))
    parts = []
    rnd = random.Random(5)
    for k in range(7):
        x, y, a = rnd.uniform(-0.5, 0.5), rnd.uniform(-1.6, 1.6), rnd.uniform(0, math.pi)
        d, s = np.array((math.cos(a), math.sin(a), 0)) * 0.085, np.array((-math.sin(a), math.cos(a), 0)) * 0.018
        parts.append(dye(facing(mesh_of("dot", [tuple(np.array((x, y, 0)) + q) for q in (-d - s, d - s, d + s, -d + s)], [(0, 1, 2, 3)], look(("#ffffff", "#ff6fa8", "#fff2b0", "#c9a4f5")[k % 4])), (0, 0, 1))))
    made("Sprinkles", parts)
    # a pond of chocolate with marshmallows
    def pond(u, v):
        a = TAU * u
        k = 1 + 0.14 * math.sin(3 * a + 1) + 0.07 * math.sin(5 * a)
        q, z = ((2.6, -0.35), (2.1, 0.34), (1.75, 0.38), (1.6, 0.28), (0.9, 0.28), (0.0, 0.28))[round(v * 5)]
        return (q * k * math.cos(a), q * k * 0.72 * math.sin(a), z)
    o = facing(sheet("pond", pond, 20, 5, look(COCOA), closed=True), (0, 0, 1))
    parts = [dye(o, lambda p, n, c: mix(c, "#8f5236", 0.5 + 0.5 * math.sin(2.6 * math.hypot(p.x, p.y / 0.72) * 2)) if 0 < p.z < 0.3 else mix("#fff3f8", "#c98a5e", 0.35))]
    for x, y, c in ((0.5, 0.2, "#fff8f2"), (-0.7, -0.15, "#ffd3e2"), (0.0, -0.55, "#fff8f2")):
        parts.append(marshmallow(x, -y, 0.2, 0.24, 0.26, c, 0.2))
    parts.append(place(candy([(0, 0, -0.2), (0, 0, 1.5)], 0.10, around=6, rows=12, colors=RED_WHITE, wide=3), (-0.3, 0.4, 0), (0.25, 0.35, 0)))
    made("Puddle", parts)


def arch():
    """The gate: two fat canes that meet above a wafer with a sweet in the middle. Feet 4 m from the middle."""
    parts = []
    for s in (-1, 1):
        pts = [(s * 4.0, 0, -0.5), (s * 4.0, 0, 3.0)] + [(s * (2.55 + 1.45 * math.cos(a)), 0, 3.0 + 1.6 * math.sin(a)) for a in np.linspace(0, math.pi * 0.94, 9)[1:]]
        parts.append(candy(pts, 0.44, around=12, rows=20, colors=RED_WHITE, wide=3))
        parts += [gumdrop(s * 4.9, 0.55, 0.62, "#59cf7c" if s > 0 else "#8c7df0", 1.2, around=10), gumdrop(s * 3.75, 0.85, 0.40, "#ffc23f", 1.2, around=9)]
        parts += [foot(1.3, (s * 4.2, 0), 0.4)]
        parts.append(sweet(rope([(s * 4.0 + 0.50 * math.cos(a), 0.50 * math.sin(a), 1.7) for a in np.arange(10) * TAU / 10], 0.13, ROSE, around=5, steps=1, closed=True), 1, 2))
        for k in (-1, 1):
            parts.append(sweet(blob("bow", (0.42, 0.14, 0.26), (s * 4.0 + k * 0.38, -0.56, 1.72), look(ROSE), rot=(0, k * 0.35, 0), around=9, rings=6), 1, 2))
        parts.append(sweet(ball((s * 4.0, -0.60, 1.7), 0.17, "#ff9cc8", around=8, rings=5), 1, 2))
    board = box((0, -0.05, 5.05), (7.6, 0.42, 1.0), WAFER, bevel=0.05, segments=1, edge=WAFER_DARK)
    parts.append(board)
    for k in range(-11, 12, 2):  # the net of the waffle iron
        for d in (-1, 1):
            x = k * 0.31
            if abs(x + d * 0.42) < 3.7 and abs(x - d * 0.42) < 3.7:
                v = [(x - d * 0.42 - 0.03, -0.275, 4.62), (x - d * 0.42 + 0.03, -0.275, 4.62), (x + d * 0.42 + 0.03, -0.275, 5.48), (x + d * 0.42 - 0.03, -0.275, 5.48)]
                parts.append(dye(facing(mesh_of("net", v, [(0, 1, 2, 3)], look(WAFER_DARK)), (0, -1, 0))))
    # icing on the board
    n = 22
    for side in (-1, 1):
        v = []
        for i in range(n + 1):
            x = -3.95 + 7.9 * i / n
            drop = 0.20 + 0.26 * abs(math.sin(i * 1.2 + 0.5)) * (1 if i % 5 else 1.4)
            v += [(x, -0.05, 5.86), (x, -0.05 + side * 0.24, 5.76), (x, -0.05 + side * 0.31, 5.56), (x, -0.05 + side * 0.27, 5.52 - drop)]
        o = facing(mesh_of("icing", v, [(4 * i + k, 4 * i + k + 1, 4 * i + k + 5, 4 * i + k + 4) for i in range(n) for k in range(3)], look(ICING)), (0, side, 0.3))
        parts.append(dye(o, lambda p, m, c: mix(c, DUSK, 0.30 * smooth(5.6, 5.1, p.z))))
    for i, x in enumerate((-3.1, -2.1, 2.1, 3.1)):
        parts.append(gumdrop(x, 0.05, 0.34, ("#ff6f91", "#5cb8ea", "#ffc23f", "#59cf7c")[i], 1.25, h=5.80, around=9))
    # the lollipop in the middle, and sweets hanging on ribbons
    for s in (-1, 1):
        for kind, c in enumerate((ROSE, "#fff6fa", "#ffd152")):
            v = [(0, s * 0.62 - 0.05, 5.55)]
            f = []
            for k in range(18):
                if k % 3 != kind:
                    continue
                b = len(v)
                for q, y in ((0.4, 0.60), (0.75, 0.52), (1.0, 0.36)):
                    for e in (0, 1):
                        a = TAU * (k + e) / 18 + 1.6 * q
                        v.append((1.30 * q * math.cos(a), s * y - 0.05, 5.55 + 1.30 * q * math.sin(a)))
                f += [(0, b, b + 1), (b, b + 2, b + 3, b + 1), (b + 2, b + 4, b + 5, b + 3)]
            parts.append(sweet(facing(mesh_of("swirl", v, f, look(c)), (0, s, 0)), 4, 6))
    parts.append(rope([(1.32 * math.cos(a), -0.05, 5.55 + 1.32 * math.sin(a)) for a in np.arange(20) * TAU / 20], 0.38, "#ff9cc8", around=5, steps=1, closed=True, up=(0, 1, 0)))
    for i, x in enumerate((-2.5, -1.65, 1.65, 2.5)):
        z = 3.95 - 0.25 * (i in (1, 2))
        c = ("#5cb8ea", ROSE, "#59cf7c", "#ffc23f")[i]
        parts += [stick((x, -0.1, 4.6), (x, -0.1, z + 0.2), 0.03, ROSE, around=4), sweet(ball((x, -0.1, z), (0.25, 0.22, 0.25), c, around=9, rings=6), 3.5, 4.5)]
        for s in (-1, 1):
            parts.append(sweet(stick((x + s * 0.2, -0.1, z), (x + s * 0.48, -0.1, z), 0.05, c, around=6, end=0.17), 3.5, 4.5))
    made("Arch", parts)


def far():
    """The horizon: pale hills of ice cream and lollipops, flat colours with the haze painted on; a cloud of candy floss."""
    parts = []
    for x, y, r, h, c in ((0, 0, 24, 17, "#ffc4dc"), (-24, 1, 17, 11, "#d5c6fa"), (23, 1, 18, 12, "#c4ecea"), (10, -1, 11, 6, "#fff0c4")):
        o = facing(sheet("hill", lambda u, v: (x + r * math.cos(math.pi * u) * math.cos(math.pi / 2 * v), y, -3 + (h + 3) * math.sin(math.pi / 2 * v)), 12, 4, look(c, "glow")), (0, -1, 0))
        o2 = facing(sheet("cap", lambda u, v: (x + r * math.cos(math.pi * u) * math.cos(math.pi / 2 * (0.42 + 0.58 * v)), y - 0.2, -3 + (h + 3) * math.sin(math.pi / 2 * (0.42 + 0.58 * v)) - (1.2 * abs(math.sin(5 * math.pi * u)) if v == 0 else 0)), 20, 3, look("#fff6fa", "glow")), (0, -1, 0))
        parts += [dye(o, lambda p, n, q: mix("#ffe3ee", q, smooth(-2, h * 0.5, p.z))), dye(o2)]
    for x, z, r, c in ((-12, 22, 4.6, "#ff9fc4"), (15, 20, 4.0, "#a9b8f7"), (33, 14, 3.0, "#ffb3b8"), (-35, 15, 3.4, "#9fdfd0")):
        parts.append(dye(slab([(x - 0.35, 0), (x + 0.35, 0), (x + 0.35, z), (x - 0.35, z)], 0.5, 0.6, "#fff6fa", "glow")))
        for k in range(16):
            a, b = TAU * k / 16, TAU * (k + 1) / 16
            v = [(x, 0.3, z), (x + r * 0.55 * math.cos(a), 0.3, z + r * 0.55 * math.sin(a)), (x + r * math.cos(a + 0.5), 0.3, z + r * math.sin(a + 0.5)), (x + r * math.cos(b + 0.5), 0.3, z + r * math.sin(b + 0.5)), (x + r * 0.55 * math.cos(b), 0.3, z + r * 0.55 * math.sin(b))]
            parts.append(dye(facing(mesh_of("swirl", v, [(0, 1, 2, 3, 4)], look((c, "#fff3f8")[k % 2], "glow")), (0, -1, 0))))
    made("FarSweets", parts)
    parts = []
    for x, z, r in ((0, 0, 9), (-9, -1.5, 6.5), (9.5, -1, 7), (-16, -3, 4), (17, -3, 4.5), (3, 4.5, 6)):
        parts.append(dye(blob("puff", (r, 2, r * 0.72), (x, 0, z), look("#fff8fc", "glow"), around=12, rings=8), lambda p, n, c: mix(c, "#ffb9d8", 0.85 * smooth(2.5, -4.5, p.z))))
    made("Cloud", parts)


shapes.reset()
lolly("Lolly", ("#ff5f8f", "#fff8f4", "#ffd152", "#fff8f4"))
lolly("LollyBlue", ("#43b7e8", "#fff8f4"))
lolly("LollyGreen", ("#8a6df0", "#fff2b8", "#5fd39a", "#fff2b8"))
cane("Cane", RED_WHITE)
cotton("Cotton", ("#fff0f7", "#ffb0d2", "#e07fb8"), 3)
cotton("CottonBlue", ("#f2faff", "#aedcfb", "#8f9fe6"), 4)
cupcake("Cupcake", "#7fd8e8", "#ff9cc4", "#ffd9e8")
cupcake("CupcakeCocoa", "#ff8fb4", "#8a4e34", "#c98a5e")
bear("BearGreen", "#4fce6a", "#b8f7a8", "#1f8a5a")
bear("BearRed", "#ff5a62", "#ffb8a0", "#b0204a")
bear("BearYellow", "#ffc22e", "#fff0a0", "#d9801e")
for thing in (gumdrops, cake, house, donut, biscuit, ice_cream, snowman, posts, crumbs, arch, far):
    thing()
slide_paint.ramp("#f2bd72", "#fff1e2", WAFER, WAFER_DARK, bump=lambda p, n, c: mix(c, "#ffffff", 0.9 * smooth(1.05, 1.28, abs(p.x))))
slide_paint.boost(COCOA, "#4a2450", "#6ff6ff", "#ffc93f")
slide_paint.merged([o.name for o in bpy.data.objects if o.name not in ("Boost", "FarSweets", "Cloud", "Cake", "House")])
slide_paint.merged(("Cake", "House"), ("paint_glow",))
shapes.export("slide/candy")
slide_paint.count()
