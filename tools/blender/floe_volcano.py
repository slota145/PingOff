"""The warm corner of the bigger island of "the last one on the floe" (docs/references/floe_volcano.jpg): the crater, geysers, a hot spring, rocks, the bath
hut; and the motor sledge for two (docs/references/floe_sledge.jpg). Sizes: FloeLayout.KINDS; front = -Y, x of the game = x, z of the game = -y.
Usage: tools/blender/build.sh "floe_volcano.py [name ...]" """
import math
import os
import random
import sys

import bmesh
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floe_kit import M, SNOW, build, put  # noqa: E402
from floe_north import IRON, TAU, done, door, logs, mark, soft, turned  # noqa: E402
from floe_toys import ahead, spin  # noqa: E402
from shapes import _object, blob, linear, sheet, tube  # noqa: E402
from slide_kit import box, log  # noqa: E402

ROCKS = (("rock0", "#8f5f48"), ("rock1", "#7f523f"), ("rock2", "#9c6b51"))  # of the volcano
STONES = (("stone0", "#b79f86"), ("stone1", "#a58d78"), ("stone2", "#c4ae94"), ("stone3", "#a89c92"))  # round the pools
SAND = (("sand0", "#c08362"), ("sand1", "#b17354"), ("sand2", "#cb9170"))  # of the arch
BASALT, BASALT_TOP = (("basalt0", "#80736b"), ("basalt1", "#74685f"), ("basalt2", "#897b72")), ("basalttop", "#a39b98")
LAVA, LAVA_LIGHT, LAVA_DARK = ("glowlava", "#ff7a14"), ("glowlava2", "#ffd24a"), ("glowlava3", "#ff5a12")
WATER, FOAM, RIPPLE = ("water", "#4fd0d6"), ("foam", "#f4fdff"), ("ripple", "#c9f7f4")
OAK = (("oak0", "#cf8e52"), ("oak1", "#c08046"), ("oak2", "#d99b5f"))
ROOF = (("roof0", "#b06f40"), ("roof1", "#a16338"), ("roof2", "#bb7a49"))
BEAM = ("hutbeam", "#96592f")
STEEL, STEEL2 = ("steel", "#b4bcc8"), ("steel2", "#8c96a5")
YELLOW, DUCK = ("yellow", "#ffc730"), ("duck", "#ffd42e")
RED, ORANGE, BLUE = ("red", "#f04a3c"), ("orange", "#ff9430"), ("blue", "#5b9fd2")
WOOD, WOOD2 = ("sledgewood", "#c0864e"), ("sledgewood2", "#9a6236")
INK, WHITE = ("ink", "#262838"), ("white", "#ffffff")


# --- tools ---

def warm(obj):
    """Warm colours stay warm in the shade (see floe_toys.finish)."""
    layer = obj.data.color_attributes.active_color
    for v in obj.data.vertices:
        r, g, b, a = layer.data[v.index].color
        if a > 0.76 or r < 0.02:
            continue
        k = min(1.0, max(0.0, (r - b) / r * 1.3 - 0.2)) * (0.5 - 0.5 * v.normal.z)
        layer.data[v.index].color = (min(1.0, r * (1 + 0.65 * k)), g * (1 + 0.05 * k), b * (1 - 0.20 * k), a)
    return obj


def end(name, parts, behind=False, **more):
    """behind: the player sees it mostly from behind, in the shade; there yellow would turn olive."""
    obj = warm(done(name, parts, **more))
    if behind:
        layer = obj.data.color_attributes.active_color
        for v in obj.data.vertices:
            r, g, b, a = layer.data[v.index].color
            if a < 0.76 and r > 0.4 and 0.35 < g / r < 0.9 and b < r * 0.1:
                k = min(1.0, max(0.0, 0.25 + v.normal.y))
                layer.data[v.index].color = (r + (1 - r) * k, g * (1 - 0.30 * k), b, a)
    return obj


def split(part):
    """Hard edges: every side of a stone gets its own points."""
    form = bmesh.new()
    form.from_mesh(part.data)
    bmesh.ops.split_edges(form, edges=form.edges)
    form.to_mesh(part.data)
    form.free()
    return part


def stone(size, at, what, seed=0, turn=0.0, n=7, low=-0.4, rows=((0.90, None), (1.0, 0.30), (0.90, 0.78), (0.58, 1.0)), square=0.35, tilt=0.0, roll=0.0):
    """A soft stone, open below: half its width, half its depth, its height above the place. Dark at the foot, so that stones side by side stay apart."""
    rnd = random.Random(seed)
    wob = [rnd.uniform(0.92, 1.08) for _ in range(n)]
    verts, faces = [], []
    for k, h in rows:
        for i in range(n):
            a = TAU * (i + 0.5) / n
            c, s = math.cos(a), math.sin(a)
            q = (abs(c) ** (2 + 6 * square) + abs(s) ** (2 + 6 * square)) ** (-1 / (2 + 6 * square))
            verts.append((c * q * k * wob[i] * size[0], s * q * k * wob[i] * size[1], low if h is None else h * size[2]))
    for j in range(len(rows) - 1):
        faces += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    faces.append(tuple((len(rows) - 1) * n + i for i in range(n)))
    part = mark(_object("stone", verts, faces, M(what)), "shade", lambda p: 0.38 if p.z < size[2] * 0.12 else 0.16 if p.z < size[2] * 0.5 else -0.05)
    return put(part, at, turn, 1.0, tilt, roll)


def snow(at, size, high=0.10, seed=0, n=10, planes=None, turn=0.0, tilt=0.0, roll=0.0, mid=0.66):
    """A flat patch of snow with a soft wavy edge. planes = [(nx, ny, how far)]: beyond them it hangs down the side."""
    rnd = random.Random(seed)
    f, g = rnd.uniform(0, 6), rnd.uniform(0, 6)
    verts = []
    for k, h, thick in ((1.0, 0.0, 0.01), (0.93, 0.75, 0.05), (mid, 1.0, 0.06)):
        for i in range(n):
            a = TAU * i / n
            q = k * (1 + 0.16 * math.sin(3 * a + f) + 0.09 * math.sin(5 * a + g))
            x, y, z = q * size[0] * math.cos(a), q * size[1] * math.sin(a), h * high
            verts.append((x, y, z, thick))
    verts.append((0, 0, high, 0.06))
    c, s = math.cos(turn), math.sin(turn)
    out = []
    for x, y, z, thick in verts:
        if planes:
            x, y = at[0] + x * c - y * s, at[1] + x * s + y * c
            for nx, ny, d in planes:
                over = x * nx + y * ny - d
                if over > 0:
                    x, y = x - nx * (over - min(over, thick)), y - ny * (over - min(over, thick))
                    z -= max(0.0, over - thick) * 1.25
            z += at[2]
        out.append((x, y, z))
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)]
    faces += [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]
    part = _object("snow", out, faces, M(SNOW))
    return part if planes else put(part, at, turn, 1.0, tilt, roll)


def arc(r, a0, a1, wide, z, what, n=5):
    """A thin light bow on the water, pointed at both ends."""
    verts = []
    for i in range(n + 1):
        a, w = a0 + (a1 - a0) * i / n, wide * math.sin(math.pi * i / n) / 2 + 0.004
        verts += [((r - w) * math.cos(a), (r - w) * math.sin(a), z), ((r + w) * math.cos(a), (r + w) * math.sin(a), z)]
    return _object("arc", verts, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], M(what))


def run(points, wide, what, high=0.08, up=(0, 0, 1)):
    """Something thick that flows: a bulging band along the points; wide: one number per point, both ends round."""
    pts = [np.array(p, float) for p in points]
    verts, n = [], len(pts)
    for i, p in enumerate(pts):
        d = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
        d /= np.linalg.norm(d)
        side = np.cross(d, up)
        side /= np.linalg.norm(side)
        out = np.cross(side, d)
        for k, h in ((-1, -0.6), (-0.6, 0.8), (0, 1), (0.6, 0.8), (1, -0.6)):
            verts.append(tuple(p + side * k * wide[i] / 2 + out * h * high))
    return _object("run", verts, [(5 * i + k, 5 * i + k + 1, 5 * i + k + 6, 5 * i + k + 5) for i in range(n - 1) for k in range(4)], M(what))


def blend(a, b, k):
    k = min(1.0, max(0.0, k))
    return np.array(a) * (1 - k) + np.array(b) * k


# --- the volcano ---

def crater():
    n, lumps = 52, 13
    rnd = random.Random(5)
    tall = [rnd.uniform(0.46, 0.80) for _ in range(lumps)]
    tall[3] = tall[8] = 0.90

    def which(a):
        """Rocks of different width: number of the rock and how far along it."""
        return ((a + 0.13 * math.sin(3 * a + 0.7) + 0.09 * math.sin(5 * a + 2)) / TAU * lumps) % lumps

    def rim(a):
        """Height of the rim and how deep the groove between two rocks is at this angle (0 = the front)."""
        k = which(a)
        i, t = int(k), k % 1.0
        bow = math.sin(math.pi * t) ** 0.45
        h = tall[i] * (0.62 + 0.38 * bow)
        gap = min(abs(a), TAU - abs(a))
        open_ = min(1.0, max(0.0, (gap - 0.31) / 0.16))
        return 0.15 + (h - 0.15) * open_ * open_ * (3 - 2 * open_), bow * open_
    rows = ((2.50, -0.12), (2.56, 0.70), (2.86, 1.0), (3.35, 0.93), (3.82, 0.45), (4.02, -0.45), (4.40, -1.60))
    verts, shade = [], []
    for j, (r, q) in enumerate(rows):
        for i in range(n):
            a = TAU * i / n
            h, bow = rim(a)
            z = q * h if q > 0 else q
            part = int(which(a))
            w = r + (bow - 0.6) * (0.0, -0.14, -0.12, 0.12, 0.34, 0.38, 0.14)[j] + 0.13 * math.sin(part * 2.3) * (2 < j < 6)
            verts.append((w * math.sin(a), -w * math.cos(a), z))
            shade.append((0.25 if j in (0, 6) else 0.0) + 0.50 * (1 - bow) ** 0.7 + (-0.22 if j in (2, 3) else 0.0) + 0.09 * math.sin(part * 4.1))
    faces = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(len(rows) - 1) for i in range(n)]
    wall = _object("rim", verts, [f[::-1] for f in faces], M(ROCKS[0]))
    if wall.data.polygons[n * 3].normal.z < 0:
        wall.data.flip_normals()
    layer = wall.data.attributes.new("shade", "FLOAT", "POINT")
    layer.data.foreach_set("value", shade)
    parts = [wall, spin([(LAVA, [(2.72, 0.0), (2.1, 0.0), (1.2, 0.0), (0.0, 0.0)])], 26)]
    for x, y, r in ((0.5, 0.4, 0.42), (-0.9, 0.7, 0.30), (-0.5, -0.8, 0.36), (1.3, -0.5, 0.27), (0.9, 1.5, 0.24), (-1.6, -0.3, 0.22), (0.2, -1.7, 0.24)):
        parts.append(put(turned([(1.0, 0.0), (0.72, 0.22), (0.0, 0.32)], LAVA_LIGHT, 8), (x, y, 0.0), 0, (r, r, r * 0.8)))
    parts.append(run([(0, -2.2, -0.02), (0, -2.55, 0.14), (0.03, -3.3, 0.19), (0.04, -3.82, 0.09), (0.05, -4.14, -0.52), (0.10, -4.38, -1.22), (0.12, -4.62, -1.80)], [1.9, 1.75, 1.45, 1.15, 0.92, 0.72, 0.34], LAVA, 0.10))
    for degrees, wide, stop in ((112, 0.44, 7), (236, 0.36, 6)):
        a = math.radians(degrees)
        h = rim(a)[0]
        way = [(2.36, 0.03), (2.46, h * 0.86), (2.84, h * 1.06), (3.42, h * 0.98), (3.95, h * 0.45), (4.17, -0.55), (4.36, -1.15)][:stop]
        parts.append(run([(r * math.sin(a), -r * math.cos(a), z) for r, z in way], [wide * k for k in (1.5, 1.2, 1.0, 1.0, 0.9, 1.0, 0.45)[:stop]], LAVA, 0.07))

    for i, (degrees, r, z, w) in enumerate(((38, 4.10, -0.85, 0.50), (78, 4.18, -1.05, 0.42), (171, 4.12, -0.90, 0.52), (318, 4.10, -0.80, 0.46))):  # loose rocks on the slope
        a = math.radians(degrees)
        parts.append(stone((w, w * 0.8, w * 0.95), (r * math.sin(a), -r * math.cos(a), z), ROCKS[i % 3], i + 2, a, 5, -0.8))

    def hot(p, c):
        r = math.hypot(p.x, p.y)
        if c[0] < 0.95 or c[1] > 0.6:
            return c
        if r < 2.75 and p.z < 0.05:
            return blend(linear("#ffc23a"), linear("#ff5e10"), r / 2.5 + 0.18 * math.sin(5 * math.atan2(p.y, p.x)) * (r > 1))
        return blend(linear("#ffb52e"), linear("#ff4a10"), (0.5 - p.z) / 2.2 + 0.1)
    return end("crater", parts, foot=0.0, tint=hot)


def pool(r, z, middle, edge, n=24):
    """Water with a light middle; the colours come from calm()."""
    part = spin([(WATER, [(r, z), (r * 0.72, z), (r * 0.36, z), (0.0, z)])], n)
    return part, lambda p, c: blend(linear(middle), linear(edge), (math.hypot(p.x, p.y) / r - 0.15) / 0.8) if abs(p.z - z) < 1e-4 and abs(c[0] - c[1]) > 0.1 and c[0] < 0.4 else c


def geyser():
    parts = []
    n = 15
    for i in range(n):
        a = TAU * i / n
        parts.append(stone((0.25, 0.445, 0.53 - 0.05 * ((i * 7) % 3) / 2), (2.06 * math.cos(a), 2.06 * math.sin(a), 0), STONES[(i * 3) % 4], i, a, 6, -0.3, rows=((1.0, None), (1.0, 0.62), (0.60, 1.0))))
    # snow round it, broken by low stones
    verts, m = [], 30
    for r, z in ((2.98, -0.32), (2.80, 0.05), (2.42, 0.17), (2.2, 0.17)):
        verts += [(r * k * math.cos(a), r * k * math.sin(a), z) for a in np.linspace(0, TAU, m, endpoint=False) for k in (1 + (0.035 * math.sin(7 * a) + 0.02 * math.sin(4 * a + 1) if r > 2.5 else 0),)]
    parts.append(_object("snow", verts, [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(3) for i in range(m)], M(SNOW)))
    for i, a in enumerate((-1.95, -0.85, 0.5, 2.3)):
        parts.append(stone((0.24, 0.42, 0.20), (2.72 * math.cos(a), 2.72 * math.sin(a), 0), STONES[i], i + 3, a, 5, -0.35, rows=((1.0, None), (1.0, 0.5), (0.7, 1.0))))
    water, calm = pool(1.9, 0.35, "#a3efe8", "#2fb0bd", 16)
    parts.append(water)
    parts.append(put(turned([(0.78, 0.0), (0.66, 0.10), (0.40, 0.07), (0.0, 0.09)], FOAM, 14, 0.10, 7), (0, 0, 0.352)))
    for r, a, w in ((1.15, 0.3, 0.09), (1.10, 2.5, 0.08), (1.18, 4.4, 0.09), (1.5, 1.4, 0.08), (1.48, 3.5, 0.08), (1.5, 5.5, 0.08)):
        parts.append(arc(r, a, a + 1.25, w, 0.358, RIPPLE, 4))
    return end("geyser", parts, tint=calm)


def geyser_jet():
    n, rows = 14, ((0.0, 0.45), (0.5, 0.36), (1.6, 0.36), (3.0, 0.46), (4.2, 0.66), (4.95, 0.95))
    verts = []
    for z, r in rows:
        verts += [(r * (1 + 0.07 * (i % 2)) * math.cos(TAU * i / n), r * (1 + 0.07 * (i % 2)) * math.sin(TAU * i / n), z) for i in range(n)]
    parts = [_object("column", verts, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rows) - 1) for i in range(n)], M(WATER))]
    parts.append(blob("cloud", (0.86, 0.86, 0.72), (0, 0, 5.32), M(FOAM), around=9, rings=6))
    for i in range(6):
        a = TAU * i / 6 + 0.3
        s = 0.62 + 0.10 * (i % 2)
        parts.append(blob("cloud", (s, s, s * 0.80), (0.95 * math.cos(a), 0.95 * math.sin(a), 4.95 + 0.18 * (i % 2)), M(FOAM), around=7, rings=4))
    for i in range(8):
        a = TAU * i / 8 + 0.2
        r, z = 1.35 + 0.35 * (i * 3 % 4) / 3, 3.7 + 1.9 * (i * 5 % 8) / 7
        parts.append(put(turned([(0.0, -0.11), (0.10, -0.05), (0.09, 0.05), (0.0, 0.26)], ("drop", "#c4f6f4"), 5), (r * math.cos(a), r * math.sin(a), z), a, 1.15, 0, 0.7))

    def streaks(p, c):
        r = math.hypot(p.x, p.y)
        if p.z > 4.96 or c[0] > 0.5 or r > 1.02:
            return c if r < 0.1 or p.z < 4.6 or c[0] < 0.5 else blend(linear("#9fe6ee"), c, (p.z - 4.35) / 0.75)
        i = round(math.atan2(p.y, p.x) / TAU * n) % n
        return blend(linear(("#6fdcdc", "#f0fffd", "#8be6e4", "#c9f7f4", "#66d6d8", "#f4fffe", "#a0ece8")[i % 7]), linear("#effdff"), 0.55 - p.z * 1.1)
    obj = end("geyser_jet", parts, foot=0.0, tint=streaks)
    return obj


def spring():
    parts, n = [], 17
    rnd = random.Random(3)
    for i in range(n):
        a = TAU * (i + 0.5) / n + rnd.uniform(-0.03, 0.03)
        h = 0.47 + 0.08 * ((i * 5) % 4) / 3
        parts.append(stone((0.37 + rnd.uniform(-0.03, 0.03), 0.575, h), (3.06 * math.cos(a), 3.06 * math.sin(a), 0), STONES[(i * 3 + i // 4) % 4], i + 20, a, 7, -0.4, rows=((0.94, None), (1.0, 0.45), (0.88, 0.84), (0.55, 1.0)), square=0.25))
    water, calm = pool(2.92, 0.40, "#a5f5e6", "#35bcc4", 24)
    water.data.materials[0] = M(("glowwater", "#4fd0d6"))
    parts.append(water)
    light = ("glowripple", "#dcfff8")
    for r, a, w, long_ in ((0.42, 0.4, 0.07, 3.0), (0.80, 3.2, 0.08, 2.4), (1.2, 0.2, 0.09, 1.5), (1.25, 2.4, 0.09, 1.2), (1.7, 4.1, 0.09, 1.2), (1.75, 1.2, 0.08, 0.9), (2.15, 5.6, 0.08, 0.8), (2.2, 2.7, 0.08, 0.9), (2.3, 0.4, 0.07, 0.6)):
        parts.append(arc(r, a, a + long_, w, 0.406, light))
    return end("spring", parts, tint=calm)


def rough(size, at, what, seed, r=0.16, turn=0.0, roll=0.0, tilt=0.0, much=0.08):
    """A squared stone with broad round edges, a little crooked."""
    part = soft(size, (0, 0, 0), what, r)
    rnd = random.Random(seed)
    k = [rnd.uniform(-much, much) for _ in range(8)]
    for v in part.data.vertices:
        p = v.co
        i = (p.x > 0) + 2 * (p.y > 0) + 4 * (p.z > 0)
        p.x += k[i] * size[0] * 0.5
        p.y += k[(i + 3) % 8] * size[1] * 0.5
    mark(part, "shade", lambda p: 0.28 if p.z < -size[2] * 0.36 else -0.04)
    return put(part, at, turn, 1.0, tilt, roll)


def rock_arch():
    parts = []
    for s in (-1, 1):
        for k, (w, d, z0, z1, dx) in enumerate(((1.95, 1.75, -0.4, 1.10, 0.02), (1.72, 1.55, 1.02, 2.22, 0.0), (1.66, 1.60, 2.14, 3.34, -0.05))):
            parts.append(rough((w, d, z1 - z0), (s * (2.6 + dx), 0, (z0 + z1) / 2), SAND[(k + (s > 0)) % 3], k * 3 + (s > 0), 0.24, turn=0.10 * s * (k - 1)))
        for i, (x, y, w, h) in enumerate(((0.80, -0.62, 0.44, 0.62), (-0.05, -0.98, 0.38, 0.34), (0.82, 0.60, 0.42, 0.48))):
            parts.append(stone((w, w * 0.92, h), (s * (2.6 + x), y, 0), SAND[(i + 2 * (s > 0)) % 3], i + 5 * (s > 0), i, 5, -0.4, square=0.6))
            parts.append(snow((s * (2.6 + x), y, h - 0.03), (w * 0.86, w * 0.80), 0.12, i + s, 6))
    # the beam: a long slab and a block on its right end, flat on top
    parts += [rough((4.75, 1.60, 1.0), (-0.86, 0, 3.70), SAND[2], 11, 0.24, much=0.03), rough((1.85, 1.66, 1.0), (2.32, 0, 3.70), SAND[0], 13, 0.24, much=0.03)]
    planes = [(0, -1, 0.80), (0, 1, 0.80), (1, 0, 3.22), (-1, 0, 3.22)]
    parts += [snow((-1.95, -0.10, 4.185), (1.25, 0.86), 0.05, 2, 12, planes), snow((2.05, -0.12, 4.185), (1.10, 0.84), 0.05, 5, 11, planes), snow((0.35, 0.45, 4.185), (0.5, 0.30), 0.04, 8, 7, planes)]
    return end("rock_arch", parts)


HEX = [(math.cos(TAU * (i + 0.5) / 6), math.sin(TAU * (i + 0.5) / 6)) for i in range(6)]


def basalt():
    parts = []
    for k, (x, z, r, top) in enumerate(((0.0, 1.35, 0.85, 1.2), (-1.3, 0.0, 0.85, 2.3), (1.3, 0.1, 0.85, 2.6), (0.0, -1.0, 0.95, 3.6))):
        flat = r * 0.955  # from the middle to a side
        big, turn = flat / math.cos(math.pi / 6), (0.0, 0.12, -0.08, 0.05)[k]
        ring = lambda q, h: [(q * math.cos(TAU * i / 6 + turn), q * math.sin(TAU * i / 6 + turn), h) for i in range(6)]  # noqa: E731
        verts = ring(big, -0.45) + ring(big, top * 0.45) + ring(big, top - 0.09) + ring(big - 0.10, top)
        faces = [(j * 6 + i, j * 6 + (i + 1) % 6, (j + 1) * 6 + (i + 1) % 6, (j + 1) * 6 + i) for j in range(3) for i in range(6)]
        pillar = split(_object("pillar", verts, faces, M(BASALT[k % 3])))
        light = pillar.data.attributes.new("shade", "FLOAT", "POINT")
        for f in pillar.data.polygons:
            j, i = f.index // 6, f.index % 6
            for v in f.vertices:
                h = pillar.data.vertices[v].co.z
                light.data[v].value = -0.55 if j == 2 else (0.0, 0.16, 0.05, 0.22, -0.06, 0.12)[(i + k) % 6] + 0.24 * (1 - max(h, 0) / top)
        parts.append(put(pillar, (x, -z, 0)))
        parts.append(put(_object("top", ring(big - 0.10, top), [tuple(range(6))], M(BASALT_TOP)), (x, -z, 0)))
        # a crack from the edge down the front
        for a, long_ in ((-2.2 + 0.4 * k, 0.5), (-0.7, 0.35)):
            side = round((a - turn) / (TAU / 6) - 0.5)
            m = TAU * (side + 0.5) / 6 + turn
            nx, ny = math.cos(m), math.sin(m)
            line = [((0.10, 0.0), (0.0, -0.09)), ((0.14, 0.05), (0.03, -0.30 * long_ * top)), ((0.06, 0.02), (-0.05, -0.62 * long_ * top)), ((0.02, 0.02), (0.02, -long_ * top))]
            pts = []
            for j, ((w, _), (dx, dz)) in enumerate(line):
                q = flat + 0.012
                for e in (-1, 1):
                    u = 0.12 + dx + e * w / 2
                    pts.append((x + nx * q - ny * u, -z + ny * q + nx * u, top - 0.09 + dz + (0.0 if j else 0.09)))
            crack = _object("crack", pts, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(3)], M(("crack", "#38363f")))
            if crack.data.polygons[1].normal.dot((nx, ny, 0)) < 0:
                crack.data.flip_normals()
            parts.append(crack)
        planes = [(math.cos(TAU * (i + 0.5) / 6 + turn), math.sin(TAU * (i + 0.5) / 6 + turn), 0) for i in range(6)]
        planes = [(a, b, a * x - b * z + flat) for a, b, _ in planes]
        a = (0.9, 2.4, 0.7, 2.2)[k]
        parts.append(snow((x + r * 0.66 * math.cos(a), -z + r * 0.66 * math.sin(a), top), (r * 0.46, r * 0.62), 0.035, k, 9, planes, a))
        parts.append(snow((x + r * 0.55 * math.cos(a - 2.3), -z + r * 0.55 * math.sin(a - 2.3), top), (0.13, 0.10), 0.03, k + 4, 5))
    for i, (x, y, w, h) in enumerate(((-0.95, -1.55, 0.50, 0.34), (0.0, -2.28, 0.42, 0.20), (0.95, -1.50, 0.52, 0.40), (2.08, -0.62, 0.44, 0.30), (2.05, 0.55, 0.46, 0.36), (1.10, 1.45, 0.52, 0.42), (-1.10, 1.40, 0.55, 0.40), (-2.05, 0.50, 0.44, 0.34), (-2.02, -0.65, 0.46, 0.28))):
        parts.append(stone((w, w * 0.9, h), (x, y, 0), BASALT[(i + 2) % 3], i, i * 0.8, 5, -0.4, square=0.1, rows=((1.0, None), (1.0, 0.62), (0.74, 1.0))))
        if i in (0, 2, 4, 6, 7):
            parts.append(snow((x * 1.02, y * 1.02, h - 0.02), (w * 0.86, w * 0.66), 0.09, i, 7, turn=math.atan2(y, x) + 1.57))
    return end("basalt", parts)


def round_window(at, turn=0.0, r=0.30, n=10):
    """A round window in a wooden ring, looking to -Y before it is turned."""
    glass = spin([(("pane", "#6fb6cf"), [(r, 0.05), (0.0, 0.05)])], n)
    shine = _object("shine", [(-0.13, -0.10, 0.056), (-0.05, -0.17, 0.056), (0.17, 0.12, 0.056), (0.09, 0.18, 0.056)], [(0, 1, 2, 3)], M(("paneshine", "#c4ecf4")))
    return [put(ahead(p), at, turn) for p in (turned([(r + 0.13, 0.0), (r + 0.12, 0.10), (r - 0.01, 0.11), (r - 0.01, 0.04)], BEAM, n), glass, shine)]


def bath_hut():
    half, deep, high, peak = 1.98, 1.72, 2.20, 3.36
    parts = [box((2 * half - 0.06, 2 * deep - 0.06, 0.5), (0, 0, -0.16), ("base", "#8b8791"))]
    for turn in (0.0, math.pi):
        parts += [put(p, (0, -deep if turn == 0 else deep, 0), turn) for p in logs(half, 0.08, high, 6, peak, OAK)]
    for s in (-1, 1):
        parts += [put(p, (s * half, 0, 0), s * math.pi / 2) for p in logs(deep, 0.08, high, 6, 0.0, OAK)]
        for y in (-1, 1):
            parts.append(soft((0.26, 0.26, high + 0.1), (s * half, y * deep, high / 2 + 0.05), BEAM, 0.05))
            parts.append(stone((0.24, 0.24, 0.24), (s * half, y * deep, 0), ("foot", "#a3a0a8"), s + y, 0, 6, square=1.0, rows=((1.0, None), (1.0, 0.8), (0.8, 1.0))))
    parts.append(box((2 * half + 0.1, 0.12, 0.17), (0, -deep - 0.04, high + 0.02), BEAM))
    # the roof: boards from the ridge to the eaves
    out, eave, ridge = 2.50, 2.02, 3.58
    slope, length = math.atan2(ridge - eave, out), math.hypot(out, ridge - eave)
    for s in (-1, 1):
        for i in range(7):
            long_ = length + 0.07 * ((i * 5) % 3) - 0.05
            m = long_ / 2
            parts.append(mark(box((long_, 4.36 / 7 - 0.025, 0.11), (s * m * math.cos(slope), -2.18 + 4.36 * (i + 0.5) / 7, ridge - m * math.sin(slope)), ROOF[(i * 2 + (s > 0)) % 3], roll=s * slope), "shade", lambda p: 0.10 if abs(p.x) < 0.3 else 0.0))
        for y in (-1, 1):
            parts.append(soft((length + 0.06, 0.13, 0.24), (s * out * 0.5, y * 2.20, (eave + ridge) / 2 - 0.03), BEAM, 0.05, roll=s * slope))
    for y in (-1, 1):
        parts.append(soft((0.26, 0.20, 0.42), (0, y * 2.22, ridge + 0.02), OAK[1], 0.05))
    parts.append(tube("ridge", [(0.04 * math.sin(y * 4), y, ridge + 0.05) for y in (-2.02, -1.3, -0.4, 0.5, 1.4, 2.1)], [0.16, 0.26, 0.22, 0.29, 0.24, 0.17], M(SNOW), around=7, steps=2, wide=1.5))

    def on_roof(s, along, y, size, seed, turn=0.0, n=10):
        """Snow lying on one side of the roof."""
        at = (s * along * math.cos(slope), y, ridge - along * math.sin(slope) + 0.055)
        return put(put(snow((0, 0, 0), size, 0.12, seed, n), (0, 0, 0), turn), at, 0, 1, 0, s * slope)
    parts += [on_roof(1, 1.95, -1.15, (0.52, 0.80), 3), on_roof(1, 2.45, 1.35, (0.50, 0.62), 6), on_roof(1, 1.1, -0.35, (0.16, 0.20), 9, 0, 7), on_roof(-1, 1.9, 0.75, (0.66, 0.95), 4),
              on_roof(1, 0.55, 0.9, (0.62, 0.8), 8), on_roof(-1, 0.55, -0.8, (0.62, 0.9), 2)]
    # door with a round window, two steps
    parts += [put(p, (-0.42, -deep - 0.06, 0.16)) for p in door(1.12, 1.66, (OAK[0], OAK[2]))]
    parts += round_window((-0.42, -deep - 0.09, 1.28), 0, 0.17, 9)
    parts += [soft((1.55, 0.36, 0.42), (-0.42, -deep - 0.17, -0.03), OAK[1], 0.05), soft((1.70, 0.34, 0.32), (-0.42, -deep - 0.40, -0.10), OAK[0], 0.05)]
    for y in (-0.72, 0.62):
        parts += round_window((half + 0.03, y, 1.24), math.pi / 2, 0.27)
    parts += round_window((-half - 0.03, 0.0, 1.20), -math.pi / 2, 0.29, 9)
    # the bench at the side
    for x in (half + 0.16, half + 0.35):
        parts.append(box((0.17, 2.1, 0.08), (x, -0.1, 0.50), OAK[0]))
    parts += [box((0.34, 0.12, 0.85), (half + 0.25, y, 0.04), OAK[1]) for y in (-0.95, 0.75)]
    # the lamp under the roof
    x, y = -1.62, -deep - 0.32
    parts += [log((x, -deep, 1.92), (x, y - 0.03, 1.98), 0.035, IRON, 4), log((x, y, 1.98), (x, y, 1.80), 0.02, IRON, 4),
              put(turned([(0.03, 0.0), (0.13, 0.02), (0.13, 0.07)], IRON, 6), (x, y, 1.36)), put(turned([(0.10, 0.06), (0.15, 0.32)], ("glowlamp", "#ffd98a"), 6), (x, y, 1.36)), put(turned([(0.21, 0.31), (0.18, 0.37), (0.0, 0.48)], IRON, 6), (x, y, 1.36))]
    # the chimney of the stove
    parts.append(put(spin([(STEEL2, [(0.18, -0.03), (0.21, 0.0), (0.21, 0.07), (0.17, 0.10)])], 9), (1.0, 0.75, ridge - 0.22)))
    parts += [box((0.52, 0.52, 0.12), (1.0, 0.75, ridge - 1.0 * math.tan(slope) + 0.08), STEEL2, roll=slope),
              put(spin([(STEEL, [(0.17, -0.3), (0.17, 0.98)]), (("soot", "#40404c"), [(0.12, 0.98), (0.12, 1.10)]), (STEEL2, [(0.12, 1.08), (0.31, 1.08)]), (STEEL, [(0.31, 1.08), (0.0, 1.32)])], 9), (1.0, 0.75, ridge - 0.68))]
    return end("bath_hut", parts)


def lava_rock():
    """Plates of dark stone over glowing lava: the cells round 30 points on a ball."""
    rng = np.random.default_rng(8)
    pts = rng.normal(size=(30, 3))
    for _ in range(300):  # they push each other away until they lie evenly
        pts /= np.linalg.norm(pts, axis=1, keepdims=True)
        away = pts[:, None] - pts[None]
        far = np.linalg.norm(away, axis=2) + np.eye(len(pts))
        pts = pts + 0.02 * (away / far[..., None] ** 3).sum(axis=1)
    pts = pts + rng.uniform(-0.09, 0.09, pts.shape)
    pts = list(pts / np.linalg.norm(pts, axis=1, keepdims=True))
    form = bmesh.new()
    for p in pts:
        form.verts.new(p)
    form.verts.index_update()
    bmesh.ops.convex_hull(form, input=form.verts)
    bmesh.ops.triangulate(form, faces=form.faces)
    cells = [[] for _ in pts]
    for f in form.faces:
        a, b, c = (np.array(v.co) for v in f.verts)
        n = np.cross(b - a, c - a)
        n /= np.linalg.norm(n)
        n = n if n.dot(a) > 0 else -n
        for v in f.verts:
            cells[v.index].append(n)
    form.free()
    R, middle = 1.19, np.array((0, 0, 1.0))
    parts = [put(blob("lava", (R * 0.955,) * 3, (0, 0, 0), M(LAVA), around=14, rings=8), tuple(middle))]
    for k, (p, cell) in enumerate(zip(pts, cells)):
        if p[2] < -0.86:
            continue
        x = np.cross(p, (0.2, 0.3, 1.0))
        x /= np.linalg.norm(x)
        y = np.cross(p, x)
        cell.sort(key=lambda c: math.atan2(c.dot(y), c.dot(x)))
        tidy = []
        for c in cell:  # corners that are nearly one
            if not tidy or np.linalg.norm(c - tidy[-1]) > 0.10:
                tidy.append(c)
        if np.linalg.norm(tidy[0] - tidy[-1]) < 0.10:
            tidy.pop()
        m = sum(tidy) / len(tidy)
        n, verts = len(tidy), []
        for gap, r in ((0.045, 0.93), (0.075, 1.015), (0.19, 1.045)):
            for c in tidy:
                d = c - m
                q = m + d * (1 - gap / np.linalg.norm(d))
                verts.append(tuple(middle + q / np.linalg.norm(q) * R * r))
        faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)] + [tuple(2 * n + i for i in range(n))]
        plate = _object("plate", verts, faces, M((("plate0", "#7d6d67"), ("plate1", "#6f6261"), ("plate2", "#8a796f"))[k % 3]))
        if plate.data.polygons[-1].normal.dot(p) < 0:
            plate.data.flip_normals()
        shade = plate.data.attributes.new("shade", "FLOAT", "POINT")
        for i in range(3 * n):
            shade.data[i].value = (0.45, 0.10, -0.10)[i // n] + 0.22 * max(0.0, -p[2])
        parts.append(plate)
    for a, b, size, seed in ((0.42, 2.2, (0.60, 0.40), 3), (0.62, -0.5, (0.36, 0.26), 5), (0.55, -1.7, (0.14, 0.11), 7)):  # snow on top
        patch = snow((0, 0, 0), size, 0.07, seed, 10 if size[0] > 0.2 else 6)
        for v in patch.data.vertices:  # bent over the ball
            x, y, z = v.co
            q = np.array((x, y, math.sqrt(max(0.1, R * R * 1.10 - x * x - y * y))))
            v.co = q / np.linalg.norm(q) * (R * 1.0 + z)
        parts.append(put(put(patch, (0, 0, 0), 0, 1, a), tuple(middle), b + math.pi / 2))

    def hot(p, c):
        if c[0] < 0.95 or c[1] > 0.7:
            return c
        return blend(linear("#ff6a12"), linear("#ffc93c"), 0.5 + 0.5 * math.sin(p.x * 4.1 + 1) * math.sin(p.y * 3.7 + 2) + 0.35 * math.sin(p.z * 5))
    return end("lava_rock", parts, tint=hot)


def duck():
    pebbles = (("peb0", "#b79c85"), ("peb1", "#c08a72"), ("peb2", "#9a938f"), ("peb3", "#c9b195"), ("peb4", "#a88672"))
    parts = [put(turned([(1.25, -0.3), (0.95, 0.35), (0.4, 0.78), (0.0, 0.80)], pebbles[4], 9), (0, 0, 0))]
    mark(parts[0], "shade", 0.35)

    def pebble(a, r, z, size, k):
        n = 7
        verts = []
        for q, h in ((0.80, -0.62), (1.0, 0.0), (0.72, 0.70)):
            verts += [(q * math.cos(TAU * i / n), q * math.sin(TAU * i / n), h) for i in range(n)]
        verts.append((0, 0, 1.0))
        faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]
        part = mark(_object("pebble", verts, faces, M(pebbles[k % 5])), "shade", lambda p: 0.36 if p.z < -0.3 else 0.08 if p.z < 0.3 else -0.08)
        return put(part, (r * math.cos(a), r * math.sin(a), z), a + math.pi / 2, size)
    for i in range(9):
        parts.append(pebble(TAU * (i + 0.25) / 9, 1.13 + 0.05 * (i % 2), 0.10, (0.47, 0.34, 0.27 + 0.03 * (i % 3)), i * 2))
    for i in range(6):
        parts.append(pebble(TAU * (i + 0.55) / 6, 0.78, 0.44, (0.46, 0.34, 0.23), i * 3 + 1))
    for i in range(4):
        parts.append(pebble(TAU * (i + 0.3) / 4, 0.38, 0.72, (0.42, 0.33, 0.19), i * 2 + 3))
    # warm water running down in steps
    for a in (-2.25, -0.95):
        way = ((0.40, 0.92), (0.66, 0.90), (0.82, 0.70), (1.05, 0.69), (1.22, 0.44), (1.44, 0.34), (1.55, 0.0))
        parts.append(run([(r * math.cos(a + 0.05 * math.sin(i * 1.3)), r * math.sin(a + 0.05 * math.sin(i * 1.3)), z) for i, (r, z) in enumerate(way)], [0.15, 0.21, 0.19, 0.22, 0.19, 0.24, 0.28], ("trickle", "#eafaf6"), 0.045))
    # the duck looks to the front, a little aside
    bird = [blob("body", (0.46, 0.60, 0.36), (0, 0, 0), M(DUCK), around=12, rings=7)]
    for v in bird[0].data.vertices:  # the tail points up
        k = max(0.0, v.co.y - 0.18)
        v.co.z += k * k * 2.6
        v.co.x *= 1 - 1.1 * k
        v.co.z = max(v.co.z, -0.28)
    bird.append(blob("head", (0.315, 0.31, 0.30), (0, -0.24, 0.50), M(DUCK), around=10, rings=7))
    bird += [blob("beak", (0.17, 0.19, 0.055), (0, -0.58, 0.47), M(ORANGE), rot=(-0.12, 0, 0), around=8, rings=4), blob("beak", (0.12, 0.13, 0.05), (0, -0.53, 0.405), M(("beaklow", "#e8622a")), around=7, rings=3)]
    for s in (-1, 1):
        bird.append(blob("wing", (0.10, 0.30, 0.19), (s * 0.42, 0.10, 0.04), M(("wing", "#f5b81f")), rot=(0.35, 0, s * 0.12), around=6, rings=4))
        bird.append(blob("eye", (0.046, 0.022, 0.066), (s * 0.125, -0.498, 0.60), M(INK), rot=(0, 0, s * 0.35), around=6, rings=3))
        bird.append(_object("shine", [(s * 0.13 - 0.016, -0.534, 0.612), (s * 0.13 + 0.012, -0.534, 0.612), (s * 0.13 - 0.002, -0.526, 0.642)], [(0, 1, 2)], M(WHITE)))
    parts += [put(p, (0, 0.02, 1.14), -0.45) for p in bird]
    return end("duck", parts)


# --- the sledge ---

HALF, LOW = 0.63, 0.30
EDGE = [(-0.95, 0.80), (-0.80, 0.74), (-0.60, 0.66), (-0.35, 0.60), (-0.05, 0.59), (0.22, 0.63), (0.45, 0.76), (0.65, 0.90), (0.90, 0.95), (1.30, 0.95)]  # upper edge of the sides


def plank_way(points, wide, high, what):
    """A bent board: the same width all along, edges hard; the points lie in the plane x = 0."""
    verts, n = [], len(points)
    for i, (y, z) in enumerate(points):
        a, b = points[max(i - 1, 0)], points[min(i + 1, n - 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        ny, nz = -(b[1] - a[1]) / d * high / 2, (b[0] - a[0]) / d * high / 2
        for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            verts.append((s * wide / 2, y + ny * t, z + nz * t))
    faces = [(4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k) for i in range(n - 1) for k in range(4)] + [(3, 2, 1, 0), tuple(4 * n - 4 + k for k in range(4))]
    part = _object("board", verts, faces, M(what))
    form = bmesh.new()
    form.from_mesh(part.data)
    bmesh.ops.recalc_face_normals(form, faces=form.faces)
    bmesh.ops.split_edges(form, edges=[e for e in form.edges if abs(e.verts[0].index // 4 - e.verts[1].index // 4) == 1 or e.is_boundary or min(e.verts[0].index, e.verts[1].index) // 4 in (0, n - 1)])
    form.to_mesh(part.data)
    form.free()
    return part


def nose(u, v):
    """The bonnet: from the left foot over the top to the right one, v = 0 at the cockpit, 1 in the middle of its front."""
    a = math.pi * u
    c, s = math.cos(a), math.sin(a)
    x, z = math.copysign(abs(c) ** 0.72, c), abs(s) ** 0.80
    t = min(1.0, v / 0.84)
    k = math.sqrt(max(0.0, 1 - (t * 0.93) ** 2.4))
    y = -0.95 - 0.60 * t ** 0.85
    wide, high = HALF * (0.42 + 0.58 * k), 0.72 * (0.45 + 0.55 * k)
    if v > 0.85:
        wide, high = wide * 0.35, high * 0.6
        y -= 0.01
    return -x * wide, y, LOW + z * high


def pad(long_, thick, bow=0.0):
    """A cushion of three soft ribs, 1.1 m wide, from y = 0 to long_; its top at 0; bow: the end is rounded at both sides."""
    verts, xs = [], (0.0, 0.035, 0.30, 0.333, 0.366, 0.634, 0.667, 0.70, 0.965, 1.0)
    for y, down in ((0.0, 1.0), (0.03, 0.05), (long_ - 0.06, 0.0), (long_ - 0.01, 0.2), (long_, 1.0)):
        for i, x in enumerate(xs):
            edge = 1.0 if i in (0, 9) else 0.0
            low = 0.028 if i in (3, 6) else 0.0
            verts.append((1.1 * (x - 0.5), y - bow * (2 * abs(x - 0.5)) ** 3 * (y > long_ / 2), -thick * max(down, 0.5 * edge) - low))
    part = _object("pad", verts, [(10 * j + i, 10 * j + i + 1, 10 * j + i + 11, 10 * j + i + 10) for j in range(4) for i in range(9)], M(BLUE))
    return mark(part, "shade", lambda p: 0.30 if p.z < -0.026 else 0.0)


def side_at(y, z):
    """How far the side of the sledge is from the middle: near the bonnet it bends in as the bonnet does."""
    c = math.sqrt(max(0.0, 1 - min(1.0, max(0.0, z - LOW) / 0.72) ** 2.5)) ** 0.72
    return HALF * (c + (1 - c) * min(1.0, max(0.0, (y + 0.95) / 0.45)))


def sledge():
    parts = []
    # runners and their feet
    way = [(1.70, 0.055), (0.6, 0.055), (-0.95, 0.055), (-1.25, 0.075), (-1.47, 0.155), (-1.61, 0.29), (-1.645, 0.44), (-1.58, 0.57), (-1.46, 0.61), (-1.37, 0.545)]
    for s in (-1, 1):
        parts.append(put(plank_way(way, 0.15, 0.11, WOOD), (s * 0.53, 0, 0)))
        for y, lean in ((-0.72, -0.25), (0.98, 0.25)):
            parts.append(put(plank_way([(-lean * 0.55, 0.09), (-lean * 0.35, 0.22), (0.0, 0.38)], 0.12, 0.16, WOOD2), (s * 0.53, y, 0)))
    # floor, sides out and in, the back
    parts.append(box((2 * HALF - 0.04, 2.25, 0.08), (0, 0.18, LOW + 0.04), WOOD2))
    for s in (-1, 1):
        for out, what in ((True, RED), (False, WOOD2)):
            verts = []
            for y, top in EDGE:
                for k in ((0, 0.45, 1.0) if out else (0.1, 1.0)):
                    x = side_at(y, LOW + (top - LOW) * k) * ((0.96, 1.02, 1.0)[(0, 0.45, 1.0).index(k)] if out else 0.92)
                    verts.append((s * x, y, LOW + (top - LOW) * k))
            m = 3 if out else 2
            side = _object("side", verts, [(m * i + k, m * i + k + 1, m * i + m + k + 1, m * i + m + k) for i in range(len(EDGE) - 1) for k in range(m - 1)], M(what))
            if (side.data.polygons[2].normal.x * s > 0) != out:
                side.data.flip_normals()
            parts.append(side)
    parts.append(soft((2 * HALF - 0.01, 0.36, 0.67), (0, 1.19, LOW + 0.325), RED, 0.07))
    # the bonnet, orange in front of a slanting seam with rivets
    def shaped(u, v):
        seam = 0.03 + 0.60 * max(0.0, abs(2 * u - 1) - 0.30) / 0.70
        return nose(u, seam * v * 7 / 2 if v < 2.01 / 7 else seam + (1 - seam) * (v * 7 - 2) / 5)
    bonnet = sheet("nose", shaped, 12, 7, M(RED))
    if bonnet.data.polygons[7].normal.z < 0:
        bonnet.data.flip_normals()
    bonnet.data.materials.append(M(ORANGE))
    for p in bonnet.data.polygons:
        p.material_index = int(p.index >= 24)
    parts.append(split_colours(bonnet))
    for s in (-1, 1):
        for u, v in ((0.05, 0.48), (0.12, 0.38), (0.19, 0.28), (0.26, 0.17)):
            x, y, z = nose(u if s < 0 else 1 - u, v)
            q = 0.022
            parts.append(_object("rivet", [(x, y - q, z), (x, y, z + q), (x, y + q, z), (x, y, z - q), (x * 1.045, y, z)], [(i, (i + 1) % 4, 4) if s < 0 else ((i + 1) % 4, i, 4) for i in range(4)], M(("rivet", "#b8342e"))))
    # blue: a band all round, a thick bumper in front
    band = [(HALF * 0.99, 1.30), (HALF * 1.0, 0.5), (HALF * 1.0, -0.4), (HALF * 0.98, -1.0), (0.44, -1.42), (0.0, -1.555)]
    loop = band + [(-x, y) for x, y in reversed(band[:-1])]
    parts.append(tube("band", [(x, y, LOW + 0.035) for x, y in loop] + [(-0.55, 1.37, LOW + 0.035), (0.55, 1.37, LOW + 0.035)], 0.056, M(BLUE), around=4, steps=1, closed=True))
    parts.append(tube("bumper", [(HALF + 0.005, -0.82, LOW + 0.08), (HALF, -1.02, LOW + 0.08), (0.48, -1.40, LOW + 0.08), (0.22, -1.56, LOW + 0.08), (-0.22, -1.56, LOW + 0.08), (-0.48, -1.40, LOW + 0.08), (-HALF, -1.02, LOW + 0.08), (-HALF - 0.005, -0.82, LOW + 0.08)],
                      [0.07, 0.10, 0.105, 0.105, 0.105, 0.105, 0.10, 0.07], M(("bumper", "#6fb4dc")), around=6, steps=1))
    # yellow: over the bonnet, down along the sides, up again and round behind
    hood = [nose(u, 0.0) for u in (0.22, 0.32, 0.42, 0.5, 0.58, 0.68, 0.78)]
    trim = [(x * 1.0, y + 0.01, z + 0.012) for x, y, z in hood]
    right = [(side_at(y, z) - 0.01, y, z + 0.015) for y, z in EDGE[1:-1]]
    parts.append(tube("trim", trim + right + [(0.57, 1.30, 0.965), (0.40, 1.37, 0.965), (-0.40, 1.37, 0.965), (-0.57, 1.30, 0.965)] + [(-x, y, z) for x, y, z in reversed(right)], 0.054, M(YELLOW), around=5, steps=1, closed=True))
    # the board of the dials closes the bonnet
    ring = [nose(u, 0.0) for u in np.linspace(0, 1, 13)]
    parts.append(_object("dash", [(x * 0.97, y + 0.03, z - 0.01) for x, y, z in ring], [tuple(range(13))], M(("dash", "#a76b3d"))))
    if parts[-1].data.polygons[0].normal.y < 0:
        parts[-1].data.flip_normals()
    for x, r, what in ((-0.26, 0.075, ("dial", "#cfeefa")), (0.26, 0.06, YELLOW)):
        parts += [put(p, (x, -0.92, 0.78), 0, 1, -math.pi / 2) for p in (spin([(STEEL2, [(r * 1.35, -0.01), (r * 1.3, 0.03), (r, 0.03)]), (what, [(r, 0.025), (0.0, 0.03)])], 7),)]
    # seats of three cushions; the driver leans against a wooden shell
    for y, back, top, shell in ((-0.25, 0.15, 0.98, True), (0.65, 0.98, 1.12, False)):
        parts.append(box((1.10, 0.60, 0.16), (0, y, LOW + 0.12), ("seatbox", "#a76b3d")))
        parts += [put(pad(0.60, 0.18), (0, y - 0.30, 0.62)), put(pad(top - 0.58, 0.10, 0.06), (0, back - 0.05, 0.58), 0, 1, math.pi / 2 - 0.06)]
        if shell:
            parts.append(soft((1.14, 0.06, 0.64), (0, back + 0.085, 0.67), WOOD, 0.03, tilt=-0.06))
    parts.append(tube("arch", [(-0.57, 1.03, 0.90), (-0.57, 1.03, 1.05), (-0.42, 1.03, 1.17), (0, 1.03, 1.20), (0.42, 1.03, 1.17), (0.57, 1.03, 1.05), (0.57, 1.03, 0.90)], 0.05, M(YELLOW), around=5, steps=1))
    # the motor: its axle at 1.25
    motor = spin([(YELLOW, [(0.30, 0.0), (0.395, 0.0), (0.395, 0.075)]), (RED, [(0.36, 0.075), (0.37, 0.24), (0.34, 0.42)]), (YELLOW, [(0.36, 0.42), (0.36, 0.49), (0.27, 0.51)]), (INK, [(0.27, 0.50), (0.09, 0.52)]), (STEEL, [(0.09, 0.52), (0.09, 0.62), (0.0, 0.62)])], 10)
    parts.append(put(motor, (0, 1.07, 1.25), 0, 1, -math.pi / 2))
    parts.append(put(spin([(YELLOW, [(0.395, 0.0), (0.33, 0.02)]), (RED, [(0.33, 0.02), (0.0, 0.05)])], 10), (0, 1.075, 1.25), 0, 1, math.pi / 2))
    parts.append(put(spin([(STEEL, [(0.10, 0.0), (0.10, 0.06), (0.125, 0.07), (0.125, 0.12), (0.08, 0.12)]), (STEEL2, [(0.08, 0.10), (0.0, 0.10)])], 7), (0, 1.33, 1.585)))
    for s in (-1, 1):
        parts.append(put(spin([(STEEL2, [(0.10, 0.0), (0.10, 0.05), (0.07, 0.06)]), (INK, [(0.045, 0.055), (0.0, 0.055)])], 7), (s * 0.345, 1.33, 1.25), 0, 1, 0, s * math.pi / 2))
    # silver exhausts, open behind
    for s in (-1, 1):
        pipe = spin([(STEEL2, [(0.045, 0.0), (0.045, 0.10)]), (STEEL, [(0.105, 0.14), (0.105, 0.45)]), (STEEL2, [(0.068, 0.50), (0.068, 0.62)]), (INK, [(0.05, 0.62), (0.0, 0.57)])], 8)
        parts.append(put(pipe, (s * 0.655, 0.86, 0.60), 0, 1, -math.pi / 2 + 0.0))
        parts.append(box((0.10, 0.07, 0.10), (s * 0.60, 1.15, 0.60), STEEL2))
    # the big eye
    lamp = spin([(YELLOW, [(0.24, -0.22), (0.27, 0.05)]), (STEEL, [(0.31, 0.05), (0.325, 0.11), (0.29, 0.17), (0.25, 0.16)]), (("glowlens", "#eefaff"), [(0.25, 0.14), (0.14, 0.165), (0.0, 0.175)])], 14)
    iris = spin([(("glowiris", "#7fb9d6"), [(0.135, 0.0), (0.09, 0.012)]), (("pupil", "#22405e"), [(0.09, 0.012), (0.0, 0.018)])], 12)
    face = [lamp, put(iris, (0.0, -0.01, 0.168)), put(spin([(("glowshine", "#ffffff"), [(0.036, 0.0), (0.0, 0.005)])], 6), (-0.05, 0.05, 0.192)), put(spin([(("glowshine", "#ffffff"), [(0.018, 0.0), (0.0, 0.005)])], 5), (0.045, -0.05, 0.192))]
    parts += [put(p, (0, -1.50, 0.74), 0, 1, math.pi / 2 - 0.12) for p in face]
    # the handlebar
    parts += [log((0, -0.98, 0.98), (0, -0.95, 1.15), 0.035, STEEL, 7), put(turned([(0.09, 0.0), (0.07, 0.06), (0.03, 0.07)], STEEL2, 6), (0, -0.96, 0.995))]
    bar = spin([(WOOD2, [(0.0, -0.46), (0.042, -0.46), (0.045, -0.24)]), (("grip", "#6f4226"), [(0.068, -0.24), (0.068, -0.19)]), (STEEL, [(0.032, -0.19), (0.032, 0.19)]), (("grip", "#6f4226"), [(0.068, 0.19), (0.068, 0.24)]), (WOOD2, [(0.045, 0.24), (0.042, 0.46), (0.0, 0.46)])], 6)
    parts.append(put(bar, (0, -0.95, 1.15), 0, 1, 0, math.pi / 2))
    return end("sledge", parts, True, foot=0.10)


def split_colours(part):
    """A crisp border where two colours of a part meet."""
    form = bmesh.new()
    form.from_mesh(part.data)
    bmesh.ops.split_edges(form, edges=[e for e in form.edges if len({f.material_index for f in e.link_faces}) > 1])
    form.to_mesh(part.data)
    form.free()
    return part


def sledge_prop():
    parts = []
    bands = ((BLUE, ((0.10, 0.055, 0.050), (0.26, 0.085, 0.040), (0.42, 0.120, 0.034))), (YELLOW, ((0.42, 0.120, 0.034), (0.66, 0.150, 0.028))), (RED, ((0.66, 0.150, 0.028), (0.82, 0.140, 0.024), (0.92, 0.085, 0.018), (0.95, 0.02, 0.008))))
    for b in range(3):
        for what, rows in bands:
            verts = []
            for r, wide, thick in rows:
                lean = 0.55 - 0.40 * r
                for k in range(6):
                    a = TAU * k / 6
                    x, y = wide * math.cos(a), thick * math.sin(a)
                    verts.append((x * math.cos(lean) - y * math.sin(lean), x * math.sin(lean) + y * math.cos(lean), r))
            faces = [(6 * j + k, 6 * j + (k + 1) % 6, 6 * j + 6 + (k + 1) % 6, 6 * j + 6 + k) for j in range(len(rows) - 1) for k in range(6)]
            if what is RED:
                faces.append(tuple(6 * (len(rows) - 1) + k for k in range(6)))
            parts.append(put(_object("blade", verts, faces, M(what)), (0, 0, 0), 0, 1, 0, TAU * b / 3))
    hub = spin([(RED, [(0.0, -0.08), (0.12, -0.08), (0.135, 0.06)]), (YELLOW, [(0.125, 0.06), (0.115, 0.14), (0.07, 0.24), (0.0, 0.29)])], 10)
    parts.append(put(hub, (0, 0, 0), 0, 1, -math.pi / 2))
    return end("sledge_prop", parts, True, foot=0.0)


if __name__ == "__main__":
    build({"crater": crater, "geyser": geyser, "geyser_jet": geyser_jet, "spring": spring, "rock_arch": rock_arch, "basalt": basalt, "bath_hut": bath_hut, "lava_rock": lava_rock,
           "duck": duck, "sledge": sledge, "sledge_prop": sledge_prop})
