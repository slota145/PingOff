"""The yard of the factory (docs/references/battle_map_factory.jpg): a map of the snowball battle, see land_kit.py. Conveyor belts carry the
penguins, big gears roll round the machine in the middle, the crane turns; one hides in the steam over the orange grates.
tools/blender/build.sh land_factory.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furniture_kit import _paint as paint_of  # noqa: E402
from land_kit import *  # noqa: E402,F401,F403

FLOOR, FLOOR_LIGHT, FLOOR_DARK = "#aca49b", "#bdb5ab", "#8f8780"
SAND, SAND_LIGHT = "#e0be86", "#eed3a2"
GRASS, GRASS_LIGHT, GRASS_DARK = "#7dbb4a", "#9dd15c", "#559a41"
BRICK, BRICK_LIGHT, BRICK_DARK, MORTAR, COPING = "#d96a44", "#e98658", "#b84f34", "#a5553c", "#ecd2a6"
STEEL, STEEL_DARK, STEEL_LIGHT = "#7e92a8", "#4d5d72", "#b4c3d2"
RUBBER, RUBBER_LIGHT = "#454850", "#5b5f69"
YELLOW, ORANGE, RED, BLUE, TEAL, GREEN = "#ffc62e", "#f08434", "#e23a30", "#3a8fdb", "#2fb3a3", "#4db84b"
CREAM = "#f6e6c4"
TRACK = "#f7c840"

MACHINE, PLATE, ROAD = 2.25, 5.5, 4.3  # radii: the machine, the round floor under it, the way of the rolling gears
STAGES = [(-18.7, 0.0), (0.0, -11.7), (18.7, 0.0), (0.0, 11.7)]
STAGE = 2.95
RIM = [rim(TAU * k / 90, 0.45) for k in range(90)]
GATES = [math.radians(135.7), math.radians(44.3)]
DRIVES = []
for _a in GATES:
    _p, _q = rim(_a - 0.085, 0.2), rim(_a + 0.085, 0.2)
    _x, _z = rim(_a, 1.0)[0] - rim(_a, 0.0)[0], rim(_a, 1.0)[1] - rim(_a, 0.0)[1]
    DRIVES.append([_p] + [(_q[0] + k * _x, _q[1] + k * _z) for k in range(8)] + [(_q[0] + 9 * _x, _q[1] + 9 * _z), (_q[0] + 50 * _x, _q[1] + 50 * _z), (_p[0] + 50 * _x, _p[1] + 50 * _z), (_p[0] + 9 * _x, _p[1] + 9 * _z)] + [(_p[0] + k * _x, _p[1] + k * _z) for k in range(7, 0, -1)])
BELTS = [((-8.95, -6.65), (-4.45, -3.35)), ((4.45, -3.35), (8.95, -6.65)), ((8.95, 6.65), (4.45, 3.35)), ((-4.45, 3.35), (-8.95, 6.65))]
WIDE = 1.75
STEAM = [(-8.6, -10.2), (14.9, -4.6), (8.9, 10.1), (-14.9, 4.5)]


# --- the floor ---

def kind(x, z):
    if any(math.dist((x, z), q) < STAGE for q in STAGES):
        return "sand"
    if math.hypot(x, z) < PLATE:
        return "plate"
    if inside(x, z, RIM):
        return "floor"
    return "drive" if any(inside(x, z, q) for q in DRIVES) else "grass"


def floor():
    grey = lambda x, z: mix(mix(FLOOR, FLOOR_LIGHT, 0.5 + 0.7 * noise(x * 0.6, z * 0.7)), FLOOR_DARK, 0.35 * smooth(0.45, 0.9, noise(x * 0.9 + 4, z * 0.8)))  # noqa: E731
    sand = lambda x, z: mix(SAND, SAND_LIGHT, 0.5 + 0.6 * noise(x * 1.1, z))  # noqa: E731

    def grass(x, z):
        far = outside(x, z)
        return mix(mix(mix(GRASS, GRASS_LIGHT, 0.45 + 0.55 * noise(x * 0.55, z * 0.7)), GRASS_DARK, 0.3 * smooth(0.3, 0.9, noise(x * 0.4 + 5, z * 0.45))), "#9ccf82", smooth(6, 40, far) * 0.6)
    plate = lambda x, z: mix("#d8cec2", "#c3b8ac", 0.5 + 0.5 * noise(x * 0.9, z))  # noqa: E731
    lines = [circle(x, z, STAGE, 26) for x, z in STAGES] + [circle(0, 0, PLATE, 44), RIM]
    return ground(kind, {"floor": (0.0, grey), "sand": (0.03, sand, STONE), "plate": (0.09, plate, ORANGE), "grass": (0.06, grass, "#4f8a36"), "drive": (0.0, sand)}, lines + DRIVES)


def strip(points, wide, color, h=0.014, closed=False, shade=None):
    """A painted line on the floor."""
    p = [np.array(q, float) for q in points]
    n = len(p)
    v = []
    for i in range(n):
        a, b = (p[i - 1], p[(i + 1) % n]) if closed else (p[max(i - 1, 0)], p[min(i + 1, n - 1)])
        d = (b - a) / max(np.linalg.norm(b - a), 1e-6)
        for s in (1, -1):
            q = p[i] + s * wide / 2 * np.array((-d[1], d[0]))
            v.append(up(float(q[0]), float(q[1]), h + 0.02 * noise(*q)))
    f = [(2 * i, 2 * i + 1, 2 * ((i + 1) % n) + 1, 2 * ((i + 1) % n)) for i in range(n if closed else n - 1)]
    o = mesh_of("strip", v, f, look(color))
    if sum(q.normal.z for q in o.data.polygons) < 0:
        o.data.flip_normals()
    return dye(o, shade or (lambda p, n, c: c))


def line(a, b, step=0.6):
    n = max(1, round(math.dist(a, b) / step))
    return [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)]


def patch(x, z, wide, deep, turn, color, h=0.03, bars=True):
    """A plate of iron on the floor with little bars, four screws."""
    dark, light = tone(color, "#6b2f1a", 0.45), tone(color, "#ffffff", 0.3)
    parts = [dye(box((0, 0, h / 2), (wide, deep, h + 0.03), color, bevel=0.02, segments=1, edge=light))]
    if bars:
        v, f = [], []
        nx, ny = round(wide / 0.42), round(deep / 0.42)
        for i in range(nx):
            for j in range(ny):
                a = math.pi / 4 if (i + j) % 2 else -math.pi / 4
                cx, cy = (i + 0.5) * (wide - 0.3) / nx - wide / 2 + 0.15, (j + 0.5) * (deep - 0.3) / ny - deep / 2 + 0.15
                k = len(v)
                for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    v.append((cx + s * 0.13 * math.cos(a) - t * 0.032 * math.sin(a), cy + s * 0.13 * math.sin(a) + t * 0.032 * math.cos(a), h + 0.024))
                f.append((k, k + 1, k + 2, k + 3))
        parts.append(dye(mesh_of("bars", v, f, look(dark)), lambda p, n, c: c))
    for s in (-1, 1):
        for t in (-1, 1):
            parts.append(turned([(0.08, 0.0), (0.07, 0.035), (0.01, 0.04)], (s * (wide / 2 - 0.16), t * (deep / 2 - 0.16), h + 0.01), STEEL_LIGHT, around=7))
    return [place(dye(o), up(x, z), (0, 0, math.radians(turn))) for o in parts]


def belt(a, b, wide):
    """Lies flat: the arrows are drawn by the game."""
    a, b = np.array(a, float), np.array(b, float)
    long = float(np.linalg.norm(b - a))
    turn = math.atan2(-(b - a)[1], (b - a)[0])
    n = round(long / 0.42)
    v, f, c = [], [], []
    for k in range(n):
        x0, x1 = long * k / n, long * (k + 1) / n
        i = len(v)
        v += [(x, y * (wide / 2 - 0.16), 0.06) for x in (x0, x1 - 0.045, x1) for y in (-1, 1)]
        f += [(i, i + 2, i + 3, i + 1), (i + 2, i + 4, i + 5, i + 3)]
    o = mesh_of("belt", v, f, look(RUBBER))
    parts = [dye(o, lambda p, m, c: mix(RUBBER, RUBBER_LIGHT, 0.5 + 0.5 * math.sin(p.x * 1.7)))]
    parts.append(dye(box((long / 2, 0, 0.022), (long, wide - 0.3, 0.05), "#2f3138", bevel=0), lambda p, m, c: c))
    for s in (-1, 1):
        parts.append(dye(box((long / 2, s * (wide / 2 - 0.09), 0.05), (long + 0.16, 0.18, 0.12), STEEL, bevel=0.03, segments=1, edge=STEEL_LIGHT)))
        for k in range(5):
            x = long * (k + 0.5) / 5
            parts.append(turned([(0.085, 0.0), (0.07, 0.03), (0.01, 0.035)], (x, s * (wide / 2 - 0.09), 0.105), YELLOW, "shine", around=8))
        parts.append(dye(box((long / 2 + s * long / 2, 0, 0.045), (0.2, wide, 0.11), YELLOW, bevel=0.03, segments=1, edge="#ffe07a")))
    return [place(o, up(*map(float, a)), (0, 0, turn)) for o in parts]


# --- things ---

def gear(r, thick, color, teeth=10, hole=0.42, hub=None, plain=False):
    """Lies flat round 0, its axle is up; from -thick/2 to thick/2. plain = few points, open below."""
    dark, light = tone(color, "#3a1c30", 0.32), tone(color, "#ffffff", 0.35)
    line_ = []
    for i in range(teeth):
        for d, q in ((-0.31, 0.79), (-0.18, 1.0), (0.18, 1.0), (0.31, 0.79)):
            a = TAU * (i + d) / teeth
            line_.append((q * math.cos(a), q * math.sin(a), q))
    n = len(line_)
    e = min(0.05, thick * 0.2)
    rows = [("o", 1.0, -thick / 2), ("o", 1.0, thick / 2 - e), ("o", 1.0 - e / r, thick / 2), ("i", 1.18, thick / 2), ("i", 1.10, thick / 2 - 0.4 * e), ("i", 1.0, thick / 2 - 0.4 * e), ("i", 1.0, -thick / 2)]
    if plain:
        rows = [("o", 1.0, -thick / 2), ("o", 1.0, thick / 2 - e), ("o", 1.0 - 1.3 * e / r, thick / 2), ("i", 1.0, thick / 2)]
    v = []
    for what, k, h in rows:
        for x, y, q in line_:
            m = r * k if what == "o" else r * hole * k / q
            v.append((x * m, y * m, h))
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rows) - 1) for i in range(n)]
    f += [((len(rows) - 1) * n + i, (len(rows) - 1) * n + (i + 1) % n, (i + 1) % n, i) for i in range(n if not plain else 0)]
    o = finish(mesh_of("gear", v, f, look(color, "shine")), 0, 1, sharp=30)
    parts = [dye(o, lambda p, m, c: mix(mix(c, dark, 0.75 * (abs(m.z) < 0.4)), light, 0.9 if 0.4 <= abs(m.z) < 0.95 else 0.12 * (abs(m.z) >= 0.95)))]
    if hub:
        parts.append(turned([(0.01, -thick * 0.6), (r * hole * 1.12, -thick * 0.6), (r * hole * 1.12, thick * 0.6), (r * hole * 0.95, thick * 0.72), (r * hole * 0.45, thick * 0.74), (r * hole * 0.40, thick * 0.95), (0.01, thick)], (0, 0, 0), hub, "shine", around=8 if plain else 12))
    return parts


def lying(x, z, r, color, teeth=10, thick=0.34, turn=0.0):
    return [place(dye(o), up(x, z, thick / 2), (0, 0, turn)) for o in gear(r, thick, color, teeth)]


def cog(color):
    """A big gear that rolls: its axle is x."""
    parts = []
    for o in gear(0.84, 0.56, color, 9, 0.40, STEEL):
        parts.append(place(dye(o), turn=(0, math.pi / 2, 0)))
    for s in (-1, 1):  # screws show how it turns
        for k in range(5):
            a = TAU * k / 5
            parts.append(ball((s * 0.285, 0.50 * math.cos(a), 0.50 * math.sin(a)), (0.03, 0.065, 0.065), CREAM, around=7, rings=4))
        parts.append(ball((s * 0.45, 0, 0), (0.12, 0.17, 0.17), YELLOW, "shine", around=9, rings=5))
    return parts


def bricks(a, b, thick, high, low=0.0, coping=True, seed=0):
    """A straight brick wall with stones on top. Every brick is one coloured face."""
    a, b = np.array(a, float), np.array(b, float)
    long = float(np.linalg.norm(b - a))
    turn = math.atan2(-(b - a)[1], (b - a)[0])
    top = high - (0.17 if coping else 0.0)
    rnd = random.Random(seed + round(a[0] * 13 + a[1] * 7))
    parts = [dye(box((long / 2, 0, (low + top) / 2), (long, thick, top - low), MORTAR, bevel=0))]
    v, f, tints = [], [], []
    rows = max(1, round((top - low) / 0.22))
    hy = (top - low) / rows
    gap = 0.022

    def brick(p, d, u0, u1, h0, h1, out):
        k = len(v)
        for u, h in ((u0, h0), (u1, h0), (u1, h1), (u0, h1)):
            v.append((p[0] + d[0] * u + out[0] * 0.012, p[1] + d[1] * u + out[1] * 0.012, h))
        f.append((k, k + 1, k + 2, k + 3))
        tints.extend([rnd.choice((0.0, 0.0, 0.35, 0.7, -0.4))] * 4)
    for p, d, out, far in (((0, -thick / 2), (1, 0), (0, -1), long), ((long, thick / 2), (-1, 0), (0, 1), long), ((long, -thick / 2), (0, 1), (1, 0), thick), ((0, thick / 2), (0, -1), (-1, 0), thick)):
        for j in range(rows):
            u = -0.25 if j % 2 else 0.0
            while u < far - 0.03:
                u0, u1 = max(u, 0.0), min(u + 0.5, far)
                if u1 - u0 > 0.08:
                    brick(p, d, u0 + gap * (u > 0), u1 - gap * (u1 < far), low + j * hy + gap, low + (j + 1) * hy - gap * 0.4, out)
                u += 0.5
    o = mesh_of("bricks", v, f, look(BRICK))
    me = o.data
    layer = me.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
    for q in me.polygons:
        t = tints[q.vertices[0]]
        for i in q.loop_indices:
            c = mix(mix(BRICK, BRICK_LIGHT if t > 0 else BRICK_DARK, abs(t)), "#5a2a3a", 0.22 * (1 - me.vertices[me.loops[i].vertex_index].co.z / max(high, 0.5)))
            layer.data[i].color = (*[float(k) for k in c], 1.0)
    me.materials.clear()
    me.materials.append(paint_of("soft"))
    parts.append(o)
    if coping:
        n = max(1, round(long / 0.75))
        for k in range(n):
            o = box((long * (k + 0.5) / n, 0, top + 0.085), (long / n - 0.02 + (0.05 if k in (0, n - 1) else 0), thick + 0.12, 0.17), COPING, bevel=0.035, segments=1, edge="#fbead0")
            parts.append(dye(o, lambda p, m, c, k=k: mix(mix(c, "#c9a071", 0.35 * (m.z < 0.3) + 0.1 * (k % 2)), "#ffffff", 0.15 * max(0.0, m.z))))
    for o in parts:
        place(o, up(*map(float, a)), (0, 0, turn))
    return parts


def rail(points, low, high, gap=0.42):
    """Iron bars on a wall."""
    parts = [rope([up(x, z, high) for x, z in points], 0.045, STEEL, around=5, steps=1), rope([up(x, z, low + 0.08) for x, z in points], 0.03, STEEL, around=4, steps=1)]
    for a, b in zip(points, points[1:]):
        n = max(1, round(math.dist(a, b) / gap))
        for k in range(n):
            x, z = a[0] + (b[0] - a[0]) * (k + 0.5) / n, a[1] + (b[1] - a[1]) * (k + 0.5) / n
            parts.append(stick(up(x, z, low), up(x, z, high), 0.026, STEEL_DARK, around=4))
    return parts


def pillar(x, z, high, lamp=True):
    """lamp=False: only a low light on top, for the front."""
    parts = bricks((x - 0.36, z), (x + 0.36, z), 0.72, high, coping=False)
    for wide, h, t in ((0.92, high, 0.16), (0.72, high + 0.13, 0.12)):
        parts.append(dye(box(up(x, z, h + t / 2), (wide, wide, t), COPING, bevel=0.04, segments=1, edge="#fbead0")))
    if lamp:
        h = high + 0.25
        parts.append(turned([(0.15, 0.0), (0.13, 0.05), (0.01, 0.06)], up(x, z, h), "#4a4650", around=8))
        parts.append(turned([(0.10, 0.05), (0.17, 0.36), (0.01, 0.38)], up(x, z, h), "#ffe08a", "glow", around=8))
        parts.append(turned([(0.23, 0.35), (0.20, 0.42), (0.07, 0.53), (0.01, 0.55)], up(x, z, h), "#4a4650", around=8))
        parts.append(ball(up(x, z, h + 0.57), 0.05, "#4a4650", around=6, rings=4))
        for k in range(4):
            a = TAU * (k + 0.5) / 4
            parts.append(stick(up(x + 0.11 * math.cos(a), z + 0.11 * math.sin(a), h + 0.04), up(x + 0.18 * math.cos(a), z + 0.18 * math.sin(a), h + 0.37), 0.018, "#4a4650", around=3))
    else:
        parts.append(turned([(0.24, 0.0), (0.24, 0.05), (0.19, 0.06)], up(x, z, high + 0.25), "#4a4650", around=10))
        parts.append(turned([(0.19, 0.05), (0.17, 0.13), (0.10, 0.19), (0.01, 0.21)], up(x, z, high + 0.25), "#ffe08a", "glow", around=10))
    return parts


def pipe(points, r, color, bend=0.55, joints=(), feet=(0, -1), other=None):
    """A thick pipe through the corners (x, y, z) with round bends and collars; other = its colour from the last joint on."""
    p = [np.array(q, float) for q in points]
    way = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        u, w = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        s, e = b + u * bend, b + w * bend
        way += [s * (1 - t) ** 2 + 2 * b * t * (1 - t) + e * t * t for t in np.linspace(0, 1, 6)]
    way.append(p[-1])
    dark, light = tone(color, "#2a2040", 0.3), tone(color, "#ffffff", 0.45)
    parts = [dye(rope([tuple(map(float, q)) for q in way], r, color, "shine", around=10, steps=1), lambda q, n, c: mix(mix(c, dark, 0.7 * max(0.0, 0.25 - n.z)), light, 0.28 * max(0.0, n.z) ** 2))]

    def collar(q, d, wide, long, tint):
        d = d / np.linalg.norm(d)
        parts.append(dye(stick(tuple(map(float, q - d * long / 2)), tuple(map(float, q + d * long / 2)), r * wide, tint, "shine", around=12), lambda q, n, c: mix(c, "#ffffff", 0.06 * max(0.0, n.z))))
    for k in feet:
        q, d = (p[0], p[1] - p[0]) if k == 0 else (p[-1], p[-2] - p[-1])
        collar(q + d / np.linalg.norm(d) * 0.06, d, 1.45, 0.13, color)
        matt(parts[-1:])
    for k, t in joints:
        collar(p[k] * (1 - t) + p[k + 1] * t, p[k + 1] - p[k], 1.18, 0.14, tone(color, "#ffffff", 0.18))
    return parts


def low_pipe(L, a, b, color, high=0.95, r=0.27, second=None):
    """Out of the floor, along and into it again: a wall."""
    d = np.array(b, float) - np.array(a, float)
    m = [(a[0] + d[0] * t, a[1] + d[1] * t) for t in (0.5, 0.62)]
    if second:
        parts = pipe([up(*a), up(*a, high), up(*m[1], high)], r, color, 0.42, [(1, 0.12), (1, 1.0)], feet=(0,)) + pipe([up(*m[1], high), up(*b, high), up(*b)], r, second, 0.42, [(1, 0.35)], feet=(-1,))
    else:
        parts = pipe([up(*a), up(*a, high), up(*b, high), up(*b)], r, color, 0.42, [(1, 0.22), (1, 0.78)])
    L.wall(a, b, 2 * r, high + r)
    for q in (a, b):
        L.round(q[0], q[1], r * 1.35, 1.0)
    L.add(parts)


PINE = "#e6b26c"


def pile(x, z, turn=0.0, size=0.75, colors=("#e6b26c", "#efc07e", "#dba45e")):
    """Three crates and one on top."""
    out = []
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    for i, (u, w, h) in enumerate(((-0.42, 0.28, 0), (0.42, 0.26, 0), (0.02, -0.46, 0), (0.0, 0.02, size))):
        out += crate(x + u * c + w * s, z - u * s + w * c, size, turn + (5, -7, 3, 12)[i], h, colors[i % 3])
    return out


def matt(parts):
    """Flat tops that shine look white under the sun."""
    for o in parts:
        for k in range(len(dye(o).data.materials)):
            o.data.materials[k] = paint_of("soft")
    return parts


def drum(x, z, color, r=0.40, high=0.95, low=0.0, lying=None):
    """An oil drum in full colours; lying = its axis turned by so many degrees."""
    dark, light = tone(color, "#1c1830", 0.4), tone(color, "#ffffff", 0.16)
    rows = [(r * 0.98, 0.0), (r, 0.03), (r, high * 0.96), (r * 0.94, high), (r * 0.82, high), (r * 0.80, high - 0.05), (0.01, high - 0.05)]
    parts = [dye(turned(rows, (0, 0, 0), color, around=14), lambda p, n, c: mix(mix(c, dark, 0.5 * (1 - p.z / high) * (n.z < 0.5)), light, 0.8 * (p.z > high - 0.02)))]
    for t in (0.33, 0.67):
        parts.append(dye(ring((0, 0, high * t), r, 0.035, color, count=14, around=4), lambda p, n, c: mix(c, light, max(0.0, n.z))))
    parts.append(turned([(0.07, 0.0), (0.06, 0.03), (0.01, 0.035)], (0.16, 0.1, high - 0.05), dark, around=7))
    for o in parts:
        dye(o)
        if lying is not None:
            place(o, (0, 0, -high / 2))
            place(o, (0, 0, r), (0, math.pi / 2, 0))
        place(o, up(x, z, low), (0, 0, math.radians(lying or 0)))
    return parts


def spool(r=0.95, high=1.1, thick=0.13):
    """A wooden reel with black cable, standing on 0."""
    parts = []
    for h in (0.0, high - thick):
        o = turned([(0.01, h), (r, h), (r, h + thick), (r * 0.94, h + thick + 0.015), (r * 0.62, h + thick + 0.015), (r * 0.60, h + thick), (0.16, h + thick), (0.14, h + thick - 0.05), (0.01, h + thick - 0.05)], (0, 0, 0), WOOD_LIGHT, around=20)
        parts.append(dye(o, lambda p, n, c: mix(mix("#3a2a24" if math.hypot(p.x, p.y) < 0.15 and n.z > 0.5 else c, WOOD_DARK, 0.45 * (n.z < 0.5) + 0.22 * (math.sin(p.x * 13 + 1) > 0.55)), "#ffffff", 0.1 * max(0.0, n.z))))
    n = 7
    rows = [(r * (0.74 if k % 2 else 0.68), thick + (high - 2 * thick) * k / (2 * n)) for k in range(2 * n + 1)]
    parts.append(dye(turned(rows, (0, 0, 0), "#4c5566", around=18, sharp=80), lambda p, m, c: mix(c, "#262b38", 0.6 * (math.hypot(p.x, p.y) < r * 0.71))))
    return parts


def coil(x, z, r=0.55, high=0.62, color="#f0dcb4", low=0.0):
    """A thick coil of rope."""
    n = 4
    rows = [(r * (1.0 if k % 2 else 0.90), high * k / (2 * n)) for k in range(2 * n + 1)] + [(r * 0.72, high * 1.02), (r * 0.30, high), (r * 0.28, high * 0.8), (0.01, high * 0.8)]
    o = turned(rows, up(x, z, low), color, around=16, sharp=80)
    return [dye(o, lambda p, m, c: mix(mix(c, "#b98d5a", 0.6 * (math.hypot(p.x - x, p.y + z) < r * 0.93 and p.z - low < high * 0.98)), "#8a6238", 0.8 * (math.hypot(p.x - x, p.y + z) < r * 0.31)))]


def motor(x, z, turn=0.0):
    parts = [box((0, 0, 0.62), (1.15, 0.78, 0.75), "#93a0ae", "shine", bevel=0.08, segments=1, edge="#c0cad4"), box((-0.05, 0, 0.12), (0.95, 0.62, 0.24), STEEL_DARK, bevel=0.02, segments=1),
             box((-0.05, 0, 1.03), (0.6, 0.4, 0.12), "#b4bfca", bevel=0.03, segments=1)]
    for k in range(4):
        parts.append(box((-0.36 + 0.2 * k, -0.40, 0.62), (0.07, 0.05, 0.5), STEEL_DARK, bevel=0))
    parts.append(turned([(0.05, 0.0), (0.05, 0.06), (0.01, 0.07)], (-0.2, 0, 1.08), RED, around=8))
    return [place(dye(o), up(x, z), (0, 0, math.radians(turn))) for o in parts]


def steam(seed=1):
    """A round cloud to hide in."""
    rnd = random.Random(seed)
    parts = []
    for k, (x, y, h, r) in enumerate(((-0.42, -0.32, 0.42, 0.56), (0.44, -0.26, 0.46, 0.58), (0.05, 0.40, 0.50, 0.60), (0.0, -0.02, 0.80, 0.56))):
        o = blob("puff", (r * rnd.uniform(0.98, 1.1), r, r * 0.86), (x, y, h), look("#ffffff"), rot=(0, 0, rnd.uniform(0, 3)), around=9, rings=5)
        o.data.use_auto_smooth = True
        o.data.normals_split_custom_set_from_vertices([(Vector((p.co.x - x * 0.6, p.co.y - y * 0.6, p.co.z - h * 0.75)).normalized() + Vector((0, 0, 0.55))).normalized() for p in o.data.vertices])
        parts.append(dye(o, lambda p, n, c: mix("#8fb4d6", "#ffffff", smooth(-0.05, 1.12, p.z + 0.22 * n.z - 0.05 * n.x))))
    return parts


def machine():
    """The round machine with its gears (SpinY*: every one round an axle of its own) and the chimney."""
    body = turned([(2.02, -0.02), (2.02, 0.30), (1.96, 0.34), (1.95, 0.75), (1.86, 1.10), (1.66, 1.42), (1.35, 1.70), (0.95, 1.90), (0.6, 1.98)], (0, 0, 0), CREAM, around=26, sharp=60)

    def shade(p, n, c):
        a = math.atan2(p.y, p.x)
        c = mix(mix("#3f88c4", "#7cb8e6", max(0.0, n.z)) if p.z < 0.345 and math.hypot(p.x, p.y) > 1.9 else mix(CREAM, "#d9b98a", 0.5 * smooth(1.2, 0.3, p.z)), "#ffffff", 0.25 * max(0.0, n.z))
        return mix(c, "#a58a90", 0.25 * max(0.0, n.x) + 0.02 * math.sin(a))
    parts = [dye(body, shade)]
    parts.append(dye(turned([(1.08, 1.80), (1.10, 1.92), (1.0, 1.98), (0.62, 2.10), (0.5, 2.1)], (0, 0, 0), BLUE, "shine", around=24), lambda p, n, c: mix(c, "#ffffff", 0.25 * max(0.0, n.z))))
    for k in range(9):
        a = TAU * (k + 0.5) / 9
        parts.append(ball((0.86 * math.cos(a), 0.86 * math.sin(a), 2.03), (0.06, 0.06, 0.04), STEEL_LIGHT, "shine", around=6, rings=3))
    for r0, r1, h0, h1, c in ((0.55, 0.52, 2.06, 2.22, ORANGE), (0.52, 0.49, 2.22, 2.38, "#fff4e0"), (0.49, 0.47, 2.38, 2.50, ORANGE)):
        parts.append(turned([(r0, h0), (r1, h1)], (0, 0, 0), c, around=18))
    parts.append(dye(turned([(0.47, 2.48), (0.60, 2.52), (0.61, 2.72), (0.56, 2.75), (0.42, 2.75), (0.40, 2.60), (0.01, 2.60)], (0, 0, 0), "#e8742c", around=18), lambda p, n, c: mix(c, "#5a3230", 0.8 * (math.hypot(p.x, p.y) < 0.43))))
    # rivets and seams on the dome
    for a in (0.0, 2.1, 4.2):
        parts.append(rope([(q * math.cos(a - 1.57), q * math.sin(a - 1.57), h) for q, h in ((1.965, 0.36), (1.955, 0.75), (1.865, 1.10), (1.665, 1.42), (1.355, 1.70), (1.08, 1.84))], 0.018, "#c9a878", around=4, steps=1))
    # doors
    for turn, colour, shut in ((-0.62, BLUE, False), (0.62, ORANGE, True)):
        q = [(-0.44, 0.0), (0.44, 0.0), (0.44, 0.62)] + [(0.44 * math.cos(t), 0.62 + 0.44 * math.sin(t)) for t in np.linspace(0, math.pi, 8)[1:-1]] + [(-0.44, 0.62)]
        door = [dye(slab(q, -2.03, -1.6, STEEL if shut else "#39404e"), lambda p, n, c, shut=shut: mix(c, STEEL_LIGHT if shut else "#1f2430", 0.6 if shut and math.sin(p.z * 30) > 0 else 0.0))]
        frame = [(-0.50, 0.0), (-0.50, 0.62)] + [(-0.50 * math.cos(t), 0.62 + 0.50 * math.sin(t)) for t in np.linspace(0, math.pi, 9)[1:-1]] + [(0.50, 0.62), (0.50, 0.0)]
        door.append(rope([(x, -2.05, h) for x, h in frame], 0.12, colour, "shine", around=7, steps=1))
        if shut:
            for k in range(5):
                door.append(box((0, -2.04, 0.12 + 0.19 * k), (0.84 if k < 4 else 0.6, 0.03, 0.05), STEEL_DARK, bevel=0))
        else:
            door.append(box((0, -2.06, 0.015), (0.84, 0.36, 0.05), STEEL, bevel=0.01, segments=1))
        parts += [place(dye(o), turn=(0, 0, turn)) for o in door]
    parts += pipe([(-1.7, 0.35, 0.95), (-2.18, 0.30, 0.95), (-2.18, 0.30, 0.0)], 0.15, RED, 0.28, feet=(-1,))
    parts += pipe([(1.7, 0.35, 0.95), (2.18, 0.30, 0.95), (2.18, 0.30, 0.0)], 0.15, GREEN, 0.28, feet=(-1,))
    parts += pipe([(0, -1.8, 0.52), (0, -2.14, 0.52), (0, -2.14, 0.0)], 0.14, YELLOW, 0.22, feet=(-1,))
    trim(made("Machine", parts))
    for i, (turn, h, q, r, colour, back, teeth) in enumerate(((-0.60, 1.42, 1.66, 0.60, RED, "", 10), (0.60, 1.42, 1.66, 0.60, YELLOW, "M", 10), (0.0, 1.02, 1.90, 0.40, TEAL, "", 8), (-1.75, 1.50, 1.60, 0.60, TEAL, "M", 10), (1.75, 1.50, 1.60, 0.60, "#ffb52e", "", 10))):
        lift = {1.42: 0.72, 1.02: 0.30, 1.50: 0.80}[h]
        n = Vector((math.sin(turn) * math.cos(lift), -math.cos(turn) * math.cos(lift), math.sin(lift)))
        o = made("SpinY%s1Gear%d" % (back, i), matt(gear(r, 0.17, colour, teeth, 0.36, STEEL_LIGHT if i == 2 else ORANGE, plain=True)))
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(n)
        o.location = Vector((math.sin(turn) * q, -math.cos(turn) * q, h)) + n * 0.12
    puffs = [dye(ball((x, y, z), (r, r, r * 0.8), "#ffffff", around=9, rings=6), lambda p, n, c: mix("#c9dcec", "#ffffff", smooth(-0.5, 0.5, n.z))) for x, y, z, r in ((0.0, 0.0, 2.78, 0.33), (0.24, 0.10, 2.90, 0.24), (-0.20, 0.16, 2.88, 0.22))]
    made("SpinY1Puff", puffs)


def crane():
    """Its foot stands on wheels, the arm (SpinY1Arm) goes round high above."""
    gold, dark = "#ffc02e", "#d8922a"
    parts = [box((0, 0, 0.46), (1.9, 1.5, 0.34), gold, bevel=0.06, segments=1, edge="#ffe07a"), box((0, 0, 0.26), (1.6, 1.2, 0.14), dark, bevel=0)]
    for s in (-1, 1):
        for t in (-1, 1):
            w = [turned([(0.01, -0.13), (0.30, -0.13), (0.34, -0.07), (0.34, 0.07), (0.30, 0.13), (0.01, 0.13)], (0, 0, 0), "#43464f", around=14), turned([(0.15, 0.12), (0.13, 0.16), (0.01, 0.17)], (0, 0, 0), STEEL_LIGHT, around=8)]
            parts += [place(dye(o), (s * 0.86, t * 0.80, 0.34), (-t * math.pi / 2 * -1 if t > 0 else math.pi / 2, 0, 0)) for o in w]
    parts.append(turned([(0.60, 0.60), (0.58, 0.80), (0.48, 0.86), (0.01, 0.86)], (0, 0, 0), "#6fa3cf", "shine", around=14))
    w, top = 0.27, 2.75
    for s in (-1, 1):
        for t in (-1, 1):
            parts.append(box((s * w, t * w, (0.8 + top) / 2), (0.11, 0.11, top - 0.8), gold, bevel=0))
    for k in range(4):
        h0, h1 = 0.88 + 0.47 * k, 0.88 + 0.47 * (k + 1)
        for s in (-1, 1):
            for e in (-1, 1):
                parts.append(stick((-w * e, s * w, h0), (w * e, s * w, h1), 0.032, dark, around=4))
                parts.append(stick((s * w, -w * e, h0), (s * w, w * e, h1), 0.032, dark, around=4))
    trim(made("Crane", parts))
    arm = [turned([(0.42, 2.72), (0.42, 2.86), (0.01, 2.88)], (0, 0, 0), "#6fa3cf", "shine", around=14), box((0, 0, 3.05), (0.62, 0.56, 0.42), gold, bevel=0.06, segments=1, edge="#ffe07a")]
    for s in (-1, 1):
        arm.append(turned([(0.20, 0.0), (0.18, 0.05), (0.01, 0.06)], (0, 0, 0), STEEL_LIGHT, around=10))
        place(dye(arm[-1]), (0, s * 0.27, 3.06), (-s * math.pi / 2, 0, 0))
        arm.append(stick((0.18 * s, 0, 3.2), (0, 0, 3.85), 0.06, gold, around=5))
        arm.append(box((-1.45, s * 0.17, 3.02), (2.5, 0.08, 0.08), gold, bevel=0))
        arm.append(stick((-0.25, s * 0.17, 3.36), (-2.65, s * 0.10, 3.10), 0.04, gold, around=4))
        for k in range(6):
            x = -0.35 - 0.40 * k
            arm.append(stick((x, s * 0.17, 3.02), (x - 0.2, s * 0.17, 3.32 - 0.04 * k), 0.026, dark, around=4))
            arm.append(stick((x - 0.2, s * 0.17, 3.32 - 0.04 * k), (x - 0.4, s * 0.17, 3.02), 0.026, dark, around=4))
    arm.append(box((-2.68, 0, 3.04), (0.16, 0.44, 0.22), gold, bevel=0.03, segments=1))
    arm.append(box((0.75, 0, 3.05), (1.1, 0.26, 0.2), gold, bevel=0.03, segments=1))
    arm.append(box((1.35, 0, 3.0), (0.55, 0.62, 0.62), "#93a0ae", bevel=0.05, segments=1, edge="#c0cad4"))
    for q in ((-2.6, 0, 3.14), (1.3, 0, 3.3)):
        arm.append(stick((0, 0, 3.86), q, 0.022, "#4a4650", around=4))
    arm.append(stick((-2.45, 0, 3.0), (-2.45, 0, 2.50), 0.03, "#4a4650", around=4))
    arm.append(ball((-2.45, 0, 2.48), 0.09, STEEL_DARK, around=7, rings=5))
    for k in range(3):
        a = TAU * k / 3
        arm.append(stick((-2.45, 0, 2.48), (-2.45 + 0.32 * math.cos(a), 0.32 * math.sin(a), 2.16), 0.025, STEEL_DARK, around=4))
    arm.append(dye(turned([(0.01, 1.82), (0.46, 1.82), (0.50, 1.88), (0.50, 2.04), (0.44, 2.14), (0.16, 2.17), (0.01, 2.17)], (-2.45, 0, 0), gold, "shine", around=18), lambda p, n, c: mix(c, "#5a5f6c", 0.9 * (p.z < 1.89))))
    made("SpinY1Arm", arm)


# --- the town round the yard ---

def house(wall, roof, wide=3.0, deep=2.4, high=1.7, chimney="#c4694a"):
    dark, light = tone(roof, "#2a2040", 0.3), tone(roof, "#ffffff", 0.25)
    parts = [dye(box((0, 0, high / 2), (wide, deep, high), wall, bevel=0), lambda p, n, c: mix(c, "#b98d6a", 0.3 * smooth(0.9, 0.0, p.z)))]
    top = high + 1.0
    gable = [(-wide / 2, high), (wide / 2, high), (0, top)]
    parts.append(slab(gable, -deep / 2, deep / 2, wall))
    lean = math.atan2(top - high, wide / 2)
    long = math.hypot(top - high, wide / 2) + 0.35
    for s in (-1, 1):
        o = box((0, 0, 0), (long, deep + 0.5, 0.13), roof, bevel=0.03, segments=1, edge=light)
        dye(o, lambda p, n, c, s=s: mix(c, dark, 0.0 if s < 0 else 0.18))
        roofs = [o]
        for k in range(6):
            roofs.append(dye(box((0, (k - 2.5) * (deep + 0.4) / 6, 0.075), (long, 0.05, 0.05), dark, bevel=0)))
        for q in roofs:
            m = long / 2
            place(q, (s * (m * math.cos(lean) - 0.02), 0, top + 0.05 - m * math.sin(lean)), (0, s * lean, 0))
        parts += roofs
    for x in (-0.65, 0.65):
        q = [(-0.24, 0.0), (0.24, 0.0), (0.24, 0.42)] + [(0.24 * math.cos(t), 0.42 + 0.24 * math.sin(t)) for t in np.linspace(0, math.pi, 6)[1:-1]] + [(-0.24, 0.42)]
        for size, y, c in ((1.25, 0.03, "#fff4e0"), (1.0, 0.05, "#5f9fc8")):
            parts.append(place(dye(slab([(a * size, b * size - 0.06 * (size > 1)) for a, b in q], -deep / 2 - y, -deep / 2 + 0.05, c)), (x, 0, 0.7)))
        parts.append(box((x, -deep / 2 - 0.06, 1.02), (0.04, 0.03, 0.64), "#fff4e0", bevel=0))
        parts.append(box((x, -deep / 2 - 0.06, 1.02), (0.48, 0.03, 0.04), "#fff4e0", bevel=0))
    if chimney:
        parts.append(box((wide * 0.24, deep * 0.18, top - 0.05), (0.44, 0.44, 1.0), chimney, bevel=0))
        parts.append(box((wide * 0.24, deep * 0.18, top + 0.48), (0.58, 0.58, 0.14), COPING, bevel=0.03, segments=1))
        for x, h, r in ((0.0, 0.8, 0.24), (0.14, 1.12, 0.32), (0.34, 1.5, 0.38)):
            parts.append(dye(ball((wide * 0.24 + x, deep * 0.18, top + h), (r, r, r * 0.85), "#ffffff", around=8, rings=6), lambda p, n, c: mix("#c9dcec", "#ffffff", smooth(-0.6, 0.5, n.z))))
    return parts


def stacks():
    """Two striped chimneys and their smoke, a flat grey hall in front."""
    parts = [box((0, 0, 0.7), (3.2, 1.8, 1.4), "#a4b4c4", bevel=0.05, segments=1, edge=STEEL_LIGHT), box((0, 0, 1.48), (3.4, 2.0, 0.16), "#c3cfda", bevel=0.03, segments=1)]
    for x, tall in ((-0.75, 4.4), (0.75, 3.8)):
        rows = 6
        for k in range(rows):
            r0, r1 = 0.52 - 0.20 * k / rows, 0.52 - 0.20 * (k + 1) / rows
            parts.append(turned([(r0, 1.4 + (tall - 1.4) * k / rows), (r1, 1.4 + (tall - 1.4) * (k + 1) / rows)], (x, 0.1, 0), "#e8623c" if k % 2 == 0 else "#fff4e4", around=14))
        parts.append(dye(turned([(0.32, tall), (0.40, tall + 0.03), (0.40, tall + 0.2), (0.28, tall + 0.2), (0.26, tall + 0.05), (0.01, tall + 0.05)], (x, 0.1, 0), "#c9553a", around=14)))
        for dx, h, r in ((0.05, 0.42, 0.36), (0.32, 0.85, 0.50), (0.78, 1.30, 0.62)):
            parts.append(dye(ball((x + dx, 0.15, tall + h), (r, r * 0.9, r * 0.8), "#ffffff", around=10, rings=7), lambda p, n, c: mix("#bfd4e6", "#ffffff", smooth(-0.6, 0.5, n.z))))
    for k in range(4):
        parts.append(box((-1.15 + 0.77 * k, -0.92, 0.75), (0.42, 0.04, 0.55), "#5f9fc8", bevel=0))
    return parts


def tower():
    """The water tower."""
    parts = []
    for s in (-1, 1):
        for t in (-1, 1):
            parts.append(stick((s * 0.95, t * 0.95, 0.0), (s * 0.62, t * 0.62, 2.2), 0.09, WOOD, around=5))
        for e in (-1, 1):
            parts.append(stick((-0.9 * e, s * 0.9, 0.35), (0.68 * e, s * 0.68, 1.8), 0.05, WOOD_LIGHT, around=4))
            parts.append(stick((s * 0.9, -0.9 * e, 0.35), (s * 0.68, 0.68 * e, 1.8), 0.05, WOOD_LIGHT, around=4))
    parts.append(turned([(0.01, 2.15), (1.12, 2.15), (1.12, 2.28), (0.01, 2.28)], (0, 0, 0), STEEL, around=18))
    parts.append(dye(turned([(0.90, 2.28), (0.94, 2.35), (0.94, 3.45), (0.90, 3.5)], (0, 0, 0), "#7fb4d8", "shine", around=18), lambda p, n, c: mix(c, "#4d84b0", 0.5 * (abs(p.z - 2.9) < 0.0) + 0.3 * smooth(3.0, 2.3, p.z))))
    for h in (2.6, 3.1):
        parts.append(ring((0, 0, h), 0.95, 0.03, STEEL_DARK, count=18, around=4))
    parts.append(ring((0, 0, 2.62), 1.12, 0.03, STEEL_DARK, count=18, around=4))
    for k in range(12):
        a = TAU * k / 12
        parts.append(stick((1.12 * math.cos(a), 1.12 * math.sin(a), 2.28), (1.12 * math.cos(a), 1.12 * math.sin(a), 2.62), 0.02, STEEL_DARK, around=3))
    parts.append(dye(turned([(1.08, 3.44), (1.08, 3.50), (0.55, 3.95), (0.08, 4.25), (0.01, 4.28)], (0, 0, 0), "#e8623c", around=18), lambda p, n, c: mix(c, "#ffb084", 0.4 * max(0.0, n.z))))
    parts.append(ball((0, 0, 4.30), 0.10, YELLOW, around=7, rings=5))
    return parts


def bush():
    parts = []
    for x, y, h, r in ((-0.55, 0.0, 0.42, 0.62), (0.50, -0.05, 0.45, 0.66), (0.0, 0.25, 0.70, 0.72), (0.05, -0.35, 0.35, 0.50)):
        parts.append(dye(blob("bush", (r * 1.08, r, r * 0.9), (x, y, h), look("#5fae45"), around=10, rings=7), lambda p, n, c: mix(mix(c, "#38803c", smooth(0.7, 0.0, p.z)), "#a5dc62", 0.6 * max(0.0, n.z) * smooth(0.5, 1.2, p.z))))
    return parts


def surround(L):
    """The wall round the yard: pillars with lamps at the four starting places, low in front, two gates."""
    runs, now = [], []
    n = 420
    first = next(k for k in range(n) if math.dist(rim(TAU * k / n, 0.45), STAGES[2]) > STAGE + 0.25)

    def shut(a):  # the wall is closed here
        q = rim(a, 0.45)
        return all(math.dist(q, s) > STAGE + 0.25 for s in STAGES) and all(abs(a % TAU - g) > 0.085 for g in GATES)
    for k in range(first, first + n + 1):
        a = TAU * k / n
        if shut(a):
            now.append(a)
        elif now:
            runs.append((now[0], now[-1]))
            now = []
    if now:
        runs.append((now[0], now[-1]))
    for a0, a1 in runs:
        front = math.sin((a0 + a1) / 2) > 0
        q = rim_line(a0, a1, 0.45, 1.35)
        wall_ = 0.40 if front else 0.85
        for a, b in zip(q, q[1:]):
            L.add(bricks(a, b, 0.34, wall_))
        L.add(rail(q, wall_, wall_ + (0.28 if front else 0.55)))
    for i, (sx, sz) in enumerate(STAGES):
        m = 48
        ok = [k for k in range(m) if outside(sx + (STAGE + 0.2) * math.cos(TAU * k / m), sz + (STAGE + 0.2) * math.sin(TAU * k / m)) > 0.42]
        start = next(k for k in ok if (k - 1) % m not in ok)
        q = [(sx + (STAGE + 0.2) * math.cos(TAU * k / m), sz + (STAGE + 0.2) * math.sin(TAU * k / m)) for k in range(start, start + len(ok))]
        q = q[::2] + ([q[-1]] if len(q) % 2 == 0 else [])
        high = {0: 0.75, 1: 1.25, 2: 0.75, 3: 0.40}[i]
        for a, b in zip(q, q[1:]):
            L.add(bricks(a, b, 0.34, high))
        for x, z in (q[0], q[-1]):
            out = np.array((x, z)) - np.array((sx, sz))
            out = out / np.linalg.norm(out)
            front = z > 1
            L.add(pillar(float(x), float(z) + (0.25 if front and i == 3 else 0.0), 0.45 if front else 1.25, lamp=not front))
    for g in GATES:
        ends = [rim(g - 0.095, 0.5), rim(g + 0.095, 0.5)]
        for x, z in ends:
            L.add(pillar(x, z, 0.45, lamp=False))
        q = line(*ends, 0.5)[0:]
        n = len(q)
        L.add(rope([up(x, z, 0.42 + 0.26 * math.sin(math.pi * k / (n - 1))) for k, (x, z) in enumerate(q)], 0.05, STEEL_DARK, around=5, steps=2))
        L.add(rope([up(*ends[0], 0.12), up(*ends[1], 0.12)], 0.04, STEEL_DARK, around=4, steps=1))
        for k in range(1, 9):
            t = k / 9
            x, z = ends[0][0] * (1 - t) + ends[1][0] * t, ends[0][1] * (1 - t) + ends[1][1] * t
            L.add(stick(up(x, z, 0.06), up(x, z, 0.42 + 0.26 * math.sin(math.pi * t)), 0.03, STEEL_DARK, around=4))


def town(L):
    for name, x, z, turn, scale in (("house_red", -20.6, -11.6, 12, 1.25), ("house_blue", -25.2, -7.4, 20, 1.2), ("house_green", 23.0, -9.6, -15, 1.25), ("house_red", 26.6, -4.4, -18, 1.1), ("house_yellow", 13.2, -17.2, -5, 1.1),
                                    ("house_yellow", -10.2, -17.8, 6, 1.15), ("house_blue", -21.6, 14.2, -14, 1.3), ("house_red", 21.6, 14.4, 14, 1.3), ("house_green", 5.4, -19.4, 0, 1.0),
                                    ("stacks", -15.4, -15.6, 6, 1.15), ("tower", 17.8, -13.2, 0, 1.1), ("house_green", -28.0, 3.4, 10, 1.1), ("house_yellow", 28.2, 3.2, -10, 1.1)):
        L.prop(name, x, z, turn, scale)
    for x, z, s in ((-23.6, -4.2, 1.1), (-18.0, -11.4, 0.9), (-7.0, -15.6, 0.9), (7.6, -15.6, 1.0), (15.2, -13.2, 0.9), (20.4, -10.8, 0.9), (24.2, -5.8, 1.1), (24.6, 5.0, 1.2), (-24.6, 5.2, 1.2), (-17.4, 15.4, 1.1), (17.6, 15.6, 1.1),
                    (-6.6, 17.2, 1.0), (7.0, 17.4, 1.0), (-22.8, 9.6, 1.0), (22.8, 9.8, 1.0), (-13.0, -18.6, 1.2), (17.0, -17.0, 1.2)):
        L.prop("bush", x, z, x * 40 % 180, s)
    L.add(grass_tufts([(-22.4, 7.0), (22.6, 7.2), (-10.0, 15.2), (9.6, 15.4), (-24.0, 1.8), (24.2, -1.6), (-5.0, 15.8), (13.0, 16.0), (-19.8, 11.4)]))


def paint(L):
    """Lines on the floor."""
    seam = "#8d857d"
    L.floor += [strip(circle(0, 0, 9.3, 60, 0.80), 0.05, seam, 0.010, True)]
    for a, b in (((-15.4, 0), (-PLATE, 0)), ((PLATE, 0), (15.4, 0)), ((0, -8.5), (0, -PLATE)), ((0, PLATE), (0, 8.5))):
        L.floor.append(strip(line(a, b), 0.05, seam, 0.010))
    L.floor.append(strip(circle(0, 0, 6.05, 48), 0.13, TRACK, closed=True))
    s = 0.80
    for q in range(4):
        a0, a1 = q * math.pi / 2 + 0.23 + 0.03 * (q % 2), (q + 1) * math.pi / 2 - 0.23 - 0.03 * (1 - q % 2)
        a0, a1 = (a0, a1) if q % 2 == 0 else (q * math.pi / 2 + 0.26, (q + 1) * math.pi / 2 - 0.23)
        arc = [(s * A * math.cos(a0 + (a1 - a0) * k / 40), s * B * math.sin(a0 + (a1 - a0) * k / 40)) for k in range(41)]
        L.floor += [strip(arc[:13], 0.16, TRACK), strip(arc[28:], 0.16, TRACK)]
        for k in range(14, 27, 3):
            L.floor.append(strip(arc[k:k + 2], 0.16, TRACK))
        for x, z in (arc[0], arc[-1]):  # round the corner to the starting place
            to = (x + 1.0 * np.sign(x), z) if abs(x) > abs(z) else (x, z + 1.0 * np.sign(z))
            L.floor.append(strip(line((x, z), to, 0.4), 0.16, TRACK))
    for x, z in STAGES:
        L.floor.append(strip(circle(x, z, STAGE - 0.14, 40), 0.42, "#8d857d", 0.042, True))
        for k in range(22):
            arc = [(x + (STAGE - 0.14) * math.cos(TAU * (k + t) / 22), z + (STAGE - 0.14) * math.sin(TAU * (k + t) / 22)) for t in (0.05, 0.35, 0.65, 0.95)]
            L.floor.append(strip(arc, 0.34, ("#d3cbc0", "#c4bbb0", "#dcd4c8")[k * 7 % 3], 0.056))
        L.floor.append(strip(circle(x, z, 2.15, 32), 0.12, TRACK, 0.045, True))
    # the round floor under the machine: an orange edge, the dark way of the gears
    L.floor.append(strip(circle(0, 0, PLATE - 0.20, 56), 0.42, ORANGE, 0.108, True, lambda p, n, c: mix(c, "#ffb066", 0.5 * (math.hypot(p.x, p.y) > PLATE - 0.2))))
    L.floor.append(strip(circle(0, 0, ROAD, 56), 0.78, "#9a9490", 0.104, True))
    for k in range(56):
        a = TAU * k / 56
        L.floor.append(strip([((ROAD + q) * math.cos(a), (ROAD + q) * math.sin(a)) for q in (-0.30, 0.30)], 0.13, "#6f6c70", 0.112))
    for k in range(6):
        a = TAU * (k + 0.5) / 6
        L.floor.append(strip([(q * math.cos(a), q * math.sin(a)) for q in (2.2, 3.0, 3.85)], 0.04, "#aba096", 0.10))
    # steps in front, a plate at each side
    for k in range(3):
        L.floor.append(dye(box(up(0, PLATE + 0.22 + 0.30 * k, 0.045 - 0.018 * k), (1.9, 0.28, 0.07), "#d6cdc2", bevel=0.02, segments=1, edge="#f0e8dc")))
    for s in (-1, 1):
        L.floor.append(dye(box(up(s * 1.04, PLATE + 0.5, 0.05), (0.16, 1.1, 0.1), ORANGE, bevel=0.03, segments=1)))
        L.floor += patch(s * (PLATE + 0.55), 0, 1.2, 1.5, 0, ORANGE, 0.03)
    for x, z, w, d, t in ((-14.7, -4.0, 1.7, 1.5, 42), (13.9, 7.4, 1.5, 1.4, 40)):
        L.floor += patch(x, z, w, d, t, ORANGE, 0.03)
    for x, z in ((12.6, -11.0), (-5.0, 5.8), (5.6, -5.2), (-12.2, 9.3)):
        L.floor += patch(x, z, 1.0, 0.8, 12 * x % 50, "#9a938b", 0.012, bars=False)


def main():
    L = Land("factory", {"sky": ["#74c4ee", "#cfe9c4"], "ground": "#d8d0c6", "sun": "#fff2dc", "light": "#d3dff0", "leaf": "#ffffff"})
    for name, parts in (("steam", steam), ("cog_red", lambda: cog(RED)), ("cog_yellow", lambda: cog(YELLOW)), ("cog_teal", lambda: cog(TEAL)), ("stacks", stacks), ("tower", tower), ("bush", bush),
                        ("spool", spool), ("house_red", lambda: house("#f3e2c4", "#e2583f")), ("house_blue", lambda: house("#f0d9b4", "#4a86bd")),
                        ("house_green", lambda: house("#f7d98a", "#3f9f7a")), ("house_yellow", lambda: house("#f7dfa0", "#dd7a4e", chimney=None))):
        reset()
        L.save(name, parts(), cut=not name.startswith("cog"))
    for name, make in (("machine", machine), ("crane", crane)):
        reset()
        make()
        export("battle/factory_" + name)
    reset()
    L.floor = floor()
    paint(L)
    # the machine, gears roll round it
    L.prop("machine", 0, 0, height=0.08, fade=True)
    L.round(0, 0, MACHINE, 3.0)
    way = circle(0, 0, ROAD, 36)
    for k, colour in enumerate(("red", "yellow", "teal")):
        L.mover(way, 0.9, 1.4, 1.5, "cog_" + colour, k / 3)
    # belts: in from the left top and the right bottom, out to the other two corners
    for a, b in BELTS:
        L.belt(a, b, WIDE)
        L.floor += belt(a, b, WIDE)
    # brick walls beside the ends of the belts, pipes
    for a, b in (((-11.9, -4.1), (-9.9, -4.9)), ((-7.3, -7.7), (-5.5, -8.3)), ((7.3, -7.7), (5.4, -8.6)), ((7.1, 7.6), (5.2, 8.5)), ((10.2, 4.9), (12.3, 3.9)), ((-7.6, 8.0), (-5.7, 9.1)), ((-12.6, -1.7), (-12.6, 1.6)), ((12.6, -1.6), (12.6, 1.7))):
        L.wall(a, b, 0.5, 1.1, bricks(a, b, 0.46, 1.1))
    low_pipe(L, (9.9, -4.5), (12.0, -3.3), "#ffc22c")
    low_pipe(L, (-12.3, 4.0), (-10.2, 5.1), BLUE, second=RED)
    # crates and drums
    x, z = -2.1, -7.3
    L.round(x, z, 0.92, 1.5, pile(x, z, 4))
    L.round(x - 1.0, z - 0.1, 0.42, 1.0, drum(x - 1.02, z - 0.1, YELLOW))
    x, z = 2.9, -7.3
    L.block(x, z, 1.75, 0.85, 0, 1.4, crate(x + 0.42, z, 0.82, -5, color=PINE) + drum(x + 0.42, z, BLUE, 0.36, 0.75, low=0.82) + drum(x - 0.47, z, RED))
    x, z = -4.55, 9.2
    L.round(x, z, 0.92, 1.5, pile(x, z, -6))
    L.round(x + 0.75, z + 0.75, 0.42, 1.0, drum(x + 0.75, z + 0.75, RED))
    x, z = 2.3, 8.6
    L.round(x, z, 0.9, 1.5, pile(x, z, 8))
    L.round(x + 0.62, z + 0.85, 0.42, 1.0, drum(x + 0.62, z + 0.85, GREEN))
    L.round(x - 0.35, z + 1.0, 0.42, 1.0, drum(x - 0.35, z + 1.0, BLUE))
    L.block(-8.9, -0.3, 1.2, 1.2, 8, 1.2, crate(-8.9, -0.3, 1.2, 8, color=PINE))
    L.block(-13.4, 0.75, 0.9, 0.9, 0, 1.4, crate(-13.35, 0.75, 0.82, 4, color=PINE) + drum(-13.35, 0.75, GREEN, 0.34, 0.6, low=0.82))
    L.round(-11.9, -0.75, 0.42, 1.0, drum(-11.9, -0.75, RED))
    L.round(-11.85, 0.35, 0.32, 1.1, [turned([(0.34, 0.0), (0.34, 0.10), (0.24, 0.14)], up(-11.85, 0.35), YELLOW, "shine", around=12), turned([(0.24, 0.1), (0.25, 0.85), (0.31, 0.88), (0.31, 1.02), (0.22, 1.05), (0.01, 1.05)], up(-11.85, 0.35), "#a9b8c8", "shine", around=12)])
    L.block(13.4, 0.75, 0.9, 0.9, 0, 1.4, crate(13.35, 0.75, 0.82, -4, color=PINE) + drum(13.35, 0.75, YELLOW, 0.34, 0.6, low=0.82))
    L.round(13.32, -0.35, 0.42, 1.0, drum(13.32, -0.35, RED))
    # along the edge in the back
    x, z = -14.2, -7.1
    L.round(x, z, 0.92, 1.5, pile(x, z, 10))
    L.block(-13.2, -10.0, 1.3, 0.9, 30, 1.1, motor(-13.2, -10.0, 30) + pipe([up(-12.8, -10.2, 0.72), up(-11.2, -11.6, 0.72)], 0.26, BLUE, joints=[(0, 0.25)], feet=()))
    L.round(-14.3, -9.4, 0.42, 1.0, drum(-14.3, -9.4, BLUE))
    L.round(-11.75, -10.05, 0.42, 2.0)
    L.round(-10.85, -11.1, 0.42, 2.0)
    for q, c in (((-11.75, -10.05), RED), ((-10.85, -11.1), "#ffc22c")):
        L.add(pipe([up(*q), up(*q, 1.75), up(q[0] - 1.9, q[1] - 2.7, 1.75), up(q[0] - 1.9, q[1] - 2.7, 0.0)], 0.27, c, 0.6, [(1, 0.25), (0, 0.72)], feet=(0,)))
    for x, z, c in ((-6.75, -12.45, GREEN), (-5.7, -12.6, BLUE), (-4.65, -12.75, RED), (6.9, -12.45, YELLOW)):
        L.round(x, z, 0.42, 1.0, drum(x, z, c))
    L.block(5.7, -12.6, 1.0, 0.75, 0, 0.8, drum(5.7, -12.6, ORANGE, 0.36, 0.9, lying=8))
    # the crane, reels of cable, ropes
    L.prop("crane", 11.7, -7.9, 0, fade=True)
    L.block(11.7, -7.9, 2.1, 1.95, 0, 1.2)
    for x, z, s in ((16.2, -7.5, 1.0), (18.1, -5.55, 0.95)):
        L.prop("spool", x, z, 20, s)
        L.round(x, z, 0.95 * s, 1.1)
    L.round(19.3, -3.75, 0.55, 1.1, coil(19.3, -3.75, 0.52, 0.55) + coil(19.32, -3.75, 0.50, 0.5, low=0.55))
    # gears that lie about
    for x, z, r, c, n, t in ((-17.8, -5.2, 0.85, RED, 10, 0.1), (-18.95, -3.7, 0.62, BLUE, 9, 0.3), (-17.0, 6.75, 0.72, ORANGE, 9, 0.2), (-15.5, 8.45, 0.55, GREEN, 9, 0.0), (17.9, 5.75, 0.88, YELLOW, 11, 0.0), (16.55, 7.4, 0.70, TEAL, 10, 0.25)):
        L.round(x, z, r * 0.92, 0.4, lying(x, z, r, c, n, 0.32, t))
    L.add(lying(-16.45, 7.75, 0.32, BLUE, 8, 0.22, 0.2))
    L.round(-16.45, 7.75, 0.3, 0.4)
    x, z = -18.8, 4.75
    L.round(x, z, 0.75, 1.3, [place(dye(o), up(x, z, 0.78), (0, 1.15, 0.5)) for o in [place(dye(q), (0, 0, -0.45)) for q in spool(0.78, 0.9, 0.11)]])
    # low things along the edge in front
    L.block(-11.0, 11.0, 1.0, 1.35, -28, 0.7, drum(-11.35, 10.75, RED, 0.34, 0.9, lying=20) + drum(-10.65, 11.2, YELLOW, 0.34, 0.9, lying=24))
    L.block(-9.4, 11.75, 0.75, 0.75, 12, 0.7, crate(-9.4, 11.75, 0.68, 12, color=PINE))
    L.block(12.2, 10.55, 1.9, 0.75, 28, 0.7, drum(11.75, 10.75, RED, 0.34, 0.85, lying=28) + drum(12.7, 10.25, BLUE, 0.34, 0.85, lying=28))
    L.round(13.75, 9.55, 0.55, 0.6, coil(13.75, 9.55, 0.52, 0.55))
    # steam over the orange grates
    for k, (x, z) in enumerate(STEAM):
        L.floor += patch(x, z, 4.3, 3.9, 0, ORANGE, 0.03)
        L.hide([(x + a, z + b) for a, b in ((-0.75, -0.95), (0.5, -1.05), (-1.25, -0.1), (0.0, -0.15), (1.2, -0.25), (-0.85, 0.8), (0.4, 0.75), (1.25, 0.65))], "steam", 1.0, k + 1)
    surround(L)
    town(L)
    # the round plate that turns
    x, z = 9.3, 0.0
    disc = [turned([(1.55, 0.0), (1.55, 0.05), (1.50, 0.075), (1.22, 0.08), (1.20, 0.06), (0.42, 0.06), (0.40, 0.09), (0.01, 0.10)], up(x, z), "#8b929c", around=36)]
    dye(disc[0], lambda p, n, c: (mix(YELLOW, YELLOW, 0) if math.sin(9 * math.atan2(p.y + z, p.x - x)) > 0 else mix("#4b4e57", "#4b4e57", 0)) if math.hypot(p.x - x, p.y + z) > 1.215 else mix(c, STEEL_LIGHT, 0.7 * (math.hypot(p.x - x, p.y + z) < 0.41)))
    for k in range(8):
        a = TAU * k / 8
        disc.append(dye(box(up(x + 0.8 * math.cos(a), z + 0.8 * math.sin(a), 0.065), (0.5, 0.09, 0.03), "#6a717c", bevel=0, turn=(0, 0, -a))))
    made("SpinY1Plate", disc, up(x, z))
    L.write()


if __name__ == "__main__":
    main()
