"""What stands and hangs in the workshop (kart_shop.py): shelves with wheels, paint, the red chest, tyres, tools, cups, tables, crates.
Everything is made at the origin, on the floor or on its shelf, looking to -Y, and put to its place by the picture docs/references/kart_workshop.jpg."""
import math

import numpy as np
from mathutils import Matrix

from kart_cars import TAU, smooth
from kart_wheels import WHEELS, grid, lit, lugs, many, spin, star, tile
from furniture_kit import ball, box, dye, look, mesh_of, mix, place, rope, slab, stick, turned
from kart_shop import FLOOR, on_floor, on_wall

WOOD, WOOD_LIGHT, WOOD_DARK = "#b0713f", "#d9a066", "#7a4626"
STEEL, STEEL_LIGHT, STEEL_DARK = "#98a3b1", "#dfe6ee", "#5b6572"
RED, RED_LIGHT, RED_DARK = "#d8322f", "#f4705f", "#8f1b26"


def shine(o, light, dark, much=0.45):
    return dye(o, lambda p, n, c: mix(mix(c, light, much * (max(0.0, n.z) + 0.55 * max(0.0, -n.x - n.y * 0.4))), dark, much * (max(0.0, -n.z) + 0.6 * max(0.0, n.x))))


def metal(o):
    return shine(o, STEEL_LIGHT, STEEL_DARK, 0.6)


def wood(at, size, turn=(0, 0, 0), color=WOOD, bevel=0.012):
    i = int(np.argmax(size))
    o = box((0, 0, 0), size, color, bevel=bevel, segments=1)
    seed = at[0] * 9 + at[2] * 5 + at[1] * 3
    j, k = [q for q in range(3) if q != i]
    dye(o, lambda p, n, c: mix(mix(c, WOOD_LIGHT, 0.60 * max(0.0, n.z) + 0.18 * max(0.0, math.sin(31 * p[j] + 17 * p[k] + seed))), WOOD_DARK, 0.45 * max(0.0, -n.z) + 0.30 * max(0.0, n.x) + 0.12 * max(0.0, math.sin(seed))))
    return place(o, at, turn)


def put(parts, at, turn=0.0, size=1.0):
    for o in parts:
        dye(o)
        o.data.transform(Matrix.Translation(tuple(at)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Scale(size, 4))
    return parts


# --- wheels ---

def changeable(which):
    """A wheel of the garage looking to -Y."""
    got = WHEELS[which]()
    parts = got[0] + got[1] if isinstance(got, tuple) else got
    for o in parts:
        dye(o)
        o.data.transform(Matrix.Rotation(-math.pi / 2, 4, "Z"))
    return parts


def tyre(rim=None, color="#343842", block="#4a505d", camo=False):
    """A tyre round the x axis; rim = the colour of its spokes, without it one looks through."""
    rows = [(-0.30, 0.60), (-0.36, 0.66), (-0.375, 0.82), (-0.29, 0.950), (0.29, 0.950), (0.375, 0.82), (0.36, 0.66), (0.30, 0.60), (0.0, 0.70)]
    rubber = lambda p, n, c: mix(mix(c, "#8a93a3", 0.28 * max(0.0, n.z) + 0.10 * max(0.0, n.x)), "#16181e", 0.5 * smooth(0.64, 0.58, math.hypot(p.y, p.z)))  # noqa: E731
    parts = [dye(spin(rows, 22, color, closed=True, sharp=60), rubber)]
    if camo:
        parts += [dye(spin([(-0.30, 0.955), (-0.24, 0.985), (0.24, 0.985), (0.30, 0.955)], 22, lambda j, k: ("#2f6b34", "#4f9440", "#86b64c")[(k * 7 + j * 3 + k // 3) % 3], sharp=60), rubber)]
        parts.append(lit(tile(star(0.62, 0.30), "#ffc93a", 0.10, 0.07, 0.04, x=0.26, sharp=5, rim="#b57a1c"), "#fff0a0"))
        parts.append(lit(spin([(0.24, 0.62), (0.20, 0.0)], 18, "#2c4a2c", face=1)))
    else:
        parts.append(dye(lugs(13, 0.950, 0.040, [(0.03, -0.25), (0.20, 0.10), (0.372, 0.30)], block, 0.80, 0.9), rubber))
    if rim:
        parts.append(lit(spin([(0.30, 0.61), (0.10, 0.55), (0.08, 0.0)], 18, ["#7c8798", "#2a2f39"], face=1)))
        for k in range(5):
            a = TAU * k / 5
            q = [(math.sin(a + d) * r, math.cos(a + d) * r) for d, r in ((-0.55, 0.12), (-0.16, 0.57), (0.16, 0.57), (0.55, 0.12))]
            parts.append(lit(tile(q, rim, 0.12, 0.02, 0.10, x=0.18, sharp=30, rim="#7d899a"), "#f4f8fc", much=0.3))
        parts.append(lit(spin([(0.28, 0.16), (0.33, 0.13), (0.335, 0.0)], 10, ["#7d899a", "#c9d2dd"], face=1)))
    return parts


def lying(parts):
    for o in parts:
        dye(o)
        o.data.transform(Matrix.Rotation(math.pi / 2, 4, "Y").inverted())
    return parts


# --- the shelf wall ---

def shelf(wide, deep=0.46):
    """The top of the board is z = 0, the wall is behind it at y = deep / 2."""
    parts = [wood((0, 0, -0.045), (wide, deep, 0.09))]
    for s in (-1, 1):
        x = s * wide * 0.36
        v = [(x + a, y, z) for a in (-0.05, 0.05) for y, z in ((-deep * 0.36, -0.09), (deep / 2, -0.09), (deep / 2, -0.40), (deep * 0.36, -0.40), (-deep * 0.36, -0.15))]
        f = [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[k, 5 + k, 5 + (k + 1) % 5, (k + 1) % 5] for k in range(5)]
        o = many("bracket", v, f, [WOOD] * 7, 20)
        o.data.update()
        middle = np.mean(np.array(v), axis=0)
        if sum(np.dot(np.array(p.normal), np.array(p.center) - middle) for p in o.data.polygons) < 0:
            o.data.flip_normals()
        parts.append(shine(o, WOOD_LIGHT, WOOD_DARK))
    return parts


def cup(color, light, dark, wide=1.0):
    """A cup for a winner, 0.55 m high."""
    prof = [(0.0, 0.0), (0.115, 0.0), (0.115, 0.045), (0.085, 0.055), (0.030, 0.10), (0.024, 0.17), (0.050, 0.195), (0.115, 0.235), (0.158, 0.31), (0.172, 0.42), (0.190, 0.435), (0.190, 0.455), (0.160, 0.455), (0.140, 0.36), (0.0, 0.33)]
    o = turned([(r * wide, h) for r, h in prof[1:]], (0, 0, 0), color, around=14, sharp=45)
    paint = lambda p, n, c: mix(mix(c, light, 0.7 * max(0.0, -n.x * 0.75 - n.y * 0.55 + n.z * 0.2)), dark, 0.55 * max(0.0, n.x * 0.8 - 0.1) + 0.5 * (p.z < 0.44) * (n.z > 0.1) * (math.hypot(p.x, p.y) < 0.16 * wide) * (p.z > 0.32))  # noqa: E731
    parts = [dye(o, paint)]
    for s in (-1, 1):
        parts.append(dye(rope([(s * 0.165 * wide, 0, 0.405), (s * 0.235 * wide, 0, 0.415), (s * 0.255 * wide, 0, 0.345), (s * 0.215 * wide, 0, 0.275), (s * 0.140 * wide, 0, 0.270)], 0.017, color, around=5, steps=2, up=(0, 1, 0)), paint))
    sign = tile(star(0.062, 0.027), "#ffe27a", 0.012, 0.012, 0.0, x=0.158 * wide, sharp=5, rim=dark)
    dye(sign)
    sign.data.transform(Matrix.Translation((0, 0, 0.36)) @ Matrix.Rotation(-math.pi / 2, 4, "Z"))
    return parts + [sign]


# --- paint ---

def bucket(color, light, dark, seed=0, r=0.20, high=0.40):
    """A tin with paint running down its outside."""
    around = 18
    tin = turned([(r * 0.95, 0.0), (r * 1.02, 0.008), (r * 1.02, 0.028), (r * 0.97, 0.034), (r * 0.97, high * 0.94), (r * 1.06, high * 0.95), (r * 1.06, high), (r * 0.95, high), (r * 0.93, high * 0.88), (0.0, high * 0.88)], (0, 0, 0), "#b8c2cd", around=around, sharp=35)

    def grey(p, n, c):
        if p.z < high * 0.9 and n.z > 0.5 and math.hypot(p.x, p.y) < r * 0.94:
            return mix(color, light, 0.35 * max(0.0, -p.x / r))
        a = math.atan2(p.x, -p.y)
        c = mix(c, "#f7fafd", 0.85 * smooth(0.45, 0.10, abs(a + 0.55)) + 0.3 * (p.z > high * 0.95))
        return mix(c, "#76828f", 0.65 * smooth(0.5, 1.7, a) + 0.45 * smooth(-1.1, -1.9, a))
    parts = [dye(tin, grey)]
    rng = np.random.default_rng(seed)
    n = 22  # a skirt of paint with long and short drops
    drops = [0.05 + 0.03 * math.sin(k * 1.9 + seed) + (rng.uniform(0.10, 0.22) if k % 4 == 1 else 0.05 if k % 4 in (0, 2) and rng.random() > 0.5 else 0.0) for k in range(n + 1)]
    v, f = [], []
    for k in range(n + 1):
        a = -2.0 + 4.0 * k / n
        for z, q in ((high * 0.90, 0.95), (high + 0.012, 0.97), (high + 0.014, 1.06), (high * 0.965, 1.115), (high * 0.93 - drops[k] * 0.6, 1.045), (high * 0.92 - drops[k], 0.975)):
            v.append((r * q * math.sin(a), -r * q * math.cos(a), z))
    for k in range(n):
        f += [[6 * k + j, 6 * k + 6 + j, 6 * k + 7 + j, 6 * k + 1 + j] for j in range(5)]
    o = mesh_of("paint", v, f, look(color))
    if sum((p.normal.x * p.center.x + p.normal.y * p.center.y) * p.area for p in o.data.polygons if p.center.z < high * 0.9) < 0:
        o.data.flip_normals()
    parts.append(dye(o, lambda p, m, c: mix(mix(c, light, 0.55 * max(0.0, m.z) + 0.4 * smooth(0.4, 0.1, abs(math.atan2(p.x, -p.y) + 0.5))), dark, 0.45 * smooth(0.4, 1.6, math.atan2(p.x, -p.y)))))
    hang = [(r * 1.04 * math.cos(t), -r * 1.08 * math.sin(t) * 1.02 - 0.012, high * 0.80 - 0.62 * high * math.sin(t) * 0.9) for t in np.linspace(0, math.pi, 9)]
    parts.append(dye(rope(hang, 0.009, "#6d7886", around=4, steps=1)))
    parts += [metal(ball((s * r * 1.02, 0, high * 0.80), 0.022, STEEL, around=6, rings=4)) for s in (-1, 1)]
    return parts


PAINTS = {"red": ("#e23a35", "#ff8d7c", "#a11f2a"), "yellow": ("#ffc62e", "#ffe88a", "#d58d14"), "blue": ("#2f86dd", "#86c4ff", "#1a559f"), "green": ("#53b545", "#a2e08a", "#2c7a34"), "grey": ("#8c96a3", "#c4ccd6", "#5d6672")}


# --- furniture ---

def table(wide, deep, high, boards=3):
    parts = [wood((0, deep * ((k + 0.5) / boards - 0.5), high - 0.05), (wide, deep / boards - 0.008, 0.10), color=(WOOD, "#ba7b47", "#a96a3a")[k % 3]) for k in range(boards)]
    for x in (-1, 1):
        for y in (-1, 1):
            parts.append(wood((x * (wide / 2 - 0.12), y * (deep / 2 - 0.10), (high - 0.10) / 2), (0.14, 0.14, high - 0.10), color="#a5683a"))
        parts.append(wood((x * (wide / 2 - 0.12), 0, high - 0.17), (0.08, deep - 0.3, 0.13), color="#99602f"))
    parts += [wood((0, y * (deep / 2 - 0.10), high - 0.17), (wide - 0.3, 0.07, 0.13), color="#99602f") for y in (-1, 1)]
    return parts


def carton(wide, deep, high, tape="#e4c79a"):
    o = box((0, 0, high / 2), (wide, deep, high), "#c9964f", bevel=0.012, segments=1)
    parts = [shine(o, "#e6bd7f", "#8a5c2c", 0.35), dye(box((0, 0, high + 0.002), (0.10, deep + 0.004, 0.008), tape, bevel=0)), dye(box((0, -deep / 2 - 0.001, high - 0.07), (0.10, 0.008, 0.14), tape, bevel=0))]
    parts.append(dye(box((0, 0, high + 0.001), (wide * 0.98, 0.012, 0.006), "#93632f", bevel=0)))
    parts.append(dye(box((-wide * 0.32, -deep / 2 - 0.001, 0.09), (0.12, 0.008, 0.09), "#eee3cc", bevel=0)))
    return parts


def crate(color, light, dark, size=0.62):
    h, t = size * 0.78, 0.055
    parts = [dye(box((0, 0, h / 2), (size - 0.13, size - 0.13, h - 0.10), dark, bevel=0), lambda p, n, c: mix(c, "#1c1c24", 0.15))]
    paint = lambda o: shine(o, light, dark, 0.5)  # noqa: E731
    for k in range(5):  # boards behind the frame
        x = (k - 2) * (size - 0.12) / 5
        w = (size - 0.12) / 5 - 0.012
        parts.append(paint(box((x, -size / 2 + 0.045, h / 2), (w, 0.03, h - 0.06), color, bevel=0)))
        parts.append(paint(box((-size / 2 + 0.045, x, h / 2), (0.03, w, h - 0.06), color, bevel=0)))
        parts.append(paint(box((size / 2 - 0.045, x, h / 2), (0.03, w, h - 0.06), color, bevel=0)))
        parts.append(paint(box((x, 0, h - 0.035), (w, size - 0.1, 0.03), color, bevel=0)))
    e = size / 2 - t / 2
    bars = [((x * e, y * e, h / 2), (t + 0.02, t + 0.02, h)) for x in (-1, 1) for y in (-1, 1)]
    bars += [((0, y * e, z), (size, t, t + 0.015)) for y in (-1, 1) for z in (0.035, h - 0.035)] + [((x * e, 0, z), (t, size, t + 0.015)) for x in (-1, 1) for z in (0.035, h - 0.035)]
    parts += [paint(box(at, s, color, bevel=0.007, segments=1)) for at, s in bars]
    lean = math.atan2(h - 0.12, size - 0.14)
    long = math.hypot(h - 0.12, size - 0.14)
    parts.append(paint(place(box((0, 0, 0), (long, 0.035, 0.070), color, bevel=0), (0, -e + 0.002, h / 2), (0, -lean, 0))))
    parts.append(paint(place(box((0, 0, 0), (0.035, long, 0.070), color, bevel=0), (-e + 0.002, 0, h / 2), (lean, 0, 0))))
    parts += [dye(ball((x * e, -size / 2 - 0.003, z), 0.013, "#4b2a2a", around=5, rings=3)) for x in (-1, 1) for z in (0.04, h - 0.04)]
    return parts


def chest():
    """The red chest with drawers on castors, 1.05 m high without the can on it."""
    w, d, z0, h = 1.10, 0.68, 0.17, 0.92
    red = lambda o: shine(o, RED_LIGHT, RED_DARK, 0.45)  # noqa: E731
    parts = [red(box((0, 0, z0 + h / 2), (w, d, h), RED, bevel=0.022, segments=2)), red(box((0, 0, z0 + h - 0.01), (w + 0.03, d + 0.03, 0.075), RED, bevel=0.02, segments=1))]
    y = -d / 2
    for k, (a, b) in enumerate(((0.70, 0.83), (0.52, 0.68), (0.32, 0.50), (0.05, 0.30))):
        parts.append(red(box((0.06, y - 0.004, z0 + (a + b) / 2), (w - 0.24, 0.028, b - a), "#dd3a35", bevel=0.010, segments=1)))
        parts.append(metal(box((0.06, y - 0.045, z0 + b - 0.035), (w - 0.27, 0.040, 0.034), "#c3ccd6", bevel=0.008, segments=1)))
    parts.append(metal(ball((0.06, y - 0.02, z0 + h - 0.012), (0.026, 0.016, 0.026), "#c3ccd6", around=7, rings=4)))
    for sx in (-1, 1):  # castors
        for sy in (-1, 1):
            x, q = sx * (w / 2 - 0.10), sy * (d / 2 - 0.10)
            parts.append(metal(box((x, q, 0.150), (0.09, 0.07, 0.06), STEEL, bevel=0.008, segments=1)))
            parts.append(dye(stick((x - 0.030, q - 0.02, 0.080), (x + 0.030, q - 0.02, 0.080), 0.080, "#2f333c", around=10)))
            parts.append(metal(stick((x - 0.036, q - 0.02, 0.080), (x + 0.036, q - 0.02, 0.080), 0.030, STEEL, around=6)))
    x = -w / 2 - 0.085  # the handle to push it
    parts += [metal(stick((x, -0.27, z0 + 0.72), (x, 0.27, z0 + 0.72), 0.026, "#aab5c2", around=7))] + [metal(stick((x, s * 0.22, z0 + 0.72), (-w / 2, s * 0.22, z0 + 0.72), 0.020, "#aab5c2", around=6)) for s in (-1, 1)]
    top = z0 + h + 0.028
    # the oil can
    can = turned([(0.125, 0.0), (0.132, 0.012), (0.132, 0.22), (0.115, 0.245), (0.070, 0.275), (0.060, 0.29), (0.068, 0.295), (0.068, 0.345), (0.030, 0.355), (0.0, 0.36)], (0, 0, 0), RED, around=14, sharp=45)
    oil = [red(can), dye(rope([(-0.11, 0, 0.23), (-0.20, 0, 0.27), (-0.225, 0, 0.20), (-0.21, 0, 0.10), (-0.125, 0, 0.07)], 0.018, RED, around=5, steps=2, up=(0, 1, 0))),
           metal(stick((0.02, 0, 0.34), (0.26, 0, 0.47), 0.020, STEEL, around=6, end=0.009)), metal(stick((0.25, 0, 0.468), (0.33, 0, 0.462), 0.010, STEEL, around=5)), metal(stick((-0.02, 0, 0.345), (-0.13, 0, 0.42), 0.010, STEEL, around=5))]
    mark = [(0, -0.068), (0.056, 0), (0, 0.068), (-0.056, 0)]
    oil.append(dye(place(slab([(a, b) for a, b in mark], -0.006, 0.006, "#ffd23f"), (0, -0.132, 0.12))))
    parts += put(oil, (-0.26, 0.02, top), 0.15, 1.12)
    # a rag hanging over the edge
    line = [(0.02, 0.0), (0.012, -0.12), (0.03, -0.22), (0.030, -0.34), (0.0, -0.385), (-0.09, -0.40), (-0.18, -0.405), (-0.26, -0.40)]
    n, v = 6, []
    for i, (z, q) in enumerate(line):
        for k in range(n + 1):
            u = k / n * 2 - 1
            wide = 0.20 * (1 - 0.32 * max(0, i - 4) / 3)
            v.append((0.28 + u * wide + 0.05 * (i > 4) * (i - 4) / 3, q - 0.014 * math.cos(u * 7 + i * 0.4), z + 0.014 * math.cos(u * 6 + i) + (0.05 * abs(u) if i == len(line) - 1 else 0)))
    f = [[i * (n + 1) + k, i * (n + 1) + k + 1, (i + 1) * (n + 1) + k + 1, (i + 1) * (n + 1) + k] for i in range(len(line) - 1) for k in range(n)]
    o = mesh_of("rag", v, f, look("#e9dfc9"))
    if o.data.polygons[2].normal.z < 0:
        o.data.flip_normals()
    parts += put([dye(o, lambda p, m, c: mix(c, "#a99a80", 0.55 * max(0.0, math.sin(p.x * 34 + p.z * 9)) + 0.25 * max(0.0, m.x)))], (0, 0, top))
    return parts


def pump():
    parts = [metal(box((0, 0, 0.025), (0.36, 0.17, 0.05), "#59626f", bevel=0.012, segments=1)), metal(turned([(0.065, 0.0), (0.060, 0.09), (0.045, 0.11)], (0, 0, 0.04), "#59626f", around=10))]
    tube = turned([(0.050, 0.0), (0.050, 0.60)], (0, 0, 0.13), "#f2bb35", around=12)
    parts.append(dye(tube, lambda p, n, c: mix(mix(c, "#ffe89a", 0.7 * max(0.0, -n.x * 0.8 - n.y * 0.4)), "#a8701a", 0.6 * max(0.0, n.x))))
    parts += [metal(turned([(0.058, 0.0), (0.058, 0.05), (0.030, 0.07)], (0, 0, 0.71), "#6b7583", around=10)), metal(stick((0, 0, 0.76), (0, 0, 0.98), 0.016, "#c3ccd6", around=6)),
              dye(stick((-0.19, 0, 0.985), (0.19, 0, 0.985), 0.026, "#8b5a35", around=7)), metal(stick((-0.05, 0, 0.985), (0.05, 0, 0.985), 0.034, "#59626f", around=7))]
    hose = [(0.05, 0, 0.16), (0.18, 0.02, 0.12), (0.30, 0.02, 0.24), (0.32, 0.0, 0.42)]
    parts += [dye(rope([(-0.04, 0, 0.16), (-0.20, 0.02, 0.14), (-0.27, 0.02, 0.34), (-0.20, 0, 0.52), (-0.08, -0.03, 0.50), (0.02, -0.06, 0.40)], 0.017, "#363c47", around=5, steps=3)), dye(rope(hose, 0.017, "#363c47", around=5, steps=3)), metal(stick((0.32, 0, 0.41), (0.33, 0, 0.49), 0.026, STEEL, around=6))]
    return parts


# --- the tool board ---

def spanner(long, w=0.026):
    """Seen from the front, hanging; the middle is the origin."""
    h, r = long / 2, w * 2.0
    up = [(-w * 0.55, h - r * 1.5), (-r, h - r * 0.7), (-r * 0.98, h + r * 0.35), (-r * 0.45, h + r * 0.55), (-r * 0.42, h - r * 0.25), (0, h - r * 0.5), (r * 0.42, h - r * 0.25), (r * 0.45, h + r * 0.55), (r * 0.98, h + r * 0.35), (r, h - r * 0.7), (w * 0.55, h - r * 1.5)]
    line = up[::-1] + [(-a, -b) for a, b in up[::-1]]
    return metal(slab([(a, b) for a, b in line], -0.035, 0.0, "#aeb8c4", bevel=0.0))


def tools():
    w, h = 1.72, 1.62
    face = grid(lambda u, v: ((u - 0.5) * w, -0.005, (v - 0.5) * h), 12, 10, "#dcaa6c")
    parts = [dye(face)]
    for k in range(11):  # holes
        for j in range(9):
            x, z = (k - 5) * 0.142, (j - 4) * 0.158
            o = mesh_of("hole", [(x - 0.011, -0.007, z), (x, -0.007, z - 0.011), (x + 0.011, -0.007, z), (x, -0.007, z + 0.011)], [(0, 1, 2, 3)], look("#8f5f33"))
            parts.append(dye(o))
    parts += [wood((0, 0, s * (h / 2)), (w + 0.12, 0.12, 0.10)) for s in (-1, 1)] + [wood((s * (w / 2), 0, 0), (0.10, 0.12, h)) for s in (-1, 1)]
    for x, z, long in ((-0.63, 0.24, 0.66), (-0.41, 0.31, 0.54), (-0.20, 0.36, 0.44)):
        parts += put([spanner(long, 0.018 + long * 0.022)], (x, -0.01, z), 0, 1.0)
    # pliers
    red = lambda pts: shine(rope([(x, -0.05, z) for x, z in pts], 0.026, "#d8352f", around=5, steps=2, up=(0, 1, 0)), "#ff9080", "#8a1a22")  # noqa: E731
    parts += put([metal(slab([(-0.05, 0.0), (0.05, 0.0), (0.055, 0.10), (0.012, 0.27), (-0.012, 0.27), (-0.055, 0.10)], -0.07, -0.02, "#8d98a6")), red([(-0.03, 0.02), (-0.095, -0.12), (-0.085, -0.30)]), red([(0.03, 0.02), (0.095, -0.12), (0.085, -0.30)]), metal(ball((0, -0.075, 0.06), (0.026, 0.014, 0.026), "#dfe6ee", around=7, rings=4))], (0.17, 0, 0.32))
    # a pipe wrench
    parts += put([dye(slab([(0.02, -0.34), (0.09, -0.34), (0.09, -0.02), (0.02, -0.02)], -0.06, -0.01, "#4a5361", bevel=0.012)), dye(slab([(0.015, -0.03), (0.095, -0.03), (0.095, 0.05), (0.015, 0.05)], -0.065, -0.008, "#e9793a", bevel=0.008)),
                  metal(slab([(0.025, 0.05), (0.085, 0.05), (0.085, 0.20), (0.11, 0.24), (0.09, 0.32), (-0.14, 0.32), (-0.15, 0.26), (-0.03, 0.245), (0.025, 0.20)], -0.06, -0.01, "#9aa5b3", bevel=0.008)), metal(slab([(-0.12, 0.12), (0.03, 0.12), (0.03, 0.19), (-0.02, 0.21), (-0.13, 0.18)], -0.06, -0.01, "#8792a1", bevel=0.006))], (0.60, 0, 0.30))
    # a small key and a saw
    parts += put([spanner(0.28, 0.026)], (-0.62, -0.01, -0.44))
    parts += put([metal(rope([(-0.21, -0.03, 0.05), (-0.22, -0.03, 0.14), (-0.10, -0.03, 0.17), (0.18, -0.03, 0.13)], 0.024, "#7d8897", around=5, steps=2, up=(0, 1, 0))), metal(slab([(-0.22, -0.13), (-0.18, -0.13), (-0.18, 0.06), (-0.23, 0.06)], -0.05, -0.01, "#8d98a6")),
                  metal(slab([(-0.20, -0.075), (0.05, -0.115), (0.05, -0.085), (-0.20, -0.045)], -0.04, -0.02, "#c9d2dc")), shine(stick((0.04, -0.03, -0.10), (0.21, -0.03, -0.125), 0.034, "#e8653a", around=7), "#ffb08a", "#9a3518")], (-0.17, 0, -0.46))
    # screwdrivers in their rack
    parts.append(metal(box((0.44, -0.06, -0.50), (0.62, 0.09, 0.055), "#59626f", bevel=0.010, segments=1)))
    for x, c, l_, d in ((0.24, "#dc3a34", "#ff9684", "#8e1c22"), (0.44, "#45a949", "#9be38f", "#226a30"), (0.64, "#f5b92f", "#ffe58a", "#a8701a")):
        parts.append(shine(turned([(0.030, 0.0), (0.042, 0.03), (0.036, 0.09), (0.044, 0.17), (0.036, 0.21), (0.0, 0.22)], (x, -0.06, -0.475), c, around=8, sharp=60), l_, d))
        parts.append(metal(stick((x, -0.06, -0.50), (x, -0.06, -0.74), 0.013, "#c3ccd6", around=5)))
    return parts


def toolbox():
    blue = lambda o: shine(o, "#8dc0ea", "#234f80", 0.5)  # noqa: E731
    parts = [blue(box((0, 0, 0.13), (0.62, 0.34, 0.26), "#3f7ab5", bevel=0.02, segments=1)), blue(box((0, 0, 0.315), (0.65, 0.37, 0.12), "#4a88c4", bevel=0.03, segments=1)), dye(box((0, 0, 0.255), (0.655, 0.375, 0.012), "#254d78", bevel=0))]
    parts += [blue(box((s * 0.20, -0.18, 0.26), (0.06, 0.03, 0.10), "#5b97d0", bevel=0.008, segments=1)) for s in (-1, 1)]
    parts.append(dye(rope([(-0.11, -0.19, 0.19), (-0.10, -0.21, 0.11), (0.10, -0.21, 0.11), (0.11, -0.19, 0.19)], 0.020, "#f2b52f", around=5, steps=2)))
    parts.append(blue(rope([(-0.14, 0, 0.37), (-0.12, 0, 0.42), (0.12, 0, 0.42), (0.14, 0, 0.37)], 0.022, "#356a9f", around=5, steps=2)))
    return parts


# --- everything in its place ---

def things():
    parts = []

    def shelf_at(u, v, wide, deep, items):
        """A shelf whose front edge is at a point of the picture; items = [(parts, how far to the right, up, turn, size)]."""
        at, turn = on_wall(u, v, deep / 2 + 0.10)
        parts.extend(put(shelf(wide, deep + 0.12), at + np.array((-math.sin(turn), math.cos(turn), 0)) * 0.06, turn))
        for what, x, up, spin_, size in items:
            parts.extend(put(what, at + np.array((math.cos(turn) * x, math.sin(turn) * x, up)), turn + spin_, size))

    # wheels, big ones on the left, small ones beside the window; they look a little to the middle
    shelf_at(262, 548, 1.95, 0.50, [(changeable("donut"), -0.43, 0.43, 0.10, 0.43), (changeable("melon"), 0.46, 0.41, 0.05, 0.41)])
    shelf_at(262, 772, 1.95, 0.50, [(changeable("star"), -0.43, 0.43, 0.10, 0.43), (changeable("orange"), 0.44, 0.40, 0.05, 0.40)])
    small = [(tyre("#c6cfda"), -0.53, 0.31, -math.pi / 2, 0.31), (tyre(color="#3f7f3b", camo=True), 0.0, 0.30, -math.pi / 2, 0.30), (changeable("orange"), 0.50, 0.28, 0.0, 0.28)]
    shelf_at(760, 540, 1.80, 0.42, small)
    cups = [(cup("#8fd0f2", "#eefaff", "#4a94c4", 0.95), -0.52, 0.0, 0.0, 1.10), (cup("#f0b42c", "#fff0a0", "#a86c14"), 0.0, 0.0, 0.0, 1.45), (cup("#8d55cf", "#d3a8ff", "#4f2888", 0.95), 0.54, 0.0, 0.0, 1.12)]
    shelf_at(1826, 565, 1.75, 0.40, cups)
    at, turn = on_wall(2333, 600, 0.22)
    board = tools()
    for o in board:  # it leans like the wall
        dye(o)
        o.data.transform(Matrix.Rotation(0.13, 4, "X"))
    parts.extend(put(board, at, turn))

    def stand(what, u, v, turn, size=1.0, up=0.0):
        p = on_floor(u, v)
        parts.extend(put(what, (p[0], p[1], FLOOR + up), turn, size))
        return p

    def on(p, turn, x, y, z, what, spin_=0.0, size=1.0):
        c, s = math.cos(turn), math.sin(turn)
        parts.extend(put(what, (p[0] + x * c - y * s, p[1] + x * s + y * c, FLOOR + z), turn + spin_, size))
    stand(chest(), 762, 975, 0.16, 1.08)
    stand(pump(), 980, 948, 0.0, 1.02)
    p = on_floor(500, 1012)
    parts.extend(put(tyre("#aeb9c6"), (p[0], p[1], FLOOR + 0.46), -math.pi / 2 + 0.55, 0.47))
    # tyres on the right: three standing in a row, two lying
    p = on_floor(1655, 945)
    for k in range(3):
        parts.extend(put(tyre(), (p[0] + (k - 1) * 0.36, p[1] - (k - 1) * 0.10, FLOOR + 0.52), -0.55, 0.53))
    p = on_floor(1850, 960)
    for k in range(2):
        parts.extend(put(lying(tyre()), (p[0], p[1], FLOOR + 0.20 + 0.40 * k), 0.4 * k, 0.54))
    # the table with paint
    t = 0.30
    p = stand(table(2.20, 1.05, 0.86), 178, 1205, t)
    for name, x, y, size in (("grey", 0.12, 0.27, 1.05), ("red", -0.28, -0.12, 1.10), ("yellow", 0.24, -0.26, 1.02), ("blue", 0.66, 0.16, 1.08)):
        on(p, t, x, y, 0.86, bucket(*PAINTS[name], seed=len(name)), -0.1, size)
    on(p, t, -0.15, 0.0, 0.0, carton(0.80, 0.60, 0.50), 0.05)
    on(p, t, 0.55, 0.15, 0.0, carton(0.50, 0.50, 0.52, "#5f94c9"), -0.15)
    stand(bucket(*PAINTS["green"], seed=3), 378, 1215, 0.25, 1.16)
    stand(bucket(*PAINTS["blue"], seed=6), 282, 1290, 0.30, 1.16)
    # the bench on the right with a toolbox, crates beside it
    t = -0.30
    p = stand(table(2.50, 1.10, 0.95), 2255, 1050, t)
    on(p, t, 0.62, 0.12, 0.95, toolbox(), 0.05, 1.0)
    on(p, t, 0.08, -0.05, 0.95, [metal(turned([(0.15, 0.0), (0.16, 0.02), (0.15, 0.05), (0.12, 0.05), (0.115, 0.03), (0.0, 0.03)], (0, 0, 0), "#b3bdc9", around=16))])
    on(p, t, 0.15, 0.1, 0.0, carton(0.66, 0.56, 0.48), 0.1)
    p = stand(crate("#55a04a", "#9ad67f", "#2c6433", 0.74), 2490, 1195, -0.22)
    parts.extend(put(crate("#c8453f", "#f08c78", "#7c1f28", 0.64), (p[0] + 0.02, p[1] + 0.02, FLOOR + 0.58), -0.10))
    return parts
